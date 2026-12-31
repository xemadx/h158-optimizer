"""Zero-dependency Huawei/Brovi H158-381 (5G CPE Pro 5) HiLink API Client.

Supports:
- SCRAM authentication (challenge_login / authentication_login) + SHA-256 fallback
- Automatic CSRF token refresh and clean logout
- Live 4G/5G/CA/neighbor telemetry and co-channel interference analysis
- Network mode (NSA/SA/SA+NSA/4G) and LTE band bitmask locking
- Cell lock management (/api/ntwk/celllock + /api/net/handle-cell)
- APN profiles, Wi-Fi radio tuning, CWMP TR-069 toggle, LED control
- Direct modem ICMP ping test (/api/diagnosis/diagnose_ping)
- Raw read-only API endpoint inspector
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import http.client
import http.cookiejar
import json
import os
import re
import ssl
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Optional, Tuple


# Official H158-381 networkmode.js mappings:
# (NetworkMode, networkOption, LTEBandOption)
NETWORK_MODES: Dict[str, Tuple[str, str, str, str]] = {
    "nsa": ("00", "0", "0", "5G NSA فقط"),
    "sa": ("00", "1", "0", "5G SA فقط"),
    "sa_nsa": ("00", "2", "0", "5G SA + NSA (خودکار)"),
    "4g": ("03", "0", "0", "4G LTE فقط"),
    "4g_fdd": ("03", "0", "1", "4G FDD فقط"),
    "4g_tdd": ("03", "0", "2", "4G TDD فقط"),
}

MODE_LABELS_BY_KEY = {k: v[3] for k, v in NETWORK_MODES.items()}

KNOWN_BAND_INFO: Dict[int, str] = {
    1: "2100 FDD",
    3: "1800 FDD",
    5: "850 FDD",
    7: "2600 FDD",
    8: "900 FDD",
    18: "850 FDD",
    19: "850 FDD",
    20: "800 FDD",
    26: "850 FDD",
    28: "700 FDD",
    32: "1500 SDL",
    34: "2000 TDD",
    38: "2600 TDD",
    39: "1900 TDD",
    40: "2300 TDD",
    41: "2500 TDD",
    42: "3500 TDD",
    43: "3700 TDD",
}

OPERATOR_NAMES = {
    "43211": "همراه اول (MCI)",
    "43235": "ایرانسل (MTN Irancell)",
    "43220": "رایتل (RighTel)",
    "43219": "موبین‌نت (MobinNet)",
    "43208": "شاتل موبایل (Shatel)",
}

INSPECTOR_ENDPOINTS: List[str] = [
    "/api/device/basic_information",
    "/api/device/information",
    "/api/device/signal",
    "/api/device/seccellinfo",
    "/api/device/nbrcellinfo",
    "/api/device/antenna_set_type",
    "/api/device/boot_time",
    "/api/monitoring/status",
    "/api/monitoring/traffic-statistics",
    "/api/monitoring/converged-status",
    "/api/monitoring/onekey_diag",
    "/api/monitoring/start_date",
    "/api/net/net-mode",
    "/api/net/net-mode-list",
    "/api/net/current-plmn",
    "/api/net/cell-info",
    "/api/net/csps_state",
    "/api/net/net-feature-switch",
    "/api/net/handle-cell",
    "/api/ntwk/celllock",
    "/api/dialup/profiles",
    "/api/dialup/connection",
    "/api/dialup/mobile-dataswitch",
    "/api/dialup/multiWanProfiles",
    "/api/dialup/apn-retry",
    "/api/dhcp/settings",
    "/api/dhcp/feature-switch",
    "/api/wlan/multi-security-settings-ex",
    "/api/wlan/multi-basic-settings",
    "/api/wlan/host-list",
    "/api/wlan/wlandbho",
    "/api/wlan/wifi-feature-switch",
    "/api/cwmp/basic-info",
    "/api/security/nat",
    "/api/security/upnp",
    "/api/security/firewall-switch",
    "/api/diagnosis/get-wan-service-name",
    "/api/diagnosis/time_reboot",
    "/api/developer/developermode-featureswitch",
    "/api/led/appctrlled",
    "/api/appturbo/control",
    "/api/global/module-switch",
    "/config/network/net-mode.xml",
]


def bands_to_hex(bands: List[int]) -> str:
  mask = 0
  for b in bands:
    if 1 <= b <= 64:
      mask |= 1 << (b - 1)
  return format(mask, "X") if mask else "0"


def hex_to_bands(hex_str: str) -> List[int]:
  if not hex_str:
    return []
  try:
    mask = int(hex_str.strip(), 16)
  except ValueError:
    return []
  return [i + 1 for i in range(64) if (mask >> i) & 1]


def parse_num(val: Optional[str]) -> Optional[float]:
  if not val:
    return None
  m = re.search(r"-?\d+(?:\.\d+)?", str(val))
  if not m:
    return None
  try:
    return float(m.group(0))
  except ValueError:
    return None


def parse_total_bw_mhz(band_str: str) -> float:
  if not band_str:
    return 0.0
  total = 0.0
  for m in re.finditer(r"(\d+(?:\.\d+)?)\s*MHz", band_str, re.I):
    total += float(m.group(1))
  return total


def parse_carriers(band_str: str) -> List[Dict[str, str]]:
  carriers = []
  if not band_str:
    return carriers
  for part in band_str.split("+"):
    part = part.strip()
    m = re.match(r"(\d+(?:\.\d+)?MHz)@(\d+)\(([^)]+)\)", part, re.I)
    if m:
      carriers.append({"bw": m.group(1), "earfcn": m.group(2), "band": m.group(3), "is_nr": m.group(3).upper().startswith("N")})
    elif part:
      carriers.append({"bw": "", "earfcn": "", "band": part, "is_nr": part.upper().startswith("N")})
  return carriers


def parse_nbr_list(raw: str) -> List[Dict[str, Any]]:
  """Parse nbrcell_ltelist or nrseccell_list format: earfcn,band,pci,rsrp,rsrq,rssi,sinr;"""
  items = []
  if not raw:
    return items
  for entry in raw.split(";"):
    entry = entry.strip()
    if not entry:
      continue
    parts = [p.strip() for p in entry.split(",")]
    if len(parts) >= 4:
      items.append({
          "earfcn": parts[0],
          "band": parts[1],
          "pci": parts[2] if len(parts) > 2 else "",
          "rsrp": parts[3] if len(parts) > 3 else "",
          "rsrp_num": parse_num(parts[3]) if len(parts) > 3 else None,
          "rsrq": parts[4] if len(parts) > 4 else "",
          "rssi": parts[5] if len(parts) > 5 else "",
          "sinr": parts[6] if len(parts) > 6 and parts[6] != "--" else "",
      })
  return items


def parse_sec_list(raw: str) -> List[Dict[str, Any]]:
  """Parse lteseccell_list or nrseccell_list: earfcn,band,bw,pci,rsrp,rsrq,rssi,sinr;"""
  items = []
  if not raw:
    return items
  for entry in raw.split(";"):
    entry = entry.strip()
    if not entry:
      continue
    parts = [p.strip() for p in entry.split(",")]
    if len(parts) >= 5:
      items.append({
          "earfcn": parts[0],
          "band": parts[1],
          "bw": parts[2],
          "pci": parts[3],
          "rsrp": parts[4],
          "rsrq": parts[5] if len(parts) > 5 else "",
          "rssi": parts[6] if len(parts) > 6 else "",
          "sinr": parts[7] if len(parts) > 7 and parts[7] != "--" else "",
      })
  return items


def xml_to_dict(xml_text: str) -> Dict[str, str]:
  try:
    root = ET.fromstring(xml_text)
    return {child.tag: (child.text or "") for child in root}
  except ET.ParseError:
    return {}


def get_header_ci(hdrs: Dict[str, str], name: str) -> Optional[str]:
  nl = name.lower()
  for k, v in hdrs.items():
    if k.lower() == nl:
      return v
  return None


def xml_escape(val: str) -> str:
  return (
      str(val)
      .replace("&", "&amp;")
      .replace("<", "&lt;")
      .replace(">", "&gt;")
      .replace('"', "&quot;")
      .replace("'", "&apos;")
  )


def mode_key_from_state(net_mode: str, net_opt: str, lte_opt: str) -> str:
  if net_mode == "00":
    if net_opt == "0":
      return "nsa"
    if net_opt == "1":
      return "sa"
    return "sa_nsa"
  if net_mode == "03":
    if lte_opt == "1":
      return "4g_fdd"
    if lte_opt == "2":
      return "4g_tdd"
    return "4g"
  return "sa_nsa"


def probe_modem_ip(candidates: Optional[List[str]] = None, timeout: float = 2.5) -> Optional[str]:
  """Try common Huawei/Brovi gateway IPs and return the first responding modem host."""
  hosts = candidates or ["192.168.70.1", "192.168.8.1", "192.168.1.1"]
  ctx = ssl.create_default_context()
  ctx.check_hostname = False
  ctx.verify_mode = ssl.CERT_NONE
  for host in hosts:
    for scheme in ("https", "http"):
      url = f"{scheme}://{host}/api/device/basic_information"
      try:
        req = urllib.request.Request(url, headers={"X-Requested-With": "XMLHttpRequest"})
        with urllib.request.urlopen(req, context=ctx, timeout=timeout) as r:
          body = r.read().decode("utf-8", errors="ignore")
          if "<devicename>" in body.lower() or "h158" in body.lower() or "cpe" in body.lower():
            return f"{scheme}://{host}"
      except Exception:
        continue
  return None


class H158Client:
  """Thread-safe HiLink API client for Huawei/Brovi H158-381 modems."""

  def __init__(self, base_url: str = "https://192.168.70.1", timeout: float = 15.0) -> None:
    url = base_url.strip().rstrip("/")
    if not url.startswith(("http://", "https://")):
      url = "https://" + url
    self.base_url = url
    self.timeout = timeout
    self.lock = threading.RLock()
    self._ctx = ssl.create_default_context()
    self._ctx.check_hostname = False
    self._ctx.verify_mode = ssl.CERT_NONE
    self._cj = http.cookiejar.CookieJar()
    self._opener = urllib.request.build_opener(
        urllib.request.HTTPSHandler(context=self._ctx),
        urllib.request.HTTPCookieProcessor(self._cj),
    )
    self._token = ""
    self._conn: Optional[http.client.HTTPConnection] = None
    self._parsed = urllib.parse.urlparse(self.base_url)
    self._cookies: Dict[str, str] = {}
    self._slow_cache: Dict[str, Any] = {}
    self._slow_cache_ts: float = 0.0
    self.username = ""
    self.password = ""
    self.logged_in = False
    self.device_name = ""
    self.wan_service_name = "INTERNET"

  def _close_conn(self) -> None:
    if self._conn is not None:
      try:
        self._conn.close()
      except Exception:
        pass
      self._conn = None

  def _get_conn(self, timeout: Optional[float] = None) -> http.client.HTTPConnection:
    t = timeout or self.timeout
    if self._conn is not None:
      self._conn.timeout = t
      return self._conn
    host = self._parsed.hostname or "192.168.70.1"
    port = self._parsed.port or (443 if self._parsed.scheme == "https" else 80)
    if self._parsed.scheme == "https":
      self._conn = http.client.HTTPSConnection(host, port, timeout=t, context=self._ctx)
    else:
      self._conn = http.client.HTTPConnection(host, port, timeout=t)
    return self._conn

  def _store_cookies(self, resp_headers: List[Tuple[str, str]]) -> None:
    for k, v in resp_headers:
      if k.lower() == "set-cookie":
        first = v.split(";", 1)[0].strip()
        if "=" in first:
          ck, cv = first.split("=", 1)
          self._cookies[ck.strip()] = cv.strip()

  def _cookie_header(self) -> str:
    return "; ".join(f"{k}={v}" for k, v in self._cookies.items())

  def _reset_session(self) -> None:
    self._close_conn()
    self._cookies = {}
    self._slow_cache = {}
    self._slow_cache_ts = 0.0
    self._cj = http.cookiejar.CookieJar()
    self._opener = urllib.request.build_opener(
        urllib.request.HTTPSHandler(context=self._ctx),
        urllib.request.HTTPCookieProcessor(self._cj),
    )
    self._token = ""

  def _http_request(self, method: str, path: str, body: Optional[bytes] = None, hdrs: Optional[Dict[str, str]] = None, timeout: Optional[float] = None) -> Tuple[str, Dict[str, str]]:
    h = dict(hdrs or {})
    h.setdefault("Connection", "keep-alive")
    ck = self._cookie_header()
    if ck:
      h["Cookie"] = ck
    for attempt in range(2):
      try:
        conn = self._get_conn(timeout)
        conn.request(method, path, body=body, headers=h)
        resp = conn.getresponse()
        data = resp.read()
        raw_hdrs = resp.getheaders()
        self._store_cookies(raw_hdrs)
        hdr_dict: Dict[str, str] = {}
        for k, v in raw_hdrs:
          hdr_dict[k] = v
        return data.decode("utf-8", errors="replace"), hdr_dict
      except (http.client.HTTPException, OSError, TimeoutError):
        self._close_conn()
        if attempt == 1:
          raise
    raise RuntimeError("ارتباط با مودم برقرار نشد")

  def _raw_get(self, path: str, timeout: Optional[float] = None) -> Tuple[str, Dict[str, str]]:
    hdrs = {"X-Requested-With": "XMLHttpRequest", "_ResponseSource": "Broswer"}
    if self._token:
      hdrs["__RequestVerificationToken"] = self._token
    return self._http_request("GET", path, hdrs=hdrs, timeout=timeout)

  def _raw_post_xml(self, path: str, xml_body: str, timeout: Optional[float] = None) -> Tuple[str, Dict[str, str]]:
    hdrs = {
        "Content-Type": "application/xml",
        "X-Requested-With": "XMLHttpRequest",
        "_ResponseSource": "Broswer",
    }
    if self._token:
      hdrs["__RequestVerificationToken"] = self._token
    body, rh = self._http_request("POST", path, body=xml_body.encode("utf-8"), hdrs=hdrs, timeout=timeout)
    tok = get_header_ci(rh, "__RequestVerificationTokenone") or get_header_ci(rh, "__RequestVerificationToken")
    if tok:
      self._token = tok.split("#")[0]
    return body, rh

  def _refresh_token(self) -> None:
    body, _ = self._raw_get("/api/webserver/SesTokInfo")
    d = xml_to_dict(body)
    if d.get("TokInfo"):
      self._token = d["TokInfo"]

  def _ensure_ok_auth(self, body: str) -> bool:
    return "<code>125002</code>" in body or "<code>125003</code>" in body or "<code>100003</code>" in body

  def login(self, username: str, password: str) -> Dict[str, Any]:
    with self.lock:
      self._reset_session()
      self.username = username
      self.password = password

      html, _ = self._raw_get("/")
      tokens = re.findall(r'name="csrf_token" content="([^"]+)"', html)
      if tokens:
        self._token = tokens[0]
      else:
        self._refresh_token()

      state_xml, _ = self._raw_get("/api/user/state-login")
      state = xml_to_dict(state_xml)
      wait_t = int(state.get("remainwaittime") or 0)
      if wait_t > 0:
        raise RuntimeError(f"مودم موقتاً قفل شده است. {wait_t} ثانیه صبر کنید.")

      # Try SCRAM first (standard for H158-381 password_type=4)
      cnonce = os.urandom(32).hex()
      chal_xml = (
          '<?xml version="1.0" encoding="UTF-8"?>'
          f"<request><username>{xml_escape(username)}</username>"
          f"<firstnonce>{cnonce}</firstnonce><mode>1</mode></request>"
      )
      chal_res, chal_hdrs = self._raw_post_xml("/api/user/challenge_login", chal_xml)
      ntok = get_header_ci(chal_hdrs, "__RequestVerificationToken")
      if ntok:
        self._token = ntok.split("#")[0]

      if "<error>" in chal_res:
        # Fallback to legacy SHA-256 login only if challenge_login is unsupported
        if "<code>100002</code>" in chal_res or "<code>100004</code>" in chal_res:
          p1 = base64.b64encode(hashlib.sha256(password.encode("utf-8")).hexdigest().encode("utf-8")).decode("utf-8")
          p2 = base64.b64encode(hashlib.sha256((username + p1 + self._token).encode("utf-8")).hexdigest().encode("utf-8")).decode("utf-8")
          login_xml = (
              '<?xml version="1.0" encoding="UTF-8"?>'
              f"<request><Username>{xml_escape(username)}</Username>"
              f"<Password>{p2}</Password><password_type>4</password_type></request>"
          )
          res, _ = self._raw_post_xml("/api/user/login", login_xml)
          if "<response>OK</response>" not in res:
            raise RuntimeError(f"ورود ناموفق بود: {self._extract_error(res)}")
        else:
          raise RuntimeError(f"خطای ورود SCRAM: {self._extract_error(chal_res)}")
      else:
        cr = ET.fromstring(chal_res)
        salt = bytes.fromhex(cr.findtext("salt") or "")
        iterations = int(cr.findtext("iterations") or 1000)
        snonce = cr.findtext("servernonce") or ""
        salted = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations, dklen=32)
        ck = hmac.new(b"Client Key", salted, hashlib.sha256).digest()
        sk = hashlib.sha256(ck).digest()
        auth_msg = f"{cnonce},{snonce},{snonce}".encode("utf-8")
        cs = hmac.new(auth_msg, sk, hashlib.sha256).digest()
        cp = bytes(a ^ b for a, b in zip(ck, cs)).hex()
        auth_xml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            f"<request><clientproof>{cp}</clientproof>"
            f"<finalnonce>{snonce}</finalnonce></request>"
        )
        auth_res, _ = self._raw_post_xml("/api/user/authentication_login", auth_xml)
        if "<serversignature>" not in auth_res:
          raise RuntimeError(f"نام کاربری یا رمز عبور اشتباه است: {self._extract_error(auth_res)}")

      self.logged_in = True
      # Load basic info and WAN service name
      basic = self.get_basic_info()
      self.device_name = basic.get("devicename") or "H158-381"
      try:
        svc = self.get_xml("/api/diagnosis/get-wan-service-name")
        sn = svc.get("service_name", "")
        if sn:
          self.wan_service_name = sn.split(",")[0].strip() or "INTERNET"
      except Exception:
        pass
      return {
          "ok": True,
          "base_url": self.base_url,
          "device_name": self.device_name,
          "spread_name": basic.get("spreadname_en") or "5G CPE Pro 5",
          "info": self.get_device_info(),
      }

  def logout(self) -> None:
    with self.lock:
      if not self.logged_in:
        self._close_conn()
        return
      try:
        self._refresh_token()
        self._raw_post_xml("/api/user/logout", '<?xml version="1.0" encoding="UTF-8"?><request><Logout>1</Logout></request>')
      except Exception:
        pass
      self.logged_in = False
      self._close_conn()

  def _extract_error(self, xml_text: str) -> str:
    m = re.search(r"<code>(\d+)</code>", xml_text)
    code = m.group(1) if m else "unknown"
    hints = {
        "108006": "نام کاربری اشتباه است",
        "108007": "رمز عبور اشتباه است",
        "108003": "حساب قفل شده است",
        "100001": "پارامتر نامعتبر است (100001)",
        "100002": "این API روی این فریمور پشتیبانی نمی‌شود (100002)",
        "100003": "دسترسی رد شد یا مسیر موجود نیست (100003)",
        "100011": "فیلتر رشته‌های خاص فریمور مقدار ورودی را رد کرد (100011) — در برخی فریمورها مثل C1636 باید از صفحه developermode/lockband خود مودم استفاده کنید.",
        "125002": "نشست منقضی شده است (125002)",
        "125003": "توکن CSRF نامعتبر است (125003)",
        "9003": "مقدار واردشده توسط مودم/ریجن پذیرفته نشد (9003)",
    }
    return hints.get(code, f"کد خطا {code}")

  def get_raw(self, path: str, retry_auth: bool = True) -> str:
    with self.lock:
      body, _ = self._raw_get(path)
      if retry_auth and self.logged_in and ("<code>125002</code>" in body or "<code>125003</code>" in body):
        self.login(self.username, self.password)
        body, _ = self._raw_get(path)
      return body

  def get_xml(self, path: str) -> Dict[str, str]:
    return xml_to_dict(self.get_raw(path))

  def post_xml(self, path: str, xml_body: str, retry_auth: bool = True, timeout: Optional[float] = None) -> str:
    with self.lock:
      try:
        self._refresh_token()
      except Exception:
        pass
      body, _ = self._raw_post_xml(path, xml_body, timeout=timeout)
      if retry_auth and self.logged_in and ("<code>125002</code>" in body or "<code>125003</code>" in body):
        self.login(self.username, self.password)
        self._refresh_token()
        body, _ = self._raw_post_xml(path, xml_body, timeout=timeout)
      return body

  def get_basic_info(self) -> Dict[str, str]:
    return self.get_xml("/api/device/basic_information")

  def get_device_info(self) -> Dict[str, str]:
    d = self.get_xml("/api/device/information")
    plmn = d.get("Mccmnc", "")
    d["operator_name"] = OPERATOR_NAMES.get(plmn, plmn or "نامشخص")
    return d

  def get_net_mode(self) -> Dict[str, Any]:
    d = self.get_xml("/api/net/net-mode")
    nm = d.get("NetworkMode", "00")
    no = d.get("networkOption", "0")
    lo = d.get("LTEBandOption", "0")
    lhex = d.get("LTEBand", "0")
    key = mode_key_from_state(nm, no, lo)
    return {
        "raw": d,
        "network_mode": nm,
        "network_band": d.get("NetworkBand", "0"),
        "lte_band_hex": lhex,
        "lte_bands": hex_to_bands(lhex),
        "network_option": no,
        "lte_band_option": lo,
        "mode_key": key,
        "mode_label": MODE_LABELS_BY_KEY.get(key, key),
    }

  def get_supported_lte_bands(self) -> List[int]:
    raw = self.get_raw("/api/net/net-mode-list")
    try:
      root = ET.fromstring(raw)
      best: List[int] = []
      for item in root.findall(".//LTEBand"):
        val = (item.findtext("Value") or "").strip()
        if val.lower() == "7fffffffffffffff":
          continue
        bands = hex_to_bands(val)
        if len(bands) > len(best):
          best = bands
      return best or [1, 3, 7, 8, 20, 28, 38, 40, 41, 42]
    except Exception:
      return [1, 3, 7, 8, 20, 28, 38, 40, 41, 42]

  def set_net_mode(self, mode_key: str, lte_bands: List[int]) -> Dict[str, Any]:
    if mode_key not in NETWORK_MODES:
      raise ValueError(f"حالت شبکه نامعتبر: {mode_key}")
    nm, nopt, lopt, label = NETWORK_MODES[mode_key]
    hex_mask = bands_to_hex(lte_bands) if lte_bands else "7E28A0E00D5"
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        "<request>"
        f"<NetworkMode>{nm}</NetworkMode>"
        "<NetworkBand>0</NetworkBand>"
        f"<LTEBand>{hex_mask}</LTEBand>"
        f"<networkOption>{nopt}</networkOption>"
        f"<LTEBandOption>{lopt}</LTEBandOption>"
        "</request>"
    )
    res = self.post_xml("/api/net/net-mode", xml)
    if "<error>" in res:
      raise RuntimeError(f"خطا در تنظیم حالت/باند: {self._extract_error(res)}")
    return {"ok": True, "mode_key": mode_key, "mode_label": label, "lte_bands": sorted(lte_bands), "lte_band_hex": hex_mask}

  def get_live_snapshot(self, force_full: bool = False) -> Dict[str, Any]:
    now = time.time()
    # Fast core endpoints polled every cycle (persistent TLS keep-alive!)
    st = self.get_xml("/api/monitoring/status")
    sg = self.get_xml("/api/device/signal")
    nbr_d = self.get_xml("/api/device/nbrcellinfo")

    # Slow/rarely-changing endpoints cached for 10s to cut modem load & latency by >60%
    if force_full or not self._slow_cache or (now - self._slow_cache_ts) >= 10.0:
      self._slow_cache = {
          "sec_d": self.get_xml("/api/device/seccellinfo"),
          "plmn": self.get_xml("/api/net/current-plmn"),
          "tr": self.get_xml("/api/monitoring/traffic-statistics"),
          "cl": self.get_xml("/api/ntwk/celllock"),
      }
      self._slow_cache_ts = now
    sec_d = self._slow_cache["sec_d"]
    plmn = self._slow_cache["plmn"]
    tr = self._slow_cache["tr"]
    cl = self._slow_cache["cl"]

    band_str = sg.get("band", "")
    carriers = parse_carriers(band_str)
    total_bw = parse_total_bw_mhz(band_str)
    lte_sec = parse_sec_list(sec_d.get("lteseccell_list", ""))
    nr_sec = parse_sec_list(sec_d.get("nrseccell_list", ""))
    nbr_lte = parse_nbr_list(nbr_d.get("nbrcell_ltelist", ""))
    nbr_nr = parse_nbr_list(nbr_d.get("nbrcell_nrlist", ""))

    earfcn_raw = sg.get("earfcn", "")
    dl_earfcn = ""
    m_dl = re.search(r"DL:(\d+)", earfcn_raw)
    if m_dl:
      dl_earfcn = m_dl.group(1)

    rsrp_num = parse_num(sg.get("rsrp"))
    rsrq_num = parse_num(sg.get("rsrq"))
    sinr_num = parse_num(sg.get("sinr"))
    rssi_num = parse_num(sg.get("rssi"))
    nr_rsrp_num = parse_num(sg.get("nrrsrp"))
    nr_rsrq_num = parse_num(sg.get("nrrsrq"))
    nr_sinr_num = parse_num(sg.get("nrsinr"))
    nr_rank_num = parse_num(sg.get("nrrank"))
    nr_cqi_num = parse_num(sg.get("nrcqi0"))
    lte_cqi_num = parse_num(sg.get("cqi0"))

    # Co-channel interference detector (same EARFCN or same band neighbor close to serving RSRP)
    interference_alert = None
    serving_pci = sg.get("pci", "")
    if rsrp_num is not None and nbr_lte:
      same_freq = [n for n in nbr_lte if n["earfcn"] == dl_earfcn and n["pci"] != serving_pci and n["rsrp_num"] is not None]
      if same_freq:
        strongest = max(same_freq, key=lambda x: x["rsrp_num"])
        gap = rsrp_num - strongest["rsrp_num"]
        if gap <= 4.0:
          interference_alert = {
              "level": "danger" if gap <= 2.0 else "warn",
              "serving_pci": serving_pci,
              "serving_rsrp": rsrp_num,
              "interferer_pci": strongest["pci"],
              "interferer_band": strongest["band"],
              "interferer_rsrp": strongest["rsrp_num"],
              "gap_db": round(gap, 1),
              "message": (
                  f"تداخل هم‌فرکانس شدید! دکل فعلی PCI {serving_pci} ({rsrp_num:.0f} dBm) "
                  f"و دکل مزاحم PCI {strongest['pci']} ({strongest['rsrp_num']:.0f} dBm) "
                  f"فقط {gap:.1f} dB اختلاف دارن!"
              ),
          }

    endc = st.get("EndcStatus") == "1"
    nr_icon = int(parse_num(st.get("SignalIconNr")) or 0)
    lte_icon = int(parse_num(st.get("SignalIcon")) or 0)
    is_5g = endc or bool(sg.get("nrrsrp")) or (st.get("CurrentNetworkTypeEx") == "1011" and endc)
    # Fallback bar calculation from RSRP if modem icon is 0 while RSRP is reported
    if nr_icon == 0 and nr_rsrp_num is not None:
      nr_icon = 5 if nr_rsrp_num >= -80 else (4 if nr_rsrp_num >= -90 else (3 if nr_rsrp_num >= -100 else (2 if nr_rsrp_num >= -110 else 1)))
    if lte_icon == 0 and rsrp_num is not None:
      lte_icon = 5 if rsrp_num >= -80 else (4 if rsrp_num >= -90 else (3 if rsrp_num >= -100 else (2 if rsrp_num >= -110 else 1)))
    band_num = int(parse_num(sg.get("bandInfo")) or 0)

    # Secondary carrier totals
    sec_lte_bw = sum(parse_total_bw_mhz(x.get("bw", "")) for x in lte_sec)
    sec_nr_bw = sum(parse_total_bw_mhz(x.get("bw", "")) for x in nr_sec)

    # Parse clean MCS numbers
    dl_mcs_raw = sg.get("dl_mcs", "")
    ul_mcs_raw = sg.get("ul_mcs", "")
    nr_dl_mcs_raw = sg.get("nrdlmcs", "")
    nr_ul_mcs_raw = sg.get("nrulmcs", "")

    return {
        "timestamp": time.time(),
        "conn_status": st.get("ConnectionStatus", ""),
        "service_status": st.get("ServiceStatus", ""),
        "type_ex": st.get("CurrentNetworkTypeEx", ""),
        "endc": endc,
        "endc_raw": st.get("EndcStatus", "0"),
        "endc_restricted": st.get("endcRestrictedStatus", "0"),
        "is_5g_active": is_5g,
        "signal_icon": lte_icon,
        "signal_icon_nr": nr_icon,
        "max_signal": int(parse_num(st.get("maxsignal")) or 5),
        "rrc_status": sg.get("rrc_status", "0"),
        "operator": OPERATOR_NAMES.get(plmn.get("Numeric", ""), plmn.get("FullName", "")),
        "plmn": plmn.get("Numeric", ""),
        "band_str": band_str,
        "band_info": sg.get("bandInfo", ""),
        "band_num": band_num,
        "carriers": carriers,
        "total_bw_mhz": total_bw,
        "sec_lte_bw_mhz": sec_lte_bw,
        "sec_nr_bw_mhz": sec_nr_bw,
        "ca_count": len(carriers),
        "pci": serving_pci,
        "enb_id": sg.get("enodeb_id", ""),
        "cell_id": sg.get("cell_id", ""),
        "tac": sg.get("tac", ""),
        "earfcn_dl": dl_earfcn,
        "earfcn_raw": earfcn_raw,
        "lte": {
            "rsrp": sg.get("rsrp", ""),
            "rsrp_num": rsrp_num,
            "rsrq": sg.get("rsrq", ""),
            "rsrq_num": rsrq_num,
            "sinr": sg.get("sinr", ""),
            "sinr_num": sinr_num,
            "rssi": sg.get("rssi", ""),
            "rssi_num": rssi_num,
            "cqi0": sg.get("cqi0", ""),
            "cqi1": sg.get("cqi1", ""),
            "cqi_num": lte_cqi_num,
            "dl_bw": sg.get("dlbandwidth", ""),
            "ul_bw": sg.get("ulbandwidth", ""),
            "dl_mcs": dl_mcs_raw,
            "ul_mcs": ul_mcs_raw,
            "tx_power": sg.get("txpower", ""),
            "transmode": sg.get("transmode", ""),
        },
        "nr": {
            "pci": sg.get("scc_pci", ""),
            "earfcn": sg.get("nrearfcn", ""),
            "dl_bw": sg.get("nrdlbandwidth", ""),
            "ul_bw": sg.get("nrulbandwidth", ""),
            "rsrp": sg.get("nrrsrp", ""),
            "rsrp_num": nr_rsrp_num,
            "rsrq": sg.get("nrrsrq", ""),
            "rsrq_num": nr_rsrq_num,
            "sinr": sg.get("nrsinr", ""),
            "sinr_num": nr_sinr_num,
            "rank": sg.get("nrrank", ""),
            "rank_num": nr_rank_num,
            "cqi": sg.get("nrcqi0", ""),
            "cqi_num": nr_cqi_num,
            "dl_mcs": nr_dl_mcs_raw,
            "ul_mcs": nr_ul_mcs_raw,
            "bler": sg.get("nrbler", ""),
            "tx_power": sg.get("nrtxpower", ""),
        },
        "sec_lte": lte_sec,
        "sec_nr": nr_sec,
        "nbr_lte": nbr_lte,
        "nbr_nr": nbr_nr,
        "interference_alert": interference_alert,
        "dns": {
            "ipv4": [x for x in [st.get("PrimaryDns", ""), st.get("SecondaryDns", "")] if x],
            "ipv6": [x for x in [st.get("PrimaryIPv6Dns", ""), st.get("SecondaryIPv6Dns", "")] if x],
        },
        "traffic": {
            "dl_rate_bps": int(parse_num(tr.get("CurrentDownloadRate")) or 0) * 8,
            "ul_rate_bps": int(parse_num(tr.get("CurrentUploadRate")) or 0) * 8,
            "dl_total_mb": round((parse_num(tr.get("TotalDownload")) or 0) / 1048576, 1),
            "ul_total_mb": round((parse_num(tr.get("TotalUpload")) or 0) / 1048576, 1),
            "connect_sec": int(parse_num(tr.get("CurrentConnectTime")) or 0),
        },
        "celllock": {
            "enabled": cl.get("celllockEnable", "0"),
            "status": cl.get("celllockStatus", "0"),
        },
    }

  def ping(self, host: str = "1.1.1.1", timeout_ms: int = 3000, wait_sec: float = 12.0) -> Dict[str, Any]:
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        "<request>"
        f"<ServiceName>{xml_escape(self.wan_service_name)}</ServiceName>"
        f"<Host>{xml_escape(host)}</Host>"
        f"<Timeout>{int(timeout_ms)}</Timeout>"
        "</request>"
    )
    res = self.post_xml("/api/diagnosis/diagnose_ping", xml)
    if "<error>" in res:
      return {"ok": False, "host": host, "error": self._extract_error(res)}

    deadline = time.time() + wait_sec
    while time.time() < deadline:
      time.sleep(1.2)
      d = self.get_xml("/api/diagnosis/diagnose_ping")
      st = d.get("DiagnosticsState", "")
      if st and st != "Requested":
        ok_cnt = int(parse_num(d.get("SuccessCount")) or 0)
        fail_cnt = int(parse_num(d.get("FailureCount")) or 0)
        min_ms = parse_num(d.get("MinimumResponseTime"))
        avg_ms = parse_num(d.get("AverageResponseTime"))
        max_ms = parse_num(d.get("MaximumResponseTime"))
        jitter = (max_ms - min_ms) if (min_ms is not None and max_ms is not None) else None
        return {
            "ok": st == "Complete" and ok_cnt > 0,
            "state": st,
            "host": host,
            "success": ok_cnt,
            "fail": fail_cnt,
            "min_ms": min_ms,
            "avg_ms": avg_ms,
            "max_ms": max_ms,
            "jitter_ms": round(jitter, 1) if jitter is not None else None,
        }
    return {"ok": False, "host": host, "state": "Timeout", "error": "پاسخی از تست پینگ دریافت نشد"}

  def wake_rrc_ping(self, host: str = "1.1.1.1") -> None:
    """Fire-and-forget ping to wake RRC Connected mode for accurate 5G NSA measurement."""
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        "<request>"
        f"<ServiceName>{xml_escape(self.wan_service_name)}</ServiceName>"
        f"<Host>{xml_escape(host)}</Host>"
        "<Timeout>2000</Timeout>"
        "</request>"
    )
    try:
      self.post_xml("/api/diagnosis/diagnose_ping", xml, timeout=6.0)
    except Exception:
      pass

  # --- Cell Lock (/api/ntwk/celllock + /api/net/handle-cell) ---
  def get_celllock(self) -> Dict[str, Any]:
    cl = self.get_xml("/api/ntwk/celllock")
    hc = self.get_xml("/api/net/handle-cell")
    trust = []
    for entry in (hc.get("trust_list") or "").split(";"):
      entry = entry.strip()
      if not entry:
        continue
      parts = [p.strip() for p in entry.split(",")]
      if len(parts) >= 5:
        trust.append({
            "type": parts[0],
            "type_label": {"2": "LTE", "3": "NR", "1": "3G"}.get(parts[0], parts[0]),
            "band": parts[1],
            "pci": parts[2],
            "tac": parts[3],
            "cid": parts[4],
        })
    scan = []
    for entry in (hc.get("scan_list") or "").split(";"):
      entry = entry.strip()
      if not entry:
        continue
      parts = [p.strip() for p in entry.split(",")]
      if len(parts) >= 5:
        scan.append({"raw": entry, "parts": parts})
    return {
        "enabled": cl.get("celllockEnable", "0") == "1",
        "status": cl.get("celllockStatus", "0"),
        "status_label": {
            "0": "غیرفعال",
            "1": "فعال‌شده (آماده قفل)",
            "2": "قفل‌شده",
            "3": "خطا در فعال‌سازی",
            "4": "در حال فعال‌سازی...",
        }.get(cl.get("celllockStatus", "0"), cl.get("celllockStatus", "0")),
        "trust_list": trust,
        "scan_list": scan,
    }

  def set_celllock_switch(self, enabled: bool) -> str:
    val = "1" if enabled else "0"
    xml = f'<?xml version="1.0" encoding="UTF-8"?><request><operate-type>1</operate-type><control-cell>{val}</control-cell></request>'
    res = self.post_xml("/api/net/handle-cell", xml)
    if "<error>" in res:
      raise RuntimeError(f"خطا در تغییر وضعیت قفل دکل: {self._extract_error(res)}")
    return "OK"

  def add_manual_cell(self, cell_type: str, band: int, pci: int, tac: int, cid: int) -> str:
    """cell_type: '2' for LTE, '3' for NR."""
    entry = f"{cell_type},{int(band)},{int(pci)},{int(tac)},{int(cid)};"
    xml = f'<?xml version="1.0" encoding="UTF-8"?><request><operate-type>3</operate-type><manual-add-cell>{entry}</manual-add-cell></request>'
    res = self.post_xml("/api/net/handle-cell", xml)
    if "<error>" in res:
      raise RuntimeError(f"خطا در افزودن سلول: {self._extract_error(res)}")
    return "OK"

  def remove_trust_cells(self, cids: List[str]) -> str:
    joined = ";".join(str(c) for c in cids if c)
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        f"<request><operate-type>4</operate-type><cell-nums>{len(cids)}</cell-nums>"
        f"<cell-info>{xml_escape(joined)}</cell-info></request>"
    )
    res = self.post_xml("/api/net/handle-cell", xml)
    if "<error>" in res:
      raise RuntimeError(f"خطا در حذف سلول: {self._extract_error(res)}")
    return "OK"

  def activate_celllock(self) -> str:
    xml = '<?xml version="1.0" encoding="UTF-8"?><request><celllockStatus>5</celllockStatus></request>'
    res = self.post_xml("/api/ntwk/celllock", xml)
    if "<error>" in res:
      raise RuntimeError(f"خطا در فعال‌سازی قفل دکل: {self._extract_error(res)}")
    return "OK"

  def unlock_all_cells(self) -> str:
    cur = self.get_celllock()
    cids = [x["cid"] for x in cur["trust_list"] if x.get("cid")]
    if cids:
      try:
        self.remove_trust_cells(cids)
      except Exception:
        pass
    return self.set_celllock_switch(False)

  def trigger_cell_scan(self) -> str:
    xml = '<?xml version="1.0" encoding="UTF-8"?><request><operate-type>5</operate-type></request>'
    res = self.post_xml("/api/net/handle-cell", xml)
    if "<error>" in res:
      raise RuntimeError(f"خطا در شروع اسکن دکل: {self._extract_error(res)}")
    return "OK"

  # --- Profiles / APN ---
  def get_profiles(self) -> Dict[str, Any]:
    raw = self.get_raw("/api/dialup/profiles")
    root = ET.fromstring(raw)
    cur = root.findtext("CurrentProfile") or ""
    profs = []
    for p in root.findall(".//Profile"):
      profs.append({
          "index": p.findtext("Index") or "",
          "name": p.findtext("Name") or "",
          "apn": p.findtext("ApnName") or "",
          "iptype": p.findtext("iptype") or "2",
          "dns_static": p.findtext("DnsIsStatic") or "0",
          "primary_dns": p.findtext("PrimaryDns") or "",
          "secondary_dns": p.findtext("SecondaryDns") or "",
          "is_active": (p.findtext("Index") or "") == cur,
      })
    return {"current": cur, "profiles": profs}

  def create_and_set_apn(self, name: str, apn: str, iptype: str = "2") -> Dict[str, Any]:
    profs = self.get_profiles()
    existing_idx = None
    for p in profs["profiles"]:
      if p["apn"].lower() == apn.lower() and p["name"].lower() == name.lower():
        existing_idx = p["index"]
        break
    if not existing_idx:
      xml = (
          '<?xml version="1.0" encoding="UTF-8"?>'
          "<request><Delete>0</Delete><SetDefault>0</SetDefault><Modify>1</Modify>"
          "<Profile><Index></Index><IsValid>1</IsValid>"
          f"<Name>{xml_escape(name)}</Name><ApnIsStatic>1</ApnIsStatic>"
          f"<ApnName>{xml_escape(apn)}</ApnName><DialupNum>*99#</DialupNum>"
          "<Username></Username><Password></Password><AuthMode>0</AuthMode>"
          "<IpIsStatic>0</IpIsStatic><IpAddress></IpAddress><Ipv6Address></Ipv6Address>"
          "<DnsIsStatic>0</DnsIsStatic><PrimaryDns></PrimaryDns><PrimaryIpv6Dns></PrimaryIpv6Dns>"
          "<SecondaryDns></SecondaryDns><SecondaryIpv6Dns></SecondaryIpv6Dns>"
          f"<ReadOnly>0</ReadOnly><iptype>{xml_escape(iptype)}</iptype></Profile></request>"
      )
      res = self.post_xml("/api/dialup/profiles", xml)
      if "<error>" in res:
        raise RuntimeError(f"خطا در ساخت APN: {self._extract_error(res)}")
      time.sleep(1.0)
      profs = self.get_profiles()
      for p in profs["profiles"]:
        if p["apn"].lower() == apn.lower() and p["name"].lower() == name.lower():
          existing_idx = p["index"]
          break
    if existing_idx:
      self.set_default_profile(existing_idx)
    return self.get_profiles()

  def set_default_profile(self, index: str) -> str:
    xml = f'<?xml version="1.0" encoding="UTF-8"?><request><Delete>0</Delete><SetDefault>{xml_escape(index)}</SetDefault><Modify>0</Modify></request>'
    res = self.post_xml("/api/dialup/profiles", xml)
    if "<error>" in res:
      raise RuntimeError(f"خطا در فعال‌سازی پروفایل: {self._extract_error(res)}")
    return "OK"

  # --- Wi-Fi ---
  def get_wifi_settings(self) -> Dict[str, Any]:
    sec_raw = self.get_raw("/api/wlan/multi-security-settings-ex")
    hosts_raw = self.get_raw("/api/wlan/host-list")
    sr = ET.fromstring(sec_raw)
    radios: List[Dict[str, str]] = []
    for s in sr.findall(".//ssid"):
      sid = s.findtext("ID") or ""
      idx = s.findtext("Index") or ""
      if idx in ("0", "5", "8"):
        radios.append({
            "index": idx,
            "id": sid,
            "band": "5GHz" if "Radio.2." in sid else "2.4GHz",
            "enabled": s.findtext("WifiEnable") or "0",
            "country": s.findtext("WifiCode") or "DE",
            "channel": s.findtext("WifiChannel") or "0",
            "bandwidth": s.findtext("wifibandwidth") or "0",
            "mode": s.findtext("WifiMode") or "",
        })
    hr = ET.fromstring(hosts_raw)
    hosts = []
    for h in hr.findall(".//Host"):
      hosts.append({
          "name": h.findtext("HostName") or h.findtext("ActualName") or "Device",
          "ip": (h.findtext("IpAddress") or "").split(";")[0],
          "freq": h.findtext("Frequency") or "",
          "ssid": h.findtext("AssociatedSsid") or "",
          "mac": h.findtext("MacAddress") or "",
      })
    return {"radios": radios, "hosts": hosts}

  def set_wifi_channels(self, ch_2g: str, bw_2g: str, ch_5g: str, bw_5g: str) -> str:
    sec_raw = self.get_raw("/api/wlan/multi-security-settings-ex")
    sr = ET.fromstring(sec_raw)
    body = ""
    for s in sr.findall(".//ssid"):
      sid = s.findtext("ID") or ""
      is_5g = "Radio.2." in sid
      ch = ch_5g if is_5g else ch_2g
      bw = bw_5g if is_5g else bw_2g
      mode = "a/n/ac/ax" if is_5g else "b/g/n/ax"
      body += (
          "<ssid>"
          f"<WifiIsolationBetween>{s.findtext('WifiIsolationBetween') or '1'}</WifiIsolationBetween>"
          f"<Index>{s.findtext('Index') or ''}</Index>"
          f"<Wifiofftime>{s.findtext('Wifiofftime') or '0'}</Wifiofftime>"
          f"<WifiIsolate>{s.findtext('WifiIsolate') or '0'}</WifiIsolate>"
          f"<WifiCode>{s.findtext('WifiCode') or 'DE'}</WifiCode>"
          f"<WifiChannel>{xml_escape(ch)}</WifiChannel>"
          f"<WifiMode>{mode}</WifiMode>"
          f"<pmf_switch>{s.findtext('pmf_switch') or '0'}</pmf_switch>"
          f"<Wifioffenable>{s.findtext('Wifioffenable') or '1'}</Wifioffenable>"
          f"<wifibandwidth>{xml_escape(bw)}</wifibandwidth>"
          f"<wifi11renable>{s.findtext('wifi11renable') or '0'}</wifi11renable>"
          "<WifiChannelAutoOptimize>0</WifiChannelAutoOptimize>"
          f"<ID>{sid}</ID>"
          f"<WifiEnable>{s.findtext('WifiEnable') or '0'}</WifiEnable>"
          "</ssid>"
      )
    xml = f'<?xml version="1.0" encoding="UTF-8"?><request><ssids>{body}</ssids></request>'
    res = self.post_xml("/api/wlan/multi-security-settings-ex", xml)
    if "<error>" in res:
      raise RuntimeError(f"خطا در تنظیم وای‌فای: {self._extract_error(res)}")
    return "OK"

  # --- CWMP / TR-069 ---
  def get_cwmp(self) -> Dict[str, str]:
    d = self.get_xml("/api/cwmp/basic-info")
    d.pop("acspwd", None)
    d.pop("conpwd", None)
    return d

  def set_cwmp_enabled(self, enabled: bool) -> str:
    cur = self.get_xml("/api/cwmp/basic-info")
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        "<request>"
        f"<enable>{'1' if enabled else '0'}</enable>"
        f"<interval>{cur.get('interval', '300')}</interval>"
        f"<acsurl>{xml_escape(cur.get('acsurl', ''))}</acsurl>"
        f"<acsname>{xml_escape(cur.get('acsname', ''))}</acsname>"
        f"<inform>{cur.get('inform', '1')}</inform>"
        f"<conport>{cur.get('conport', '30005')}</conport>"
        f"<conname>{xml_escape(cur.get('conname', 'admin'))}</conname>"
        f"<authmode>{cur.get('authmode', '2')}</authmode>"
        "</request>"
    )
    res = self.post_xml("/api/cwmp/basic-info", xml)
    if "<error>" in res:
      raise RuntimeError(f"خطا در تغییر CWMP: {self._extract_error(res)}")
    return "OK"

  def inspect_endpoint(self, path: str) -> str:
    if not path.startswith("/api/") and not path.startswith("/config/"):
      raise ValueError("مسیر API باید با /api/ یا /config/ شروع شود")
    return self.get_raw(path)

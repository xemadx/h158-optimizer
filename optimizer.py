"""H158-381 Optimizer Engine — Scoring, Backup/Revert, Position Finder & Auto-Scan."""

from __future__ import annotations

import json
import os
import threading
import time
from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Dict, List, Optional

from h158_api import H158Client, MODE_LABELS_BY_KEY, bands_to_hex

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKUP_PATH = os.path.join(BASE_DIR, "backup_baseline.json")
RESULTS_PATH = os.path.join(BASE_DIR, "last_scan_results.json")


def clamp(v: float, lo: float, hi: float) -> float:
  return max(lo, min(hi, v))


def compute_position_score(snap: Dict[str, Any]) -> Dict[str, Any]:
  """Compute a 0-100 live signal quality score tailored for 5G NSA/SA placement."""
  lte = snap.get("lte", {})
  nr = snap.get("nr", {})
  is_5g = bool(snap.get("is_5g_active"))
  bw = float(snap.get("total_bw_mhz") or 0.0)

  lte_rsrp = lte.get("rsrp_num")
  lte_sinr = lte.get("sinr_num")
  lte_rsrq = lte.get("rsrq_num")
  nr_rsrp = nr.get("rsrp_num")
  nr_sinr = nr.get("sinr_num")
  nr_rsrq = nr.get("rsrq_num")
  nr_rank = nr.get("rank_num")

  # LTE component (0..45 when 5G active, 0..100 when LTE only)
  lte_rsrp_s = clamp(((lte_rsrp if lte_rsrp is not None else -120) + 115) / 40, 0, 1)
  lte_sinr_s = clamp(((lte_sinr if lte_sinr is not None else -20) + 15) / 35, 0, 1)
  lte_rsrq_s = clamp(((lte_rsrq if lte_rsrq is not None else -22) + 20) / 13, 0, 1)
  lte_score = (0.30 * lte_rsrp_s + 0.50 * lte_sinr_s + 0.20 * lte_rsrq_s) * 100

  if is_5g and (nr_rsrp is not None or nr_sinr is not None):
    nr_rsrp_s = clamp(((nr_rsrp if nr_rsrp is not None else -120) + 115) / 40, 0, 1)
    nr_sinr_s = clamp(((nr_sinr if nr_sinr is not None else -15) + 10) / 35, 0, 1)
    nr_rsrq_s = clamp(((nr_rsrq if nr_rsrq is not None else -22) + 20) / 13, 0, 1)
    rank_bonus = 6.0 if (nr_rank or 0) >= 2 else 0.0
    bw_bonus = clamp(bw / 140.0, 0, 1) * 10.0
    nr_score = (0.28 * nr_rsrp_s + 0.52 * nr_sinr_s + 0.20 * nr_rsrq_s) * 100
    total = clamp(0.28 * lte_score + 0.56 * nr_score + rank_bonus + bw_bonus, 0, 100)
  else:
    bw_bonus = clamp(bw / 60.0, 0, 1) * 8.0
    total = clamp(0.62 * lte_score + bw_bonus, 0, 62)

  # Penalize severe co-channel crossfire
  if snap.get("interference_alert"):
    lvl = snap["interference_alert"]["level"]
    total = max(0, total - (10 if lvl == "danger" else 5))

  score = int(round(total))
  if score >= 80:
    grade = "عالی"
    color = "good"
  elif score >= 62:
    grade = "خوب"
    color = "ok"
  elif score >= 42:
    grade = "متوسط / پرنویز"
    color = "warn"
  else:
    grade = "ضعیف / تداخل شدید"
    color = "bad"

  # Concrete placement tips based on real metrics
  tips: List[str] = []
  if snap.get("interference_alert"):
    a = snap["interference_alert"]
    tips.append(f"تداخل شدید بین PCI {a['serving_pci']} و PCI {a['interferer_pci']} (اختلاف {a['gap_db']} dB) — مودم را کنار دیوار یا پنجره با جهت متفاوت بگذارید تا یکی از دکل‌ها غالب شود.")
  if nr_sinr is not None and nr_sinr < 5:
    tips.append(f"نویز 5G بالاست (NR SINR = {nr_sinr:.0f} dB) — هدف: رساندن آن به بالای +10 dB.")
  if lte_sinr is not None and lte_sinr < 0:
    tips.append(f"نویز لنگر 4G بالاست (LTE SINR = {lte_sinr:.0f} dB) — با چرخاندن زاویه مودم 45° تغییر را ببینید.")
  if is_5g and (nr_rank or 0) == 1:
    tips.append("MIMO 5G روی Rank 1 است؛ با جابه‌جایی کوچک، رسیدن به Rank 2 سرعت را تقریباً دو برابر می‌کند.")
  if not is_5g:
    tips.append("الان پایه‌ی 5G غیرفعال است؛ هنگام مصرف واقعی یا در نقطه بهتر روی N78 فعال می‌شود.")
  if not tips:
    tips.append("سیگنال و نویز در وضعیت بسیار خوبی هستند! این نقطه برای قفل دکل (Cell Lock) عالی است.")

  return {
      "score": score,
      "grade": grade,
      "color": color,
      "lte_score": int(round(lte_score)),
      "tips": tips,
  }


@dataclass
class ScanCandidate:
  mode_key: str
  bands: List[int]
  label: str = ""
  cell_lock: Optional[Dict[str, Any]] = None  # optional future cell lock tuple

  def __post_init__(self) -> None:
    if not self.label:
      m_lbl = MODE_LABELS_BY_KEY.get(self.mode_key, self.mode_key)
      b_lbl = "+".join(f"B{b}" for b in sorted(self.bands)) if self.bands else "Auto"
      self.label = f"{m_lbl} | {b_lbl}"
      if self.cell_lock:
        self.label += f" | PCI {self.cell_lock['pci']}"


@dataclass
class ScanResult:
  rank: int
  mode_key: str
  mode_label: str
  bands: List[int]
  band_hex: str
  label: str
  connected_ratio: str
  fiveg_ratio: str
  fiveg_pct: float
  avg_bw_mhz: float
  max_bw_mhz: float
  avg_lte_rsrp: Optional[float]
  avg_lte_sinr: Optional[float]
  avg_nr_rsrp: Optional[float]
  avg_nr_sinr: Optional[float]
  ping_avg_ms: Optional[float]
  ping_jitter_ms: Optional[float]
  ping_fail: int
  lte_pcis: List[str]
  nr_pcis: List[str]
  bands_seen: List[str]
  best_enb: str
  best_cell_id: str
  best_tac: str
  best_earfcn: str
  score: float
  stability_note: str
  samples: List[Dict[str, Any]] = field(default_factory=list)


def save_baseline(client: H158Client) -> Dict[str, Any]:
  nm = client.get_net_mode()
  cl = client.get_celllock()
  profs = client.get_profiles()
  data = {
      "saved_at": time.strftime("%Y-%m-%d %H:%M:%S"),
      "base_url": client.base_url,
      "net_mode": nm,
      "celllock": {"enabled": cl["enabled"], "trust_list": cl["trust_list"]},
      "current_profile": profs.get("current"),
  }
  with open(BACKUP_PATH, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
  return data


def load_baseline() -> Optional[Dict[str, Any]]:
  if not os.path.exists(BACKUP_PATH):
    return None
  try:
    with open(BACKUP_PATH, "r", encoding="utf-8") as f:
      return json.load(f)
  except Exception:
    return None


def restore_baseline(client: H158Client) -> Dict[str, Any]:
  base = load_baseline()
  if not base:
    raise RuntimeError("فایل بکاپ اولیه (backup_baseline.json) پیدا نشد!")
  nm = base.get("net_mode", {})
  mode_key = nm.get("mode_key", "sa_nsa")
  bands = nm.get("lte_bands") or [1, 3, 7, 8, 20, 28, 38, 40, 41, 42]
  client.set_net_mode(mode_key, bands)
  cl = base.get("celllock", {})
  if not cl.get("enabled"):
    try:
      client.unlock_all_cells()
    except Exception:
      pass
  return {"ok": True, "restored": base}


def load_saved_results() -> List[Dict[str, Any]]:
  if not os.path.exists(RESULTS_PATH):
    return []
  try:
    with open(RESULTS_PATH, "r", encoding="utf-8") as f:
      return json.load(f)
  except Exception:
    return []


def save_results(results: List[Dict[str, Any]]) -> None:
  with open(RESULTS_PATH, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)


def generate_candidates(scan_type: str, supported_bands: List[int]) -> List[ScanCandidate]:
  sup = set(supported_bands)
  filt = lambda bs: [b for b in bs if b in sup]

  candidates: List[ScanCandidate] = []
  def add(mode_key: str, bs: List[int]) -> None:
    fb = sorted(set(filt(bs)))
    if not fb:
      return
    key = (mode_key, tuple(fb))
    if all((c.mode_key, tuple(sorted(c.bands))) != key for c in candidates):
      candidates.append(ScanCandidate(mode_key=mode_key, bands=fb))

  if scan_type == "5g_stability":
    add("nsa", [7])
    add("nsa", [3, 7])
    add("nsa", [1, 3, 7])
    add("nsa", [40])
    add("nsa", [1, 3, 7, 40])
    add("nsa", [3])
    add("nsa", [1])
  elif scan_type == "quick":
    add("nsa", [7])
    add("nsa", [3, 7])
    add("nsa", [1, 3, 7])
    add("nsa", [40])
    add("nsa", [1, 7])
    add("nsa", [1, 3, 7, 40])
    add("sa_nsa", [1, 3, 7])
  else:  # full
    add("nsa", [1])
    add("nsa", [3])
    add("nsa", [7])
    add("nsa", [8])
    add("nsa", [40])
    add("nsa", [41])
    add("nsa", [42])
    add("nsa", [3, 7])
    add("nsa", [1, 7])
    add("nsa", [1, 3])
    add("nsa", [1, 3, 7])
    add("nsa", [7, 40])
    add("nsa", [3, 40])
    add("nsa", [1, 3, 7, 40])
    add("sa_nsa", [1, 3, 7, 40])
    add("4g", [1, 3, 7])
    add("4g_tdd", [38, 40, 41, 42])

  return candidates


def _avg(vals: List[Optional[float]]) -> Optional[float]:
  xs = [v for v in vals if v is not None]
  return round(sum(xs) / len(xs), 1) if xs else None


def score_candidate_result(
    fiveg_pct: float,
    conn_pct: float,
    avg_bw: float,
    avg_lte_sinr: Optional[float],
    avg_lte_rsrp: Optional[float],
    avg_nr_sinr: Optional[float],
    avg_nr_rsrp: Optional[float],
    ping_avg: Optional[float],
    ping_jitter: Optional[float],
    ping_fail: int,
    lte_pci_flaps: int,
    nr_pci_flaps: int,
) -> float:
  if conn_pct <= 0:
    return 0.0
  # Stability (5G hold ratio + connectivity + low flapping) is weighted heavily!
  score = 0.0
  score += (conn_pct / 100.0) * 15.0
  score += (fiveg_pct / 100.0) * 32.0
  score += clamp(avg_bw / 140.0, 0, 1) * 12.0

  if avg_nr_rsrp is not None:
    score += clamp((avg_nr_rsrp + 115) / 40, 0, 1) * 9.0
  if avg_nr_sinr is not None:
    score += clamp((avg_nr_sinr + 10) / 35, 0, 1) * 12.0
  if avg_lte_rsrp is not None:
    score += clamp((avg_lte_rsrp + 115) / 40, 0, 1) * 4.0
  if avg_lte_sinr is not None:
    score += clamp((avg_lte_sinr + 15) / 35, 0, 1) * 8.0

  if ping_avg is not None:
    score += clamp((180.0 - ping_avg) / 150.0, 0, 1) * 8.0
  if ping_jitter is not None:
    score -= clamp(ping_jitter / 120.0, 0, 1) * 8.0
  score -= ping_fail * 4.0

  # Penalize cell hopping / flapping!
  score -= max(0, lte_pci_flaps) * 2.5
  score -= max(0, nr_pci_flaps) * 3.0
  return round(clamp(score, 0, 100), 1)


class OptimizerRunner:
  """Background thread runner for auto-testing modem band/mode combinations."""

  def __init__(self, client: H158Client) -> None:
    self.client = client
    self.lock = threading.Lock()
    self.running = False
    self.stop_flag = False
    self.progress_pct = 0
    self.status_text = "آماده"
    self.logs: List[str] = []
    self.results: List[Dict[str, Any]] = load_saved_results()
    self.current_candidate = ""
    self.active_rank: Optional[int] = None
    self._thread: Optional[threading.Thread] = None

  def _log(self, msg: str) -> None:
    ts = time.strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    with self.lock:
      self.logs.append(line)
      if len(self.logs) > 200:
        self.logs = self.logs[-200:]

  def state(self) -> Dict[str, Any]:
    with self.lock:
      return {
          "running": self.running,
          "progress_pct": self.progress_pct,
          "status_text": self.status_text,
          "current_candidate": self.current_candidate,
          "logs": list(self.logs[-60:]),
          "results": list(self.results),
          "active_rank": self.active_rank,
          "has_baseline": os.path.exists(BACKUP_PATH),
      }

  def stop(self) -> None:
    with self.lock:
      self.stop_flag = True
      self.status_text = "در حال توقف پس از ترکیب فعلی..."

  def start(self, scan_type: str = "5g_stability", samples_per_combo: int = 4, auto_apply: bool = True, ping_host: str = "1.1.1.1") -> None:
    with self.lock:
      if self.running:
        raise RuntimeError("اسکن در حال اجراست!")
      self.running = True
      self.stop_flag = False
      self.progress_pct = 0
      self.logs = []
      self.results = []
      self.active_rank = None
      self.status_text = "در حال بکاپ گرفتن از تنظیمات اولیه..."
    self._thread = threading.Thread(
        target=self._run,
        args=(scan_type, max(2, min(8, int(samples_per_combo))), auto_apply, ping_host),
        daemon=True,
    )
    self._thread.start()

  def _run(self, scan_type: str, samples_n: int, auto_apply: bool, ping_host: str) -> None:
    try:
      if not os.path.exists(BACKUP_PATH):
        save_baseline(self.client)
        self._log("بکاپ اولیه در backup_baseline.json ذخیره شد.")
      else:
        self._log("بکاپ اولیه قبلی موجود است (محفوظ ماند).")

      # Disable cell lock temporarily if active so band tests work cleanly
      cl = self.client.get_celllock()
      if cl["enabled"]:
        self._log("قفل دکل قبلی برای انجام تست بی‌طرف موقتاً غیرفعال شد.")
        self.client.set_celllock_switch(False)

      sup_bands = self.client.get_supported_lte_bands()
      candidates = generate_candidates(scan_type, sup_bands)
      self._log(f"شروع اسکن '{scan_type}' با {len(candidates)} ترکیب و {samples_n} نمونه فعال برای هر ترکیب...")

      raw_results: List[ScanResult] = []
      for idx, cand in enumerate(candidates):
        if self.stop_flag:
          self._log("تست توسط کاربر متوقف شد.")
          break

        with self.lock:
          self.current_candidate = cand.label
          self.status_text = f"تست ({idx + 1}/{len(candidates)}): {cand.label}"
          self.progress_pct = int(round((idx / max(1, len(candidates))) * 95))

        self._log(f">>> تست {cand.label} ...")
        try:
          self.client.set_net_mode(cand.mode_key, cand.bands)
        except Exception as e:
          self._log(f"  خطا در اعمال: {e}")
          continue

        time.sleep(3.5)
        snaps = []
        conn_ok = 0
        fiveg_ok = 0
        lte_pcis = set()
        nr_pcis = set()
        bands_seen = set()
        best_enb = ""
        best_cid = ""
        best_tac = ""
        best_earfcn = ""

        for s_i in range(samples_n):
          if self.stop_flag:
            break
          self.client.wake_rrc_ping(ping_host)
          time.sleep(2.2)
          try:
            sn = self.client.get_live_snapshot()
          except Exception:
            continue
          snaps.append({
              "conn": sn["conn_status"],
              "endc": sn["endc"],
              "band": sn["band_str"],
              "bw": sn["total_bw_mhz"],
              "pci": sn["pci"],
              "lte_rsrp": sn["lte"]["rsrp_num"],
              "lte_sinr": sn["lte"]["sinr_num"],
              "nr_pci": sn["nr"]["pci"],
              "nr_rsrp": sn["nr"]["rsrp_num"],
              "nr_sinr": sn["nr"]["sinr_num"],
          })
          if sn["conn_status"] == "901":
            conn_ok += 1
          if sn["is_5g_active"]:
            fiveg_ok += 1
          if sn["pci"]:
            lte_pcis.add(sn["pci"])
          if sn["nr"]["pci"]:
            nr_pcis.add(sn["nr"]["pci"])
          if sn["band_str"]:
            bands_seen.add(sn["band_str"])
          if not best_enb and sn["enb_id"]:
            best_enb = sn["enb_id"]
            best_cid = sn["cell_id"]
            best_tac = sn["tac"]
            best_earfcn = sn["earfcn_dl"]

        # One clean measured ping if connected
        ping_avg = None
        ping_jitter = None
        ping_fail = 0
        if conn_ok > 0 and not self.stop_flag:
          pr = self.client.ping(ping_host, timeout_ms=2500, wait_sec=10.0)
          if pr.get("ok"):
            ping_avg = pr.get("avg_ms")
            ping_jitter = pr.get("jitter_ms")
            ping_fail = int(pr.get("fail") or 0)
          else:
            ping_fail = 3

        n_s = max(1, len(snaps))
        conn_pct = (conn_ok / n_s) * 100.0
        fiveg_pct = (fiveg_ok / n_s) * 100.0
        avg_bw = round(sum(x["bw"] for x in snaps) / n_s, 1) if snaps else 0.0
        max_bw = max((x["bw"] for x in snaps), default=0.0)
        avg_lte_rsrp = _avg([x["lte_rsrp"] for x in snaps])
        avg_lte_sinr = _avg([x["lte_sinr"] for x in snaps])
        avg_nr_rsrp = _avg([x["nr_rsrp"] for x in snaps])
        avg_nr_sinr = _avg([x["nr_sinr"] for x in snaps])

        sc = score_candidate_result(
            fiveg_pct=fiveg_pct,
            conn_pct=conn_pct,
            avg_bw=avg_bw,
            avg_lte_sinr=avg_lte_sinr,
            avg_lte_rsrp=avg_lte_rsrp,
            avg_nr_sinr=avg_nr_sinr,
            avg_nr_rsrp=avg_nr_rsrp,
            ping_avg=ping_avg,
            ping_jitter=ping_jitter,
            ping_fail=ping_fail,
            lte_pci_flaps=max(0, len(lte_pcis) - 1),
            nr_pci_flaps=max(0, len(nr_pcis) - 1),
        )

        notes = []
        if fiveg_pct == 100:
          notes.append("5G ثابت (بدون پرش)")
        elif fiveg_pct > 0:
          notes.append(f"5G {int(round(fiveg_pct))}%")
        else:
          notes.append("فقط 4G")
        if len(lte_pcis) <= 1 and len(nr_pcis) <= 1 and conn_ok > 0:
          notes.append("PCI قفل/ثابت")
        elif len(nr_pcis) > 1:
          notes.append(f"پرش NR ({','.join(sorted(nr_pcis))})")

        res_item = ScanResult(
            rank=0,
            mode_key=cand.mode_key,
            mode_label=MODE_LABELS_BY_KEY.get(cand.mode_key, cand.mode_key),
            bands=cand.bands,
            band_hex=bands_to_hex(cand.bands),
            label=cand.label,
            connected_ratio=f"{conn_ok}/{len(snaps)}",
            fiveg_ratio=f"{fiveg_ok}/{len(snaps)}",
            fiveg_pct=round(fiveg_pct, 1),
            avg_bw_mhz=avg_bw,
            max_bw_mhz=max_bw,
            avg_lte_rsrp=avg_lte_rsrp,
            avg_lte_sinr=avg_lte_sinr,
            avg_nr_rsrp=avg_nr_rsrp,
            avg_nr_sinr=avg_nr_sinr,
            ping_avg_ms=ping_avg,
            ping_jitter_ms=ping_jitter,
            ping_fail=ping_fail,
            lte_pcis=sorted(lte_pcis),
            nr_pcis=sorted(nr_pcis),
            bands_seen=sorted(bands_seen),
            best_enb=best_enb,
            best_cell_id=best_cid,
            best_tac=best_tac,
            best_earfcn=best_earfcn,
            score=sc,
            stability_note=" | ".join(notes),
            samples=snaps,
        )
        raw_results.append(res_item)
        self._log(
            f"  امتیاز={sc} | 5G={fiveg_ok}/{len(snaps)} | BW={avg_bw}MHz | "
            f"NR={avg_nr_rsrp}/{avg_nr_sinr} | Ping={ping_avg}ms (jit={ping_jitter}) | PCI={sorted(lte_pcis)}/NR={sorted(nr_pcis)}"
        )

      raw_results.sort(key=lambda r: r.score, reverse=True)
      dict_results = []
      for i, r in enumerate(raw_results, start=1):
        r.rank = i
        dict_results.append(asdict(r))

      save_results(dict_results)
      with self.lock:
        self.results = dict_results

      if auto_apply and dict_results:
        top = dict_results[0]
        self._log(f"اعمال بهترین ترکیب (#1): {top['label']} (امتیاز {top['score']})")
        self.client.set_net_mode(top["mode_key"], top["bands"])
        with self.lock:
          self.active_rank = 1
        self._log("ترکیب #1 با موفقیت اعمال شد!")
      elif not dict_results:
        self._log("هیچ نتیجه‌ای ثبت نشد؛ تنظیمات اولیه برگردانده می‌شود.")
        try:
          restore_baseline(self.client)
        except Exception:
          pass

      with self.lock:
        self.progress_pct = 100
        self.status_text = "اسکن کامل شد!" if not self.stop_flag else "اسکن متوقف شد"
    except Exception as e:
      self._log(f"خطای غیرمنتظره: {e}")
      with self.lock:
        self.status_text = f"خطا: {e}"
    finally:
      with self.lock:
        self.running = False
        self.current_candidate = ""

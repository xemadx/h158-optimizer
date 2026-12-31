"""H158-381 Optimizer — Local Web Dashboard + Interactive CLI (zero dependencies)."""

from __future__ import annotations

import argparse
import getpass
import json
import os
import socket
import sys
import threading
import time
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, Optional

from h158_api import H158Client, INSPECTOR_ENDPOINTS, probe_modem_ip
from optimizer import (
    OptimizerRunner,
    compute_position_score,
    restore_baseline,
    save_baseline,
)
from web_ui import HTML_PAGE


class AppState:
  def __init__(self) -> None:
    self.client: Optional[H158Client] = None
    self.runner: Optional[OptimizerRunner] = None
    self.lock = threading.Lock()

  def require_client(self) -> H158Client:
    if not self.client or not self.client.logged_in:
      raise RuntimeError("ابتدا وارد مودم شوید.")
    return self.client

  def require_runner(self) -> OptimizerRunner:
    if not self.runner:
      raise RuntimeError("ابتدا وارد مودم شوید.")
    return self.runner


STATE = AppState()


class Handler(BaseHTTPRequestHandler):
  def log_message(self, fmt: str, *args: Any) -> None:
    return  # keep console clean

  def _send_json(self, data: Any, status: int = 200) -> None:
    raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
    self.send_response(status)
    self.send_header("Content-Type", "application/json; charset=utf-8")
    self.send_header("Cache-Control", "no-store")
    self.send_header("Content-Length", str(len(raw)))
    self.end_headers()
    self.wfile.write(raw)

  def _send_html(self, html: str) -> None:
    raw = html.encode("utf-8")
    self.send_response(200)
    self.send_header("Content-Type", "text/html; charset=utf-8")
    self.send_header("Cache-Control", "no-store")
    self.send_header("Content-Length", str(len(raw)))
    self.end_headers()
    self.wfile.write(raw)

  def _read_json(self) -> Dict[str, Any]:
    ln = int(self.headers.get("Content-Length") or 0)
    if ln <= 0:
      return {}
    return json.loads(self.rfile.read(ln).decode("utf-8"))

  def do_GET(self) -> None:
    parsed = urllib.parse.urlparse(self.path)
    p = parsed.path
    qs = urllib.parse.parse_qs(parsed.query)
    try:
      if p in ("/", "/index.html"):
        return self._send_html(HTML_PAGE)
      if p == "/fonts/Vazirmatn.woff2":
        fp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "Vazirmatn.woff2")
        if os.path.exists(fp):
          with open(fp, "rb") as f:
            raw = f.read()
          self.send_response(200)
          self.send_header("Content-Type", "font/woff2")
          self.send_header("Cache-Control", "public, max-age=31536000, immutable")
          self.send_header("Content-Length", str(len(raw)))
          self.end_headers()
          self.wfile.write(raw)
          return
        return self._send_json({"error": "Font missing"}, 404)
      if p == "/api/detect":
        return self._send_json({"url": probe_modem_ip()})
      if p == "/api/meta":
        c = STATE.require_client()
        return self._send_json({
            "supported_bands": c.get_supported_lte_bands(),
            "endpoints": INSPECTOR_ENDPOINTS,
        })
      if p == "/api/live":
        c = STATE.require_client()
        snap = c.get_live_snapshot()
        snap["score"] = compute_position_score(snap)
        return self._send_json(snap)
      if p == "/api/opt/state":
        r = STATE.require_runner()
        return self._send_json(r.state())
      if p == "/api/lock/state":
        c = STATE.require_client()
        return self._send_json({
            "net_mode": c.get_net_mode(),
            "celllock": c.get_celllock(),
        })
      if p == "/api/lab/state":
        c = STATE.require_client()
        return self._send_json({
            "profiles": c.get_profiles(),
            "wifi": c.get_wifi_settings(),
            "cwmp": c.get_cwmp(),
        })
      if p == "/api/inspect":
        c = STATE.require_client()
        target = (qs.get("path") or [""])[0]
        return self._send_json({"path": target, "body": c.inspect_endpoint(target)})
      return self._send_json({"error": "Not found"}, 404)
    except Exception as e:
      return self._send_json({"error": str(e)}, 400)

  def do_POST(self) -> None:
    p = urllib.parse.urlparse(self.path).path
    try:
      body = self._read_json()
      if p == "/api/login":
        host = (body.get("host") or "").strip() or probe_modem_ip() or "https://192.168.70.1"
        user = (body.get("username") or "Admin").strip()
        pwd = body.get("password") or ""
        if STATE.client and STATE.client.logged_in:
          STATE.client.logout()
        client = H158Client(host)
        info = client.login(user, pwd)
        with STATE.lock:
          STATE.client = client
          STATE.runner = OptimizerRunner(client)
        return self._send_json(info)

      if p == "/api/logout":
        if STATE.runner and STATE.runner.running:
          STATE.runner.stop()
        if STATE.client:
          STATE.client.logout()
        with STATE.lock:
          STATE.client = None
          STATE.runner = None
        return self._send_json({"ok": True})

      if p == "/api/wake":
        c = STATE.require_client()
        c.wake_rrc_ping(body.get("host") or "1.1.1.1")
        return self._send_json({"ok": True})

      if p == "/api/ping":
        c = STATE.require_client()
        return self._send_json(c.ping(body.get("host") or "1.1.1.1"))

      if p == "/api/opt/start":
        r = STATE.require_runner()
        r.start(
            scan_type=body.get("scan_type") or "5g_stability",
            samples_per_combo=int(body.get("samples") or 4),
            auto_apply=bool(body.get("auto_apply", True)),
            ping_host=body.get("ping_host") or "1.1.1.1",
        )
        return self._send_json({"ok": True})

      if p == "/api/opt/stop":
        r = STATE.require_runner()
        r.stop()
        return self._send_json({"ok": True})

      if p == "/api/opt/apply":
        r = STATE.require_runner()
        c = STATE.require_client()
        rank = int(body.get("rank") or 1)
        match = next((x for x in r.results if x["rank"] == rank), None)
        if not match:
          raise RuntimeError(f"رتبه #{rank} پیدا نشد.")
        c.set_net_mode(match["mode_key"], match["bands"])
        with r.lock:
          r.active_rank = rank
        return self._send_json({"ok": True, "applied": match["label"]})

      if p == "/api/baseline/save":
        c = STATE.require_client()
        return self._send_json({"ok": True, "baseline": save_baseline(c)})

      if p == "/api/baseline/restore":
        c = STATE.require_client()
        return self._send_json(restore_baseline(c))

      if p == "/api/lock/bands":
        c = STATE.require_client()
        return self._send_json(c.set_net_mode(body["mode_key"], [int(x) for x in body["bands"]]))

      if p == "/api/lock/cell/add":
        c = STATE.require_client()
        c.set_celllock_switch(True)
        c.add_manual_cell(str(body["type"]), int(body["band"]), int(body["pci"]), int(body["tac"]), int(body["cid"]))
        if body.get("activate", True):
          c.activate_celllock()
        return self._send_json({"ok": True})

      if p == "/api/lock/cell/remove":
        c = STATE.require_client()
        c.remove_trust_cells([str(x) for x in body.get("cids", [])])
        return self._send_json({"ok": True})

      if p == "/api/lock/cell/unlock":
        c = STATE.require_client()
        c.unlock_all_cells()
        return self._send_json({"ok": True})

      if p == "/api/lab/apn/add":
        c = STATE.require_client()
        return self._send_json(c.create_and_set_apn(body["name"], body["apn"], body.get("iptype", "2")))

      if p == "/api/lab/apn/set":
        c = STATE.require_client()
        c.set_default_profile(str(body["index"]))
        return self._send_json({"ok": True})

      if p == "/api/lab/wifi":
        c = STATE.require_client()
        c.set_wifi_channels(str(body["ch2"]), str(body["bw2"]), str(body["ch5"]), str(body["bw5"]))
        return self._send_json({"ok": True})

      if p == "/api/lab/cwmp":
        c = STATE.require_client()
        c.set_cwmp_enabled(bool(body["enabled"]))
        return self._send_json({"ok": True})

      return self._send_json({"error": "Not found"}, 404)
    except Exception as e:
      return self._send_json({"error": str(e)}, 400)


def pick_port(preferred: int = 8765) -> int:
  for port in range(preferred, preferred + 25):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
      try:
        s.bind(("127.0.0.1", port))
        return port
      except OSError:
        continue
  return 0


def run_cli(host: Optional[str]) -> None:
  print("=== H158-381 Optimizer (CLI Mode) ===")
  url = host or probe_modem_ip() or "https://192.168.70.1"
  print(f"Modem URL: {url}")
  user = input("Username [Admin]: ").strip() or "Admin"
  pwd = getpass.getpass("Password: ")

  client = H158Client(url)
  info = client.login(user, pwd)
  print(f"Connected: {info['device_name']} ({info['info'].get('SoftwareVersion', '')}) — {info['info'].get('operator_name', '')}")

  runner = OptimizerRunner(client)
  mode = input("Scan mode [1=5G anti-flap, 2=quick, 3=full] (default 1): ").strip() or "1"
  stype = {"1": "5g_stability", "2": "quick", "3": "full"}.get(mode, "5g_stability")
  samples = int(input("Samples per combo [4]: ").strip() or "4")
  runner.start(scan_type=stype, samples_per_combo=samples, auto_apply=True)

  seen = 0
  while runner.state()["running"]:
    st = runner.state()
    for line in st["logs"][seen:]:
      print(line)
    seen = len(st["logs"])
    time.sleep(1.5)
  st = runner.state()
  for line in st["logs"][seen:]:
    print(line)

  results = st["results"]
  active = st["active_rank"] or 1

  def print_table() -> None:
    print("\n--- RANKED RESULTS ---")
    for r in results:
      mark = " <-- ACTIVE" if r["rank"] == active else ""
      print(f"#{r['rank']} [{r['score']:5.1f}] {r['label']} | 5G={r['fiveg_ratio']} | BW={r['avg_bw_mhz']}MHz | NR={r['avg_nr_rsrp']}/{r['avg_nr_sinr']} | Ping={r['ping_avg_ms']}ms | {r['stability_note']}{mark}")

  print_table()
  while True:
    cmd = input("\n[n] next | [p] prev | [1-N] jump | [s] table | [c] live | [r] revert | [q] quit: ").strip().lower()
    if cmd == "q":
      break
    if cmd == "s":
      print_table()
    elif cmd == "c":
      sn = client.get_live_snapshot()
      sc = compute_position_score(sn)
      print(f"Score={sc['score']} ({sc['grade']}) | 5G={sn['is_5g_active']} | {sn['band_str']} | PCI={sn['pci']} eNB={sn['enb_id']} | LTE={sn['lte']['rsrp']}/{sn['lte']['sinr']} | NR={sn['nr']['rsrp']}/{sn['nr']['sinr']}")
    elif cmd == "r":
      restore_baseline(client)
      print("Reverted to backup_baseline.json!")
    elif cmd in ("n", "p") and results:
      active = max(1, min(len(results), active + (1 if cmd == "n" else -1)))
      m = results[active - 1]
      client.set_net_mode(m["mode_key"], m["bands"])
      print(f"Applied #{active}: {m['label']}")
    elif cmd.isdigit() and results:
      idx = int(cmd)
      if 1 <= idx <= len(results):
        active = idx
        m = results[active - 1]
        client.set_net_mode(m["mode_key"], m["bands"])
        print(f"Applied #{active}: {m['label']}")

  client.logout()
  print("Logged out cleanly.")


def main() -> None:
  ap = argparse.ArgumentParser(description="H158-381 5G CPE Pro 5 Optimizer")
  ap.add_argument("--cli", action="store_true", help="Run interactive terminal mode")
  ap.add_argument("--host", default=None, help="Modem URL, e.g. https://192.168.70.1")
  ap.add_argument("--port", type=int, default=8765, help="Local web UI port")
  ap.add_argument("--no-browser", action="store_true", help="Do not auto-open browser")
  args = ap.parse_args()

  if args.cli:
    run_cli(args.host)
    return

  port = pick_port(args.port)
  server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
  url = f"http://127.0.0.1:{port}/"
  print("==============================================")
  print("  H158-381 Optimizer (5G CPE Pro 5) Started!  ")
  print(f"  Open in browser: {url}")
  print("  Press Ctrl+C to stop and logout cleanly.    ")
  print("==============================================")
  if not args.no_browser:
    threading.Timer(0.6, lambda: webbrowser.open(url)).start()
  try:
    server.serve_forever()
  except KeyboardInterrupt:
    print("\nShutting down...")
  finally:
    if STATE.runner and STATE.runner.running:
      STATE.runner.stop()
    if STATE.client and STATE.client.logged_in:
      STATE.client.logout()
    server.server_close()


if __name__ == "__main__":
  main()

#!/usr/bin/env python
"""
Windows-friendly data refresh loop for Edict dashboard.

Usage:
  python scripts/run_loop_windows.py
  python scripts/run_loop_windows.py --interval 15 --scan-interval 120
  python scripts/run_loop_windows.py --once
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request


SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent
RUNTIME_DIR = ROOT_DIR / "data" / ".runtime"
LOG_PATH = RUNTIME_DIR / "sansheng_liubu_refresh.log"
PID_PATH = RUNTIME_DIR / "sansheng_liubu_refresh.pid"


SCRIPTS = [
    "sync_from_openclaw_runtime.py",
    "sync_agent_config.py",
    "apply_model_changes.py",
    "sync_officials_stats.py",
    "refresh_live_data.py",
]


def log_line(message: str) -> None:
    ts = time.strftime("%H:%M:%S")
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(f"{ts} [loop] {message}\n")


def process_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def ensure_single_instance() -> None:
    PID_PATH.parent.mkdir(parents=True, exist_ok=True)
    if PID_PATH.exists():
        try:
            old_pid = int(PID_PATH.read_text(encoding="utf-8").strip())
        except Exception:
            old_pid = -1
        if old_pid > 0 and process_alive(old_pid):
            raise SystemExit(
                f"Another loop instance is already running (PID={old_pid})"
            )
        PID_PATH.unlink(missing_ok=True)
    PID_PATH.write_text(str(os.getpid()), encoding="utf-8")


def cleanup(*_: object) -> None:
    PID_PATH.unlink(missing_ok=True)


def run_script(script_name: str, timeout_sec: int) -> None:
    script_path = SCRIPT_DIR / script_name
    if not script_path.exists():
        log_line(f"skip missing script: {script_name}")
        return

    try:
        completed = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=str(ROOT_DIR),
            capture_output=True,
            text=True,
            timeout=timeout_sec,
            encoding="utf-8",
            errors="replace",
        )
    except subprocess.TimeoutExpired:
        log_line(f"timeout ({timeout_sec}s): {script_name}")
        return
    except Exception as exc:
        log_line(f"error running {script_name}: {exc}")
        return

    if completed.returncode != 0:
        log_line(f"failed ({completed.returncode}): {script_name}")
        if completed.stderr:
            log_line(completed.stderr.strip())
        return

    if completed.stdout.strip():
        log_line(f"ok: {script_name} | {completed.stdout.strip()}")
    else:
        log_line(f"ok: {script_name}")


def scheduler_scan(api_base: str, threshold_sec: int) -> None:
    url = f"{api_base.rstrip('/')}/api/scheduler-scan"
    payload = json.dumps({"thresholdSec": threshold_sec}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            _ = resp.read()
        log_line("scheduler scan: ok")
    except urllib.error.URLError as exc:
        log_line(f"scheduler scan skipped: {exc}")
    except Exception as exc:
        log_line(f"scheduler scan error: {exc}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Edict data refresh loop (Windows)")
    parser.add_argument(
        "--interval", type=int, default=15, help="Loop interval in seconds"
    )
    parser.add_argument(
        "--scan-interval",
        type=int,
        default=120,
        help="Scheduler scan interval in seconds",
    )
    parser.add_argument(
        "--script-timeout", type=int, default=30, help="Per-script timeout in seconds"
    )
    parser.add_argument(
        "--scan-threshold", type=int, default=180, help="Scheduler scan thresholdSec"
    )
    parser.add_argument(
        "--api-base", default="http://127.0.0.1:7891", help="Dashboard API base URL"
    )
    parser.add_argument("--once", action="store_true", help="Run one cycle and exit")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    ensure_single_instance()

    signal.signal(signal.SIGINT, cleanup)
    signal.signal(signal.SIGTERM, cleanup)

    log_line(
        f"started pid={os.getpid()} interval={args.interval}s scan={args.scan_interval}s timeout={args.script_timeout}s"
    )

    elapsed = 0
    try:
        while True:
            for script_name in SCRIPTS:
                run_script(script_name, args.script_timeout)

            elapsed += args.interval
            if elapsed >= args.scan_interval:
                elapsed = 0
                scheduler_scan(args.api_base, args.scan_threshold)

            if args.once:
                break

            time.sleep(max(args.interval, 1))
    finally:
        cleanup()
        log_line("stopped")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

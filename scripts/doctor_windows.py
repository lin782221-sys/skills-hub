#!/usr/bin/env python
"""One-command diagnostics for Edict on Windows."""

from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import socket
import subprocess
import sys
import urllib.error
import urllib.request


ROOT = pathlib.Path(__file__).resolve().parent.parent
START_CMD = ROOT / "scripts" / "start_all_windows.cmd"
STOP_CMD = ROOT / "scripts" / "stop_all_windows.cmd"
OPENCLAW_BIN = (
    shutil.which("openclaw.cmd") or shutil.which("openclaw") or "openclaw.cmd"
)


def run_cmd(cmd: list[str], timeout: int = 30) -> tuple[int, str]:
    try:
        res = subprocess.run(
            cmd,
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding="utf-8",
            errors="replace",
        )
        out = (res.stdout or "") + ("\n" + res.stderr if res.stderr else "")
        return res.returncode, out.strip()
    except Exception as e:
        return 1, str(e)


def fetch_json(path: str, timeout: int = 12) -> tuple[bool, dict | str]:
    url = f"http://127.0.0.1:7891{path}"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            if resp.status != 200:
                return False, f"HTTP {resp.status}"
            return True, json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.URLError as e:
        return False, str(e)
    except Exception as e:
        return False, str(e)


def print_check(name: str, ok: bool, detail: str = "") -> None:
    mark = "OK" if ok else "FAIL"
    if detail:
        print(f"[{mark}] {name}: {detail}")
    else:
        print(f"[{mark}] {name}")


def socket_ok(host: str, port: int, timeout: float = 1.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--fix", action="store_true", help="Restart stack before checks"
    )
    args = parser.parse_args()

    if args.fix:
        print("[INFO] restarting stack...")
        run_cmd(["cmd", "/c", str(STOP_CMD)], timeout=60)
        run_cmd(["cmd", "/c", str(START_CMD), "--no-browser"], timeout=180)

    failures = 0

    rc, out = run_cmd([OPENCLAW_BIN, "gateway", "probe"], timeout=12)
    probe_ok = (rc == 0) and ("RPC: ok" in out)
    port_ok = socket_ok("127.0.0.1", 18789, timeout=1.0)
    gateway_ok = probe_ok or port_ok
    detail = "RPC ok" if probe_ok else ("port 18789 open" if port_ok else out[:160])
    print_check("gateway availability", gateway_ok, detail)
    failures += 0 if gateway_ok else 1

    ok, payload = fetch_json("/api/system-check")
    if ok and isinstance(payload, dict):
        ready = bool(payload.get("ready"))
        print_check("dashboard system-check", ready, payload.get("status", "unknown"))
        if not ready:
            failures += 1
    else:
        print_check("dashboard system-check", False, str(payload)[:160])
        failures += 1

    for ep in [
        "/api/live-status",
        "/api/agent-config",
        "/api/agents-status",
        "/api/remote-skills-list",
    ]:
        ok, data = fetch_json(ep)
        print_check(ep, ok, "200" if ok else str(data)[:120])
        failures += 0 if ok else 1

    rc, out = run_cmd([sys.executable, "-m", "pytest", "-q"], timeout=180)
    tests_ok = rc == 0 and "passed" in out
    print_check("pytest", tests_ok, out.splitlines()[-1] if out else "")
    failures += 0 if tests_ok else 1

    if failures:
        print(f"\n[RESULT] degraded ({failures} issue(s))")
        return 1
    print("\n[RESULT] ready")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

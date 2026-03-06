#!/usr/bin/env python
"""Attach local skills_hub skills to target agents via dashboard API."""

from __future__ import annotations

import json
import pathlib
import urllib.error
import urllib.request


BASE = "http://127.0.0.1:7891"
ROOT = pathlib.Path(__file__).resolve().parent.parent
HUB = ROOT / "skills_hub"


MAPPING = [
    ("zhongshu", "api_design", "API design skill"),
    ("bingbu", "api_design", "API design skill"),
    ("xingbu", "security_audit", "Security audit skill"),
    ("hubu", "data_analysis", "Data analysis skill"),
    ("libu", "doc_generation", "Documentation generation skill"),
    ("gongbu", "test_framework", "Test framework skill"),
    ("xingbu", "test_framework", "Test framework skill"),
    ("zhongshu", "code_review", "Code review skill"),
    ("bingbu", "code_review", "Code review skill"),
]


def post(path: str, payload: dict) -> tuple[int, dict]:
    req = urllib.request.Request(
        BASE + path,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.loads(resp.read().decode("utf-8", "replace"))
        return resp.status, body


def file_url(skill_name: str) -> str:
    p = (HUB / skill_name / "SKILL.md").as_posix()
    return f"file:///{p}"


def main() -> int:
    failures = 0
    for agent, skill, desc in MAPPING:
        src = file_url(skill)
        try:
            status, body = post(
                "/api/add-remote-skill",
                {
                    "agentId": agent,
                    "skillName": skill,
                    "sourceUrl": src,
                    "description": desc,
                },
            )
            ok = body.get("ok") is True
            mark = "OK" if ok else "FAIL"
            print(
                f"[{mark}] {agent}:{skill} -> {status} {body.get('message') or body.get('error')}"
            )
            if not ok:
                failures += 1
        except urllib.error.URLError as e:
            failures += 1
            print(f"[FAIL] {agent}:{skill} -> {e}")

    if failures:
        print(f"done with {failures} failures")
        return 1
    print("done with 0 failures")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

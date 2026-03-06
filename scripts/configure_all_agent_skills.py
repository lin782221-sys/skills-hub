#!/usr/bin/env python
"""Configure skill mappings for all project agents via dashboard API."""

from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import urllib.error
import urllib.request


DEFAULT_BASE = "http://127.0.0.1:7891"
DEFAULT_OWNER = "lin782221-sys"
DEFAULT_REPO = "skills-hub"
DEFAULT_BRANCH = "master"


MAPPING = {
    "dajin": ["data_analysis", "security_audit"],
    "main": ["api_design", "doc_generation"],
    "taizi": ["api_design", "doc_generation"],
    "zhongshu": ["api_design", "code_review"],
    "menxia": ["security_audit", "doc_generation"],
    "shangshu": ["api_design", "test_framework"],
    "hubu": ["data_analysis"],
    "libu": ["doc_generation"],
    "bingbu": ["code_review", "api_design"],
    "xingbu": ["security_audit", "test_framework"],
    "gongbu": ["test_framework", "code_review"],
    "libu_hr": ["doc_generation", "data_analysis"],
    "zaochao": ["data_analysis", "doc_generation"],
}


def build_source(owner: str, repo: str, branch: str, skill_name: str) -> str:
    return f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/{skill_name}/SKILL.md"


def post(base: str, path: str, payload: dict) -> tuple[int, dict]:
    req = urllib.request.Request(
        base.rstrip("/") + path,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        body = json.loads(resp.read().decode("utf-8", "replace"))
        return resp.status, body


def get(base: str, path: str) -> tuple[int, dict]:
    req = urllib.request.Request(base.rstrip("/") + path, method="GET")
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.loads(resp.read().decode("utf-8", "replace"))
        return resp.status, body


def sync_dajin_local_skills(skills: list[str]) -> None:
    root = pathlib.Path(__file__).resolve().parent.parent
    hub = root / "skills_hub"
    dajin_skills = (
        pathlib.Path.home() / ".openclaw" / "agents" / "dajin" / "workspace" / "skills"
    )
    dajin_skills.mkdir(parents=True, exist_ok=True)

    for skill_name in skills:
        src = hub / skill_name / "SKILL.md"
        if not src.exists():
            print(f"[WARN] dajin:{skill_name} source missing: {src}")
            continue
        dst_dir = dajin_skills / skill_name
        dst_dir.mkdir(parents=True, exist_ok=True)
        dst = dst_dir / "SKILL.md"
        shutil.copyfile(src, dst)
        print(f"[OK] dajin:{skill_name} -> local {dst}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default=DEFAULT_BASE)
    parser.add_argument("--owner", default=DEFAULT_OWNER)
    parser.add_argument("--repo", default=DEFAULT_REPO)
    parser.add_argument("--branch", default=DEFAULT_BRANCH)
    args = parser.parse_args()

    known_agents = set()
    try:
        _, cfg = get(args.base, "/api/agent-config")
        known_agents = {a.get("id") for a in cfg.get("agents", []) if a.get("id")}
    except Exception:
        pass

    failures = 0
    for agent_id, skills in MAPPING.items():
        if known_agents and agent_id not in known_agents:
            if agent_id == "dajin":
                sync_dajin_local_skills(skills)
                continue
            print(f"[SKIP] {agent_id}: not in dashboard agent-config")
            continue
        for skill_name in skills:
            source_url = build_source(args.owner, args.repo, args.branch, skill_name)
            payload = {
                "agentId": agent_id,
                "skillName": skill_name,
                "sourceUrl": source_url,
                "description": f"{skill_name} for {agent_id}",
            }
            try:
                status, body = post(args.base, "/api/add-remote-skill", payload)
                ok = body.get("ok") is True
                mark = "OK" if ok else "FAIL"
                print(
                    f"[{mark}] {agent_id}:{skill_name} -> {status} "
                    f"{body.get('message') or body.get('error') or ''}"
                )
                if not ok:
                    failures += 1
            except urllib.error.URLError as exc:
                failures += 1
                print(f"[FAIL] {agent_id}:{skill_name} -> {exc}")
            except Exception as exc:
                failures += 1
                print(f"[FAIL] {agent_id}:{skill_name} -> {exc}")

    if failures:
        print(f"done with {failures} failures")
        return 1
    print("done with 0 failures")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

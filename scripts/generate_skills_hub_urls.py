#!/usr/bin/env python
"""Generate raw GitHub URLs for skills_hub SKILL.md files."""

from __future__ import annotations

import argparse
import pathlib


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--owner", required=True)
    parser.add_argument("--repo", default="skills-hub")
    parser.add_argument("--branch", default="main")
    args = parser.parse_args()

    hub = pathlib.Path(__file__).resolve().parent.parent / "skills_hub"
    skills = sorted(
        p.name for p in hub.iterdir() if p.is_dir() and (p / "SKILL.md").exists()
    )

    for skill in skills:
        url = f"https://raw.githubusercontent.com/{args.owner}/{args.repo}/{args.branch}/{skill}/SKILL.md"
        print(f"{skill}: {url}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

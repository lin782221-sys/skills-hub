# Remote Skills URL List

This file provides ready-to-use skill source URLs for your current local setup.

## Local stable sources (work now)

- `file:///C:/Users/Administrator/edict/skills_hub/code_review/SKILL.md`
- `file:///C:/Users/Administrator/edict/skills_hub/api_design/SKILL.md`
- `file:///C:/Users/Administrator/edict/skills_hub/security_audit/SKILL.md`
- `file:///C:/Users/Administrator/edict/skills_hub/data_analysis/SKILL.md`
- `file:///C:/Users/Administrator/edict/skills_hub/doc_generation/SKILL.md`
- `file:///C:/Users/Administrator/edict/skills_hub/test_framework/SKILL.md`

Example (dashboard API):

```bash
curl -X POST http://127.0.0.1:7891/api/add-remote-skill \
  -H "Content-Type: application/json" \
  -d '{
    "agentId": "zhongshu",
    "skillName": "code_review_local",
    "sourceUrl": "file:///C:/Users/Administrator/edict/skills_hub/code_review/SKILL.md",
    "description": "Local code review skill"
  }'
```

## GitHub raw URL format (replace with your repo)

- `https://raw.githubusercontent.com/<owner>/<repo>/<branch>/<skill_name>/SKILL.md`

Example:

- `https://raw.githubusercontent.com/yourname/skills-hub/main/code_review/SKILL.md`

Generate all raw URLs for your account:

```bash
python scripts/generate_skills_hub_urls.py --owner yourname --repo skills-hub --branch main
```

## Required format

`SKILL.md` must include YAML frontmatter at the top:

```markdown
---
name: your_skill_name
version: 1.0.0
description: What this skill does
author: your_name
---
```

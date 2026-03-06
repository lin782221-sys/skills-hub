# skills-hub (GitHub-ready)

This folder is prepared as a standalone Skills Hub repository.

## Included skills

- `code_review`
- `api_design`
- `security_audit`
- `data_analysis`
- `doc_generation`
- `test_framework`

Each skill contains `SKILL.md` with required YAML frontmatter.

## Publish to GitHub

1. Create a new repo, e.g. `yourname/skills-hub`.
2. Upload this folder contents to repo root.
3. Confirm file URL works, e.g.:

`https://raw.githubusercontent.com/yourname/skills-hub/main/code_review/SKILL.md`

## Use with Edict dashboard API

```bash
curl -X POST http://127.0.0.1:7891/api/add-remote-skill \
  -H "Content-Type: application/json" \
  -d '{
    "agentId": "zhongshu",
    "skillName": "code_review",
    "sourceUrl": "https://raw.githubusercontent.com/yourname/skills-hub/main/code_review/SKILL.md",
    "description": "Code review skill"
  }'
```

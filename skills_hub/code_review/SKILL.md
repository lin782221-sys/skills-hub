---
name: code_review
version: 1.0.0
description: Review code changes for correctness, safety, and maintainability.
author: edict-local
---

# Code Review

## Input

- Change summary or diff
- Target language and runtime
- Risk focus (optional)

## Workflow

1. Understand intent and scope.
2. Check correctness and edge cases.
3. Check security and data safety.
4. Check readability and maintainability.
5. Provide prioritized findings and fixes.

## Output

- Verdict: pass / needs-changes
- Findings grouped by severity
- Suggested patch examples when possible
- Verification checklist

## Constraints

- Do not invent files, logs, or test results.
- Mark uncertain points as "needs verification".

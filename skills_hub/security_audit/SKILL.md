---
name: security_audit
version: 1.0.0
description: Identify security risks and provide actionable mitigations.
author: edict-local
---

# Security Audit

## Input

- Code/config snippets
- Architecture or data flow notes
- Runtime and deployment context

## Workflow

1. Enumerate trust boundaries and attack surface.
2. Check authn/authz, secrets handling, and data exposure.
3. Check input validation, injection, SSRF, path traversal.
4. Check dependency and supply-chain risks.
5. Prioritize findings by impact and likelihood.

## Output

- Findings by severity (critical/high/medium/low)
- Evidence and exploit path summary
- Mitigation checklist
- Retest recommendations

## Constraints

- Do not fabricate CVEs or proof-of-exploit.
- If evidence is incomplete, mark as "needs verification".

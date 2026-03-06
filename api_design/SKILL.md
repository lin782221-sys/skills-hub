---
name: api_design
version: 1.0.0
description: Design and review APIs for consistency, clarity, and evolvability.
author: edict-local
---

# API Design

## Input

- Product/business requirements
- Existing API contracts (if any)
- Non-functional constraints (latency, auth, rate limit)

## Workflow

1. Define resource boundaries and naming.
2. Choose methods/status codes and error model.
3. Define request/response schemas.
4. Define pagination, filtering, sorting, idempotency.
5. Define auth, quotas, and versioning strategy.

## Output

- Endpoint table
- Example payloads
- Error codes and semantics
- Backward compatibility notes

## Constraints

- Avoid breaking changes without migration guidance.
- Mark uncertain assumptions as "needs verification".

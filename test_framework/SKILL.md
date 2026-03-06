---
name: test_framework
version: 1.0.0
description: Design practical testing strategies across unit, integration, and e2e layers.
author: edict-local
---

# Test Framework Design

## Input

- System/module scope
- Tech stack and test tooling
- Quality gates and release criteria

## Workflow

1. Define test pyramid scope and ownership.
2. Design fixtures, mocks, and test data strategy.
3. Define CI gates and flake controls.
4. Map critical user journeys to e2e checks.
5. Define reporting and triage loop.

## Output

- Layered test plan
- Priority test matrix
- CI policy suggestions
- Rollout plan for existing codebase

## Constraints

- No fake coverage metrics.
- Distinguish implemented tests from proposed tests.

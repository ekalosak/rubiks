---
status: planned
created: 2026-03-10
priority: medium
tags:
- ci
- quality
- testing
depends_on:
- 009-end-to-end-experiment-runner-and-sample-configs
- 008-evaluation-harness-and-cpu-benchmarks
parent: 001-rubiks-2x2-agent-platform
created_at: 2026-03-10T21:38:11.483241Z
updated_at: 2026-03-10T21:38:33.624936Z
---

# Set Up CPU Smoke CI and Quality Gates

## Goal
Add fast guardrails ensuring the baseline remains functional and reproducible.

## Deliverables
- CPU smoke test job for tiny training + eval path
- Reproducibility check with fixed seed tolerance
- Basic lint/type/test gates for changed modules

## Acceptance Criteria
- CI catches breakages in training loop and component wiring
- Smoke run completes within agreed budget
- Failure messages point to actionable root causes
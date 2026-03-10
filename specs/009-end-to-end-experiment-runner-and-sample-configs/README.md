---
status: planned
created: 2026-03-10
priority: high
tags:
- experiments
- runner
- config
depends_on:
- 003-component-registry-and-config-schema
- 006-supervised-trainer-and-checkpointing
- 007-inference-strategies-greedy-temperature-beam
parent: 001-rubiks-2x2-agent-platform
created_at: 2026-03-10T21:38:11.481220Z
updated_at: 2026-03-10T21:38:33.623282Z
---

# Build End-to-End Experiment Runner and Sample Configs

## Goal
Provide one command path for reproducible train/eval experiments.

## Deliverables
- Experiment runner orchestration for train and eval
- Artifact output layout for checkpoints and metrics
- At least two sample experiment configs
- Seed handling and run metadata capture

## Acceptance Criteria
- Baseline can be reproduced from sample config
- Runner supports train-only, eval-only, and train-then-eval modes
- Artifacts include config snapshot and seed
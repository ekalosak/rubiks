---
status: planned
created: 2026-03-10
priority: high
tags:
- model
- baseline
- ml
depends_on:
- 002-cube-domain-and-env-core
- 003-component-registry-and-config-schema
parent: 001-rubiks-2x2-agent-platform
created_at: 2026-03-10T21:38:00.738530Z
updated_at: 2026-03-10T21:38:33.618669Z
---

# Add State Encoder Interface and Small MLP Policy Baseline

## Goal
Ship a CPU-friendly baseline model path for early experiments.

## Deliverables
- Encoder interface and default 2x2 encoding
- Policy model interface and small MLP implementation
- Model output aligned to action space
- Configurable hidden size/layers/activation

## Acceptance Criteria
- Forward pass shape and action mapping covered by tests
- Baseline model trains without GPU
- Encoder and model are swappable via registry
---
status: planned
created: 2026-03-10
priority: high
tags:
- ml
- rl
- rubiks
- architecture
created_at: 2026-03-10T21:37:47.992606Z
updated_at: 2026-03-10T21:37:47.992606Z
---

# Rubiks 2x2 Agent Platform for Architecture, Training, and Inference Experiments

## Objective
Build a CPU-trainable 2x2x2 Rubik's Cube learning platform that is intentionally structured to compare and extend:
- neural network architectures
- training methods
- inference and rollout strategies

## Scope
- 2x2 domain only for initial release
- end-to-end baseline training on CPU
- plugin-friendly registries and stable interfaces for future additions

## Success Criteria
- Baseline agent trains and evaluates end-to-end on CPU
- At least 2 inference strategies selectable by config
- New architecture and training method can be added without editing core runner orchestration
- Reproducible experiment runs from config + seed

## Constraints
- Keep first implementation simple and small
- Favor maintainability and extension over peak performance

## Initial Workstreams
- Cube domain and environment foundations
- Model and encoder baseline
- Supervised training pipeline from solver trajectories
- Evaluation and benchmarking
- Extensibility hardening and docs
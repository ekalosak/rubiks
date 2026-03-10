---
status: planned
created: 2026-03-10
priority: medium
tags:
- inference
- rollout
- baseline
depends_on:
- 004-state-encoder-and-mlp-policy-baseline
parent: 001-rubiks-2x2-agent-platform
created_at: 2026-03-10T21:38:11.477020Z
updated_at: 2026-03-10T21:38:33.621363Z
---

# Add Inference Strategies: Greedy, Temperature, and Beam

## Goal
Provide interchangeable action-selection and rollout options for evaluation and deployment.

## Deliverables
- InferenceStrategy interface
- Greedy argmax strategy
- Temperature sampling strategy
- Small-width beam rollout strategy with bounded horizon

## Acceptance Criteria
- Strategy selectable entirely via config
- Shared policy outputs consumed consistently across strategies
- Deterministic mode available for benchmark reproducibility
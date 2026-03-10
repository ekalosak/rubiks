---
status: planned
created: 2026-03-10
priority: high
tags:
- ml
- rubiks
- env
parent: 001-rubiks-2x2-agent-platform
created_at: 2026-03-10T21:38:00.730979Z
updated_at: 2026-03-10T21:38:33.610472Z
---

# Implement 2x2 Cube Domain and Environment Core

## Goal
Provide a correct, testable 2x2 cube representation and environment API as the foundation for all training and inference.

## Deliverables
- Immutable cube state representation
- Move set implementation for 2x2 quarter turns
- Transition function with solved-state check
- Environment API: reset, step, legal_actions, is_solved
- Scramble generator with depth control

## Acceptance Criteria
- Move inverse and composition properties verified by tests
- Deterministic behavior under fixed seed
- Environment API stable and documented

## Notes
Keep implementation independent from model and trainer concerns.
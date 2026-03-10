---
status: planned
created: 2026-03-10
priority: high
tags:
- architecture
- config
- platform
parent: 001-rubiks-2x2-agent-platform
created_at: 2026-03-10T21:38:00.734986Z
updated_at: 2026-03-10T21:38:33.615047Z
---

# Build Component Registry and Experiment Config Schema

## Goal
Enable pluggable architectures, training methods, and inference strategies via config-driven instantiation.

## Deliverables
- Registries for model architectures, trainers, and inference strategies
- Experiment config schema with validation
- Factory layer that resolves config to concrete components
- Seed and reproducibility settings in config

## Acceptance Criteria
- Runner orchestrates components without importing concrete implementations directly
- Misconfigured components fail with actionable validation errors
- Minimal sample configs included
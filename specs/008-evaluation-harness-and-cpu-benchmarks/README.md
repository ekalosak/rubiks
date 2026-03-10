---
status: planned
created: 2026-03-10
priority: high
tags:
- evaluation
- benchmark
- cpu
depends_on:
- 006-supervised-trainer-and-checkpointing
- 007-inference-strategies-greedy-temperature-beam
- 002-cube-domain-and-env-core
parent: 001-rubiks-2x2-agent-platform
created_at: 2026-03-10T21:38:11.480059Z
updated_at: 2026-03-10T21:38:33.622359Z
---

# Create Evaluation Harness and CPU Benchmarks

## Goal
Measure quality and performance across scramble depths and inference methods.

## Deliverables
- Evaluation runner over depth buckets
- Metrics: solve rate, average moves, latency
- Comparative report across inference strategies
- Baseline benchmark script for CPU

## Acceptance Criteria
- Evaluation can run from config + checkpoint
- Reports are machine-readable and human-readable
- Baseline performance snapshot recorded
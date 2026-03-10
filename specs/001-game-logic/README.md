---
status: complete
created: 2026-03-10
priority: high
tags:
- game-logic
- rubiks
- repl
- ascii
created_at: 2026-03-10T20:56:25.573590Z
updated_at: 2026-03-10T21:13:05.589930Z
completed_at: 2026-03-10T21:13:05.589930Z
transitions:
- status: complete
  at: 2026-03-10T21:13:05.589930Z
---

# Game Logic: Playable Rubik's Cube (2x2x2)

## Overview

Build a playable Rubik's Cube core for this repository, starting with a correct 2x2x2 implementation and a text-based gameplay loop. The initial milestone focuses on reliable move logic, simple visualization, and interaction ergonomics so future work (3D rendering, RL bindings, training pipelines) can build on a stable engine.

## Requirements

- [x] Implement a Rubik's cube domain object that models cube state and supports every legal move for the 2x2x2 topology.
- [x] Define and document move notation supported by the engine (including inverse and double turns where applicable).
- [x] Ensure move application is deterministic and composable (sequences produce predictable state transitions).
- [x] Provide a simple ASCII renderer that prints an unfolded cube net for the current state.
- [x] Add `scramble(n_moves=4)` that applies random valid moves and mutates/returns cube state in a documented way.
- [x] Add `is_solved()` that returns true only when all faces are solved.
- [x] Implement a REPL for playing the game from the terminal (view state, enter moves, scramble, check solved status, quit/help).
- [x] Include input validation and friendly error messages for invalid REPL commands or invalid moves.
- [x] Add tests for move correctness, scramble behavior, solved detection, and renderer/repl-critical behavior.
- [x] Design public APIs so they are topology-extensible (e.g., 2x2x2 now, 3x3x3 and 4D hypercube variants later) without locking into 2x2x2-only assumptions.

## Non-Goals

- [x] 3D rendering or graphical UI.
- [x] RL gym bindings or training pipelines.
- [x] Non-cube topologies (pyraminx, megaminx, etc.).
- [x] Full support for higher dimensions in this implementation phase (only API readiness is required).

## Technical Notes

- Use a representation that can generalize by dimension and size parameters, even if only size=2, dimension=3 is enabled initially.
- Keep move logic and rendering decoupled so alternative UIs/renderers can consume the same engine.
- Keep randomness injectable/seedable for deterministic tests.
- Prefer explicit, tested move permutation tables (or equivalent deterministic transformation logic) over implicit ad-hoc transformations.

## Acceptance Criteria

- [x] Fresh cube initializes in solved state and `is_solved()` returns true.
- [x] Any legal move changes state appropriately; applying move then inverse restores prior state.
- [x] Applying standard identity-equivalent sequences preserves or restores expected state (sanity checks).
- [x] `scramble()` with default argument performs exactly 4 random legal moves.
- [x] `scramble(n_moves=k)` performs exactly k moves for valid integer k >= 0.
- [x] ASCII output is human-readable and consistently reflects internal cube state.
- [x] REPL supports at least: `show`, move input, `scramble [n]`, `is_solved`, `help`, `quit`.
- [x] Test suite covers core move/inverse properties and edge cases for invalid input.
- [x] Architecture and module boundaries permit adding other cube sizes/dimensions without rewriting core abstractions.

## Plan

- [x] Define cube state model, face indexing, and move notation for 2x2x2.
- [x] Implement move engine and inverse/double-turn support.
- [x] Implement solved-state predicate and scramble utility.
- [x] Implement ASCII unfolded-net renderer.
- [x] Build terminal REPL command loop and validation.
- [x] Add unit/property tests and integration-style REPL tests.
- [x] Document usage and extension points in project README or module docs.

## Test

- [x] Unit tests for each supported move and inverse pairing.
- [x] Sequence tests for composability and deterministic behavior.
- [x] Scramble tests (move count, legal moves only, deterministic with seed).
- [x] Solved-state tests (initial solved, solved after inverse sequences, unsolved after non-identity sequences).
- [x] Renderer snapshot/string-shape tests for solved and scrambled states.
- [x] REPL tests for command parsing, invalid input handling, and basic play flow.

## Notes

Future phases can layer rendering and RL interfaces on top of this engine by treating the cube object as the source of truth for state transitions and legal action space.
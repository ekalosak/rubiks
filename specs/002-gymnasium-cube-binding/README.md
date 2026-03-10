---
status: planned
created: 2026-03-10
priority: high
tags:
- rl
- gymnasium
- rubiks
- environment
created_at: 2026-03-10T21:18:40.127517Z
updated_at: 2026-03-10T21:18:40.127517Z
---

# Gymnasium Binding for Cube Environment

## Overview

Add a Gymnasium-compatible environment wrapper around the existing `Cube` engine so RL agents can train against a stable API (`reset`, `step`, `render`, `action_space`, `observation_space`). This should preserve current cube logic while exposing deterministic seeding and a clear reward/termination contract.

## Requirements

- [ ] Implement a `gymnasium.Env` subclass for the 2x2x2 cube in a new module under `src/rubiks/`.
- [ ] Define a fixed discrete action mapping that covers all legal moves from `Cube.legal_moves()` and is stable across runs.
- [ ] Define an observation representation that is valid Gymnasium space data and derivable from cube state without ambiguity.
- [ ] Implement `reset(seed=None, options=None)` using Gymnasium seeding conventions and return `(observation, info)`.
- [ ] Implement `step(action)` returning `(observation, reward, terminated, truncated, info)`.
- [ ] Include a default reward function suitable for basic goal-reaching training (solved vs unsolved) and expose optional shaping controls via constructor arguments.
- [ ] Define episode end behavior (`terminated` when solved, optional `truncated` via max-step limit).
- [ ] Add render support compatible with Gymnasium modes (`human`, `ansi` at minimum).
- [ ] Add environment registration and public import surface so users can construct the env ergonomically.
- [ ] Add tests validating API contract, determinism with seed, action mapping correctness, and termination/reward behavior.
- [ ] Add docs in project README with minimal training loop example.

## Non-Goals

- [ ] Implementing learning algorithms or training scripts beyond a minimal usage example.
- [ ] Supporting cube sizes other than 2x2x2 in this phase.
- [ ] Designing optimal reward shaping for advanced curricula.

## Design

- Environment class name: `RubiksCubeEnv`.
- Action space: `spaces.Discrete(len(Cube.legal_moves()))`.
- Action mapping: tuple captured once from `Cube.legal_moves()` and stored as `self._action_to_move`.
- Observation option (default): flattened sticker encoding (integer IDs per sticker) with `spaces.MultiDiscrete` or `spaces.Box(dtype=np.int8)`.
- Internal state: own a `Cube` instance plus per-episode step counter.
- Reset behavior:
  - Seed environment RNG via `super().reset(seed=seed)`.
  - Rebuild solved cube.
  - Optional scramble length from `options` or constructor default.
- Step behavior:
  - Validate action in bounds, map to move, apply move.
  - Compute solved flag.
  - Reward baseline: `+1` when solved else `0` (or `-1` step penalty if configured).
  - `terminated = solved`.
  - `truncated = (max_steps is not None and steps >= max_steps and not solved)`.
  - Include diagnostic metadata (`move`, `is_solved`, `steps`) in `info`.
- Render behavior:
  - Reuse existing renderer output for `ansi`.
  - For `human`, print to provided/output stream.

## Plan

- [ ] Add `gymnasium` (and `numpy` if needed for observation dtype/space) to project dependencies.
- [ ] Add new module `src/rubiks/gym_env.py` implementing `RubiksCubeEnv`.
- [ ] Add conversion helper from `Cube` state to observation tensor/vector.
- [ ] Add registration helper/constants (e.g., `rubiks/RubiksCube-v0`) and expose in package API.
- [ ] Add focused tests in `tests/test_gym_env.py` for reset/step/render/action-space contract.
- [ ] Update README usage docs with `gym.make(...)` and direct class usage examples.
- [ ] Run test suite and refine any API details for Gymnasium compliance.

## Test

- [ ] `reset()` returns observation matching declared observation space and deterministic state with fixed seed/options.
- [ ] `step()` mutates state consistently with action mapping and returns 5-tuple in Gymnasium format.
- [ ] Invalid actions raise clear errors.
- [ ] Solved state sets `terminated=True`; reaching max steps sets `truncated=True`.
- [ ] Reward values match configured reward policy.
- [ ] `render(mode="ansi")` returns non-empty string; `human` mode does not crash.
- [ ] `gymnasium.utils.env_checker.check_env` passes (if enabled in tests).

## Notes

- Keep engine/env boundary strict: `Cube` remains domain logic, environment layer handles RL semantics.
- Choose a simple, well-documented observation encoding first; add alternate encodings only if needed later.
- Avoid introducing nondeterminism from global random state; route randomness through environment seed handling.

from __future__ import annotations

import math
import random
import time
from typing import Any

import numpy as np

from rubiks.cube import Cube
from rubiks.platform.registry import Registry
from rubiks.platform.types import PolicyModel, StateEncoder


class InferenceStrategy:
    def select_action(self, *, cube: Cube, encoder: StateEncoder, model: PolicyModel, rng: random.Random) -> int:
        raise NotImplementedError


class GreedyStrategy(InferenceStrategy):
    def select_action(self, *, cube: Cube, encoder: StateEncoder, model: PolicyModel, rng: random.Random) -> int:
        obs = encoder.encode_cube(cube)
        logits = model.predict_logits(obs)[0]
        return int(np.argmax(logits))


class TemperatureStrategy(InferenceStrategy):
    def __init__(self, *, temperature: float = 1.0) -> None:
        if temperature <= 0:
            raise ValueError("temperature must be > 0")
        self.temperature = temperature

    def select_action(self, *, cube: Cube, encoder: StateEncoder, model: PolicyModel, rng: random.Random) -> int:
        obs = encoder.encode_cube(cube)
        logits = model.predict_logits(obs)[0] / self.temperature
        shifted = logits - np.max(logits)
        probs = np.exp(shifted)
        probs /= np.sum(probs)
        return int(rng.choices(range(probs.shape[0]), weights=probs.tolist(), k=1)[0])


class BeamStrategy(InferenceStrategy):
    def __init__(self, *, width: int = 3, horizon: int = 4) -> None:
        if width <= 0 or horizon <= 0:
            raise ValueError("width and horizon must be > 0")
        self.width = width
        self.horizon = horizon
        self._moves = Cube.legal_moves()

    def _log_probs(self, cube: Cube, encoder: StateEncoder, model: PolicyModel) -> np.ndarray:
        obs = encoder.encode_cube(cube)
        logits = model.predict_logits(obs)[0]
        shifted = logits - np.max(logits)
        probs = np.exp(shifted)
        probs /= np.sum(probs)
        return np.log(np.clip(probs, 1e-8, 1.0))

    def select_action(self, *, cube: Cube, encoder: StateEncoder, model: PolicyModel, rng: random.Random) -> int:
        beam: list[tuple[Cube, float, list[int]]] = [(cube.copy(), 0.0, [])]

        for _ in range(self.horizon):
            candidates: list[tuple[Cube, float, list[int]]] = []
            for state, score, actions in beam:
                log_probs = self._log_probs(state, encoder, model)
                topk = np.argsort(log_probs)[-self.width :]
                for action in topk:
                    next_state = state.copy()
                    next_state.apply_move(self._moves[int(action)])
                    solved_bonus = 10.0 if next_state.is_solved() else 0.0
                    next_score = score + float(log_probs[int(action)]) + solved_bonus
                    candidates.append((next_state, next_score, actions + [int(action)]))
            candidates.sort(key=lambda item: item[1], reverse=True)
            beam = candidates[: self.width]

        best_actions = beam[0][2] if beam else []
        if not best_actions:
            return GreedyStrategy().select_action(cube=cube, encoder=encoder, model=model, rng=rng)
        return best_actions[0]


def rollout(
    *,
    cube: Cube,
    encoder: StateEncoder,
    model: PolicyModel,
    strategy: InferenceStrategy,
    max_moves: int,
    seed: int,
) -> tuple[bool, int, float]:
    rng = random.Random(seed)
    moves = Cube.legal_moves()
    start = time.perf_counter()
    for step in range(1, max_moves + 1):
        action = strategy.select_action(cube=cube, encoder=encoder, model=model, rng=rng)
        cube.apply_move(moves[action])
        if cube.is_solved():
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            return True, step, elapsed_ms
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    return False, max_moves, elapsed_ms


INFERENCE_REGISTRY: Registry[InferenceStrategy] = Registry()
INFERENCE_REGISTRY.register("greedy-v1", lambda **_: GreedyStrategy())
INFERENCE_REGISTRY.register(
    "temperature-v1",
    lambda **kwargs: TemperatureStrategy(temperature=float(kwargs.get("temperature", 1.0))),
)
INFERENCE_REGISTRY.register(
    "beam-v1",
    lambda **kwargs: BeamStrategy(width=int(kwargs.get("width", 3)), horizon=int(kwargs.get("horizon", 4))),
)

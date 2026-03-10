"""Gymnasium environment binding for the 2x2x2 Rubik's cube."""

from __future__ import annotations

from io import TextIOBase
import random
import sys
from typing import Any

import gymnasium as gym
import numpy as np
from gymnasium import spaces

from .cube import Cube
from .renderer import render_ascii_net

ENV_ID = "rubiks/RubiksCube-v0"
FACE_ORDER = ("U", "D", "F", "B", "R", "L")
FACE_TO_ID = {face: idx for idx, face in enumerate(FACE_ORDER)}


class RubiksCubeEnv(gym.Env[np.ndarray, int]):
    """Gymnasium-compatible environment for a 2x2x2 Rubik's cube."""

    metadata = {"render_modes": ["human", "ansi"]}

    def __init__(
        self,
        *,
        scramble_moves: int = 0,
        max_steps: int | None = None,
        solved_reward: float = 1.0,
        unsolved_reward: float = 0.0,
        step_penalty: float = 0.0,
        render_mode: str | None = None,
        out_stream: TextIOBase | None = None,
    ) -> None:
        if scramble_moves < 0:
            raise ValueError("scramble_moves must be >= 0")
        if max_steps is not None and max_steps <= 0:
            raise ValueError("max_steps must be > 0 when provided")
        if render_mode is not None and render_mode not in self.metadata["render_modes"]:
            raise ValueError(f"Unsupported render mode: {render_mode}")

        self.scramble_moves = scramble_moves
        self.max_steps = max_steps
        self.solved_reward = solved_reward
        self.unsolved_reward = unsolved_reward
        self.step_penalty = step_penalty
        self.render_mode = render_mode
        self._out_stream = out_stream if out_stream is not None else sys.stdout

        self._action_to_move = Cube.legal_moves()
        self.action_space = spaces.Discrete(len(self._action_to_move))
        # 2x2x2 has 6 faces * 4 stickers. Each sticker is encoded as [0..5].
        self.observation_space = spaces.MultiDiscrete(np.full(24, len(FACE_ORDER), dtype=np.int64))

        self._cube = Cube()
        self._steps = 0

    @property
    def action_to_move(self) -> tuple[str, ...]:
        return self._action_to_move

    def _encode_observation(self) -> np.ndarray:
        values: list[int] = []
        for face in FACE_ORDER:
            grid = self._cube.face_grid(face)
            for row in grid:
                for sticker in row:
                    values.append(FACE_TO_ID[sticker])
        return np.asarray(values, dtype=np.int8)

    def _resolve_scramble_moves(self, options: dict[str, Any] | None) -> int:
        if options is None:
            return self.scramble_moves
        value = options.get("scramble_moves", self.scramble_moves)
        if not isinstance(value, int):
            raise ValueError("options['scramble_moves'] must be an int")
        if value < 0:
            raise ValueError("options['scramble_moves'] must be >= 0")
        return value

    def reset(
        self,
        *,
        seed: int | None = None,
        options: dict[str, Any] | None = None,
    ) -> tuple[np.ndarray, dict[str, Any]]:
        super().reset(seed=seed)
        self._cube = Cube()
        self._steps = 0

        scramble_count = self._resolve_scramble_moves(options)
        rng_seed = int(self.np_random.integers(0, 2**32 - 1))
        scramble_rng = random.Random(rng_seed)
        scramble_seq = self._cube.scramble(scramble_count, rng=scramble_rng)

        observation = self._encode_observation()
        info = {
            "is_solved": self._cube.is_solved(),
            "steps": self._steps,
            "scramble": tuple(scramble_seq),
        }
        return observation, info

    def step(self, action: int) -> tuple[np.ndarray, float, bool, bool, dict[str, Any]]:
        if not self.action_space.contains(action):
            raise ValueError(f"Action {action!r} is out of bounds for action space")

        move = self._action_to_move[action]
        self._cube.apply_move(move)
        self._steps += 1

        solved = self._cube.is_solved()
        terminated = solved
        truncated = bool(self.max_steps is not None and self._steps >= self.max_steps and not solved)

        reward = self.solved_reward if solved else self.unsolved_reward
        reward += self.step_penalty

        observation = self._encode_observation()
        info = {
            "move": move,
            "is_solved": solved,
            "steps": self._steps,
        }
        return observation, reward, terminated, truncated, info

    def render(self) -> str | None:
        if self.render_mode is None:
            return None
        text = render_ascii_net(self._cube)
        if self.render_mode == "ansi":
            return text
        print(text, file=self._out_stream)
        return None

    def close(self) -> None:
        return None


def register_env() -> None:
    """Register the Rubik's cube Gymnasium environment if needed."""

    if ENV_ID in gym.envs.registration.registry:
        return
    gym.register(
        id=ENV_ID,
        entry_point="rubiks.gym_env:RubiksCubeEnv",
    )

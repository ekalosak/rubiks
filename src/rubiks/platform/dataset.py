from __future__ import annotations

from collections import Counter
import random

import numpy as np

from rubiks.cube import Cube
from rubiks.platform.types import StateEncoder, SupervisedDataset


def inverse_move(move: str) -> str:
    if move.endswith("2"):
        return move
    if move.endswith("'"):
        return move[:-1]
    return move + "'"


def inverse_sequence(moves: list[str]) -> list[str]:
    return [inverse_move(move) for move in reversed(moves)]


def build_solver_trajectory_dataset(
    *,
    encoder: StateEncoder,
    samples: int,
    scramble_depths: tuple[int, ...],
    seed: int,
) -> SupervisedDataset:
    if samples <= 0:
        raise ValueError("samples must be > 0")
    if not scramble_depths:
        raise ValueError("scramble_depths must not be empty")

    rng = random.Random(seed)
    action_index = {move: i for i, move in enumerate(Cube.legal_moves())}

    xs: list[np.ndarray] = []
    ys: list[int] = []
    depth_counter: Counter[int] = Counter()

    for _ in range(samples):
        depth = rng.choice(scramble_depths)
        depth_counter[depth] += 1

        cube = Cube(rng=random.Random(rng.randint(0, 2**31 - 1)))
        scramble = cube.scramble(depth)
        solution = inverse_sequence(scramble)

        for move in solution:
            xs.append(encoder.encode_cube(cube))
            ys.append(action_index[move])
            cube.apply_move(move)

    inputs = np.stack(xs).astype(np.float32)
    targets = np.asarray(ys, dtype=np.int64)
    metadata = {
        "samples": samples,
        "scramble_depths": tuple(scramble_depths),
        "depth_coverage": dict(sorted(depth_counter.items())),
        "examples": int(targets.shape[0]),
    }
    return SupervisedDataset(inputs=inputs, targets=targets, metadata=metadata)

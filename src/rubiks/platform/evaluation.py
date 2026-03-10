from __future__ import annotations

from dataclasses import dataclass
import random
from typing import Any

from rubiks.cube import Cube
from rubiks.platform.inference import InferenceStrategy, rollout
from rubiks.platform.types import PolicyModel, StateEncoder


@dataclass(frozen=True)
class DepthMetrics:
    depth: int
    solve_rate: float
    average_moves: float
    average_latency_ms: float


def evaluate_strategy(
    *,
    encoder: StateEncoder,
    model: PolicyModel,
    strategy: InferenceStrategy,
    depths: tuple[int, ...],
    episodes_per_depth: int,
    max_moves: int,
    seed: int,
) -> dict[str, Any]:
    random_source = random.Random(seed)
    per_depth: list[DepthMetrics] = []

    for depth in depths:
        solved_count = 0
        total_moves = 0
        total_latency = 0.0

        for _ in range(episodes_per_depth):
            cube_seed = random_source.randint(0, 2**31 - 1)
            rollout_seed = random_source.randint(0, 2**31 - 1)

            cube = Cube(rng=random.Random(cube_seed))
            cube.scramble(depth)
            solved, moves, latency_ms = rollout(
                cube=cube,
                encoder=encoder,
                model=model,
                strategy=strategy,
                max_moves=max_moves,
                seed=rollout_seed,
            )
            solved_count += int(solved)
            total_moves += moves
            total_latency += latency_ms

        episodes = float(episodes_per_depth)
        per_depth.append(
            DepthMetrics(
                depth=depth,
                solve_rate=solved_count / episodes,
                average_moves=total_moves / episodes,
                average_latency_ms=total_latency / episodes,
            )
        )

    return {
        "depth_metrics": [
            {
                "depth": m.depth,
                "solve_rate": m.solve_rate,
                "average_moves": m.average_moves,
                "average_latency_ms": m.average_latency_ms,
            }
            for m in per_depth
        ],
        "overall_solve_rate": sum(m.solve_rate for m in per_depth) / max(1, len(per_depth)),
    }

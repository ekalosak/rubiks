from __future__ import annotations

import numpy as np

from rubiks.cube import Cube
from rubiks.gym_env import FACE_ORDER, FACE_TO_ID
from rubiks.platform.registry import Registry
from rubiks.platform.types import StateEncoder


class StickerEncoder:
    """Default 2x2x2 sticker encoder used by baseline models."""

    output_dim = 24

    def encode_cube(self, cube: Cube) -> np.ndarray:
        values: list[float] = []
        for face in FACE_ORDER:
            grid = cube.face_grid(face)
            for row in grid:
                for sticker in row:
                    values.append(float(FACE_TO_ID[sticker]))
        return np.asarray(values, dtype=np.float32)


ENCODER_REGISTRY: Registry[StateEncoder] = Registry()
ENCODER_REGISTRY.register("sticker-v1", lambda **_: StickerEncoder())

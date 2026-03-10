from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import numpy as np

from rubiks.cube import Cube


class StateEncoder(Protocol):
    def encode_cube(self, cube: Cube) -> np.ndarray:
        """Encode a cube state into a 1D float vector."""


class PolicyModel(Protocol):
    action_count: int

    def predict_logits(self, x: np.ndarray) -> np.ndarray:
        """Return logits with shape (batch, action_count)."""

    def train_batch(self, x: np.ndarray, y: np.ndarray, *, learning_rate: float) -> float:
        """Run one update step and return average loss."""

    def to_checkpoint(self) -> dict[str, np.ndarray]:
        """Serialize model tensors for checkpointing."""

    def load_checkpoint(self, tensors: dict[str, np.ndarray]) -> None:
        """Restore model tensors from checkpoint data."""


@dataclass(frozen=True)
class SupervisedDataset:
    inputs: np.ndarray
    targets: np.ndarray
    metadata: dict[str, object]

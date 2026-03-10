from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

import numpy as np

from rubiks.platform.registry import Registry
from rubiks.platform.types import PolicyModel, SupervisedDataset


@dataclass
class TrainingResult:
    train_losses: list[float]
    val_losses: list[float]
    best_val_loss: float
    epochs_completed: int


class SupervisedTrainer:
    def __init__(
        self,
        *,
        epochs: int = 20,
        batch_size: int = 32,
        learning_rate: float = 0.05,
        val_split: float = 0.2,
        patience: int = 4,
        seed: int = 0,
    ) -> None:
        self.epochs = epochs
        self.batch_size = batch_size
        self.learning_rate = learning_rate
        self.val_split = val_split
        self.patience = patience
        self.seed = seed

    def _cross_entropy(self, logits: np.ndarray, targets: np.ndarray) -> float:
        shifted = logits - np.max(logits, axis=1, keepdims=True)
        exp_logits = np.exp(shifted)
        probs = exp_logits / np.sum(exp_logits, axis=1, keepdims=True)
        losses = -np.log(np.clip(probs[np.arange(targets.shape[0]), targets], 1e-8, 1.0))
        return float(np.mean(losses))

    def fit(self, model: PolicyModel, dataset: SupervisedDataset) -> TrainingResult:
        x = dataset.inputs
        y = dataset.targets
        rng = np.random.default_rng(self.seed)

        indices = np.arange(x.shape[0])
        rng.shuffle(indices)
        split = max(1, int(x.shape[0] * (1.0 - self.val_split)))
        train_idx = indices[:split]
        val_idx = indices[split:]

        train_losses: list[float] = []
        val_losses: list[float] = []
        best_val = float("inf")
        stale = 0

        for _epoch in range(self.epochs):
            rng.shuffle(train_idx)
            batch_losses: list[float] = []
            for start in range(0, train_idx.shape[0], self.batch_size):
                idx = train_idx[start : start + self.batch_size]
                loss = model.train_batch(x[idx], y[idx], learning_rate=self.learning_rate)
                batch_losses.append(loss)

            train_loss = float(np.mean(batch_losses)) if batch_losses else 0.0
            train_losses.append(train_loss)

            if val_idx.size:
                val_logits = model.predict_logits(x[val_idx])
                val_loss = self._cross_entropy(val_logits, y[val_idx])
            else:
                val_loss = train_loss
            val_losses.append(val_loss)

            if val_loss < best_val - 1e-8:
                best_val = val_loss
                stale = 0
            else:
                stale += 1
                if stale >= self.patience:
                    break

        return TrainingResult(
            train_losses=train_losses,
            val_losses=val_losses,
            best_val_loss=best_val,
            epochs_completed=len(train_losses),
        )


def save_checkpoint(path: str | Path, model: PolicyModel, *, metadata: dict[str, Any]) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    tensors = model.to_checkpoint()
    tensor_map: dict[str, Any] = dict(tensors)
    np.savez(str(target), **tensor_map)
    meta_path = target.with_suffix(".json")
    meta_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")


def load_checkpoint(path: str | Path, model: PolicyModel) -> dict[str, Any]:
    source = Path(path)
    with np.load(source) as npz:
        tensors = {key: np.asarray(npz[key]) for key in npz.files}
    model.load_checkpoint(tensors)
    meta_path = source.with_suffix(".json")
    if meta_path.exists():
        return json.loads(meta_path.read_text(encoding="utf-8"))
    return {}


TRAINER_REGISTRY: Registry[SupervisedTrainer] = Registry()


def _build_supervised_trainer(**kwargs: Any) -> SupervisedTrainer:
    return SupervisedTrainer(
        epochs=int(kwargs.get("epochs", 20)),
        batch_size=int(kwargs.get("batch_size", 32)),
        learning_rate=float(kwargs.get("learning_rate", 0.05)),
        val_split=float(kwargs.get("val_split", 0.2)),
        patience=int(kwargs.get("patience", 4)),
        seed=int(kwargs.get("seed", 0)),
    )


TRAINER_REGISTRY.register("supervised-v1", _build_supervised_trainer)

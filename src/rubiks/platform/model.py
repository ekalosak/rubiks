from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from rubiks.cube import Cube
from rubiks.platform.registry import Registry
from rubiks.platform.types import PolicyModel


def _relu(x: np.ndarray) -> np.ndarray:
    return np.maximum(x, 0.0)


def _relu_grad(x: np.ndarray) -> np.ndarray:
    return (x > 0.0).astype(np.float32)


@dataclass
class MLPPolicyModel:
    input_dim: int
    action_count: int = len(Cube.legal_moves())
    hidden_sizes: tuple[int, ...] = (64, 64)
    activation: str = "relu"
    seed: int = 0

    def __post_init__(self) -> None:
        self._rng = np.random.default_rng(self.seed)
        sizes = (self.input_dim,) + self.hidden_sizes + (self.action_count,)
        self.weights: list[np.ndarray] = []
        self.biases: list[np.ndarray] = []
        for in_dim, out_dim in zip(sizes[:-1], sizes[1:], strict=True):
            scale = np.sqrt(2.0 / max(1, in_dim))
            w = self._rng.normal(0.0, scale, size=(in_dim, out_dim)).astype(np.float32)
            b = np.zeros((out_dim,), dtype=np.float32)
            self.weights.append(w)
            self.biases.append(b)

    def _activate(self, x: np.ndarray) -> np.ndarray:
        if self.activation == "relu":
            return _relu(x)
        if self.activation == "tanh":
            return np.tanh(x)
        raise ValueError(f"Unsupported activation: {self.activation}")

    def _activate_grad(self, x: np.ndarray) -> np.ndarray:
        if self.activation == "relu":
            return _relu_grad(x)
        if self.activation == "tanh":
            y = np.tanh(x)
            return 1.0 - (y * y)
        raise ValueError(f"Unsupported activation: {self.activation}")

    def predict_logits(self, x: np.ndarray) -> np.ndarray:
        batch = x if x.ndim == 2 else np.expand_dims(x, axis=0)
        h = batch.astype(np.float32)
        for w, b in zip(self.weights[:-1], self.biases[:-1], strict=True):
            h = self._activate(h @ w + b)
        return h @ self.weights[-1] + self.biases[-1]

    def train_batch(self, x: np.ndarray, y: np.ndarray, *, learning_rate: float) -> float:
        batch = x.astype(np.float32)
        targets = y.astype(np.int64)

        pre_acts: list[np.ndarray] = []
        acts: list[np.ndarray] = [batch]
        h = batch
        for w, b in zip(self.weights[:-1], self.biases[:-1], strict=True):
            z = h @ w + b
            pre_acts.append(z)
            h = self._activate(z)
            acts.append(h)

        logits = h @ self.weights[-1] + self.biases[-1]
        shifted = logits - np.max(logits, axis=1, keepdims=True)
        exp_logits = np.exp(shifted)
        probs = exp_logits / np.sum(exp_logits, axis=1, keepdims=True)

        n = batch.shape[0]
        loss = -np.log(np.clip(probs[np.arange(n), targets], 1e-8, 1.0)).mean()

        grad_logits = probs
        grad_logits[np.arange(n), targets] -= 1.0
        grad_logits /= float(n)

        grad_w: list[np.ndarray] = [np.zeros_like(w) for w in self.weights]
        grad_b: list[np.ndarray] = [np.zeros_like(b) for b in self.biases]

        grad_w[-1] = acts[-1].T @ grad_logits
        grad_b[-1] = np.sum(grad_logits, axis=0)

        grad_h = grad_logits @ self.weights[-1].T
        for index in range(len(self.hidden_sizes) - 1, -1, -1):
            z = pre_acts[index]
            grad_z = grad_h * self._activate_grad(z)
            grad_w[index] = acts[index].T @ grad_z
            grad_b[index] = np.sum(grad_z, axis=0)
            grad_h = grad_z @ self.weights[index].T

        for i in range(len(self.weights)):
            self.weights[i] -= learning_rate * grad_w[i]
            self.biases[i] -= learning_rate * grad_b[i]

        return float(loss)

    def to_checkpoint(self) -> dict[str, np.ndarray]:
        tensors: dict[str, np.ndarray] = {
            "meta_hidden_sizes": np.asarray(self.hidden_sizes, dtype=np.int64),
            "meta_input_dim": np.asarray([self.input_dim], dtype=np.int64),
            "meta_action_count": np.asarray([self.action_count], dtype=np.int64),
        }
        for index, (w, b) in enumerate(zip(self.weights, self.biases, strict=True)):
            tensors[f"w_{index}"] = w
            tensors[f"b_{index}"] = b
        return tensors

    def load_checkpoint(self, tensors: dict[str, np.ndarray]) -> None:
        self.weights = []
        self.biases = []
        layer = 0
        while f"w_{layer}" in tensors:
            self.weights.append(np.asarray(tensors[f"w_{layer}"], dtype=np.float32))
            self.biases.append(np.asarray(tensors[f"b_{layer}"], dtype=np.float32))
            layer += 1


MODEL_REGISTRY: Registry[PolicyModel] = Registry()


def _build_mlp_policy(**kwargs: Any) -> MLPPolicyModel:
    return MLPPolicyModel(
        input_dim=int(kwargs.get("input_dim", 24)),
        action_count=int(kwargs.get("action_count", len(Cube.legal_moves()))),
        hidden_sizes=tuple(int(x) for x in kwargs.get("hidden_sizes", (64, 64))),
        activation=str(kwargs.get("activation", "relu")),
        seed=int(kwargs.get("seed", 0)),
    )


MODEL_REGISTRY.register("mlp-policy-v1", _build_mlp_policy)

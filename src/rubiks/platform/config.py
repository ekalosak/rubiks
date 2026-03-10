from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ComponentConfig:
    name: str
    params: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class TrainConfig:
    samples: int = 64
    scramble_depths: tuple[int, ...] = (1, 2, 3, 4)
    val_split: float = 0.2
    epochs: int = 20
    batch_size: int = 32
    learning_rate: float = 0.05
    patience: int = 4


@dataclass(frozen=True)
class EvalConfig:
    depths: tuple[int, ...] = (1, 2, 3, 4)
    episodes_per_depth: int = 20
    max_moves: int = 12


@dataclass(frozen=True)
class ExperimentConfig:
    seed: int = 0
    mode: str = "train_then_eval"
    output_dir: str = "artifacts/default"
    encoder: ComponentConfig = field(default_factory=lambda: ComponentConfig(name="sticker-v1"))
    model: ComponentConfig = field(default_factory=lambda: ComponentConfig(name="mlp-policy-v1"))
    trainer: ComponentConfig = field(default_factory=lambda: ComponentConfig(name="supervised-v1"))
    inference: tuple[ComponentConfig, ...] = field(
        default_factory=lambda: (
            ComponentConfig(name="greedy-v1"),
            ComponentConfig(name="temperature-v1", params={"temperature": 0.8}),
        )
    )
    train: TrainConfig = field(default_factory=TrainConfig)
    eval: EvalConfig = field(default_factory=EvalConfig)


def _require_mapping(value: Any, *, where: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"Expected object for {where}")
    return value


def _parse_component(value: Any, *, where: str) -> ComponentConfig:
    node = _require_mapping(value, where=where)
    name = node.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValueError(f"{where}.name must be a non-empty string")
    params = node.get("params", {})
    if not isinstance(params, dict):
        raise ValueError(f"{where}.params must be an object")
    return ComponentConfig(name=name, params=params)


def _parse_train(value: Any) -> TrainConfig:
    node = _require_mapping(value, where="train")
    depths = tuple(int(x) for x in node.get("scramble_depths", (1, 2, 3, 4)))
    if any(x < 0 for x in depths):
        raise ValueError("train.scramble_depths must be non-negative")
    return TrainConfig(
        samples=int(node.get("samples", 64)),
        scramble_depths=depths,
        val_split=float(node.get("val_split", 0.2)),
        epochs=int(node.get("epochs", 20)),
        batch_size=int(node.get("batch_size", 32)),
        learning_rate=float(node.get("learning_rate", 0.05)),
        patience=int(node.get("patience", 4)),
    )


def _parse_eval(value: Any) -> EvalConfig:
    node = _require_mapping(value, where="eval")
    depths = tuple(int(x) for x in node.get("depths", (1, 2, 3, 4)))
    return EvalConfig(
        depths=depths,
        episodes_per_depth=int(node.get("episodes_per_depth", 20)),
        max_moves=int(node.get("max_moves", 12)),
    )


def validate_config(config: ExperimentConfig) -> None:
    if config.mode not in {"train", "eval", "train_then_eval"}:
        raise ValueError("mode must be one of: train, eval, train_then_eval")
    if config.train.samples <= 0:
        raise ValueError("train.samples must be > 0")
    if not (0.0 < config.train.val_split < 1.0):
        raise ValueError("train.val_split must be in (0, 1)")
    if config.train.epochs <= 0:
        raise ValueError("train.epochs must be > 0")
    if config.train.batch_size <= 0:
        raise ValueError("train.batch_size must be > 0")
    if config.train.learning_rate <= 0:
        raise ValueError("train.learning_rate must be > 0")
    if config.eval.episodes_per_depth <= 0:
        raise ValueError("eval.episodes_per_depth must be > 0")
    if config.eval.max_moves <= 0:
        raise ValueError("eval.max_moves must be > 0")
    if not config.inference:
        raise ValueError("inference list must not be empty")


def load_config(path: str | Path) -> ExperimentConfig:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    node = _require_mapping(raw, where="root")

    inference_list = node.get("inference", [{"name": "greedy-v1"}])
    if not isinstance(inference_list, list) or not inference_list:
        raise ValueError("inference must be a non-empty list")

    config = ExperimentConfig(
        seed=int(node.get("seed", 0)),
        mode=str(node.get("mode", "train_then_eval")),
        output_dir=str(node.get("output_dir", "artifacts/default")),
        encoder=_parse_component(node.get("encoder", {"name": "sticker-v1"}), where="encoder"),
        model=_parse_component(node.get("model", {"name": "mlp-policy-v1"}), where="model"),
        trainer=_parse_component(node.get("trainer", {"name": "supervised-v1"}), where="trainer"),
        inference=tuple(
            _parse_component(item, where=f"inference[{index}]")
            for index, item in enumerate(inference_list)
        ),
        train=_parse_train(node.get("train", {})),
        eval=_parse_eval(node.get("eval", {})),
    )
    validate_config(config)
    return config


def config_to_dict(config: ExperimentConfig) -> dict[str, Any]:
    return asdict(config)

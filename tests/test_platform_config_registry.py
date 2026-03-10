from __future__ import annotations

import json

import pytest

from rubiks.platform.config import ExperimentConfig, load_config, validate_config
from rubiks.platform.encoder import ENCODER_REGISTRY
from rubiks.platform.inference import INFERENCE_REGISTRY
from rubiks.platform.model import MODEL_REGISTRY
from rubiks.platform.trainer import TRAINER_REGISTRY


def test_default_registries_have_baseline_components() -> None:
    assert "sticker-v1" in ENCODER_REGISTRY.names()
    assert "mlp-policy-v1" in MODEL_REGISTRY.names()
    assert "supervised-v1" in TRAINER_REGISTRY.names()
    assert "greedy-v1" in INFERENCE_REGISTRY.names()


def test_load_config_and_validate(tmp_path) -> None:
    config_path = tmp_path / "exp.json"
    config_path.write_text(
        json.dumps(
            {
                "seed": 1,
                "mode": "train",
                "output_dir": str(tmp_path / "artifacts"),
                "encoder": {"name": "sticker-v1"},
                "model": {"name": "mlp-policy-v1", "params": {"hidden_sizes": [32]}},
                "trainer": {"name": "supervised-v1"},
                "inference": [{"name": "greedy-v1"}],
                "train": {
                    "samples": 12,
                    "scramble_depths": [1, 2],
                    "val_split": 0.2,
                    "epochs": 2,
                    "batch_size": 4,
                    "learning_rate": 0.05,
                    "patience": 2,
                },
                "eval": {"depths": [1], "episodes_per_depth": 2, "max_moves": 4},
            }
        ),
        encoding="utf-8",
    )

    config = load_config(config_path)
    assert config.mode == "train"
    assert config.train.samples == 12
    validate_config(config)


def test_validate_rejects_bad_mode() -> None:
    bad = ExperimentConfig(mode="invalid")
    with pytest.raises(ValueError):
        validate_config(bad)

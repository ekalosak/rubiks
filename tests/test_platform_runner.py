from __future__ import annotations

import json

from rubiks.platform.config import load_config
from rubiks.platform.runner import run_experiment


def test_runner_train_then_eval_generates_artifacts(tmp_path) -> None:
    output_dir = tmp_path / "artifacts"
    config_path = tmp_path / "config.json"
    config_path.write_text(
        json.dumps(
            {
                "seed": 11,
                "mode": "train_then_eval",
                "output_dir": str(output_dir),
                "encoder": {"name": "sticker-v1"},
                "model": {"name": "mlp-policy-v1", "params": {"hidden_sizes": [32]}},
                "trainer": {"name": "supervised-v1"},
                "inference": [{"name": "greedy-v1"}, {"name": "temperature-v1", "params": {"temperature": 1.0}}],
                "train": {
                    "samples": 16,
                    "scramble_depths": [1, 2],
                    "val_split": 0.2,
                    "epochs": 3,
                    "batch_size": 8,
                    "learning_rate": 0.05,
                    "patience": 2,
                },
                "eval": {"depths": [1, 2], "episodes_per_depth": 3, "max_moves": 6},
            }
        ),
        encoding="utf-8",
    )

    config = load_config(config_path)
    result = run_experiment(config)

    assert "train" in result
    assert "eval" in result
    assert (output_dir / "checkpoint.npz").exists()
    assert (output_dir / "metrics.json").exists()
    assert (output_dir / "config.snapshot.json").exists()


def test_runner_is_reproducible_with_same_seed(tmp_path) -> None:
    output_a = tmp_path / "run-a"
    output_b = tmp_path / "run-b"

    base = {
        "seed": 19,
        "mode": "train_then_eval",
        "encoder": {"name": "sticker-v1"},
        "model": {"name": "mlp-policy-v1", "params": {"hidden_sizes": [24]}},
        "trainer": {"name": "supervised-v1"},
        "inference": [{"name": "greedy-v1"}],
        "train": {
            "samples": 12,
            "scramble_depths": [1, 2],
            "val_split": 0.2,
            "epochs": 2,
            "batch_size": 6,
            "learning_rate": 0.05,
            "patience": 2,
        },
        "eval": {"depths": [1, 2], "episodes_per_depth": 3, "max_moves": 6},
    }

    config_a_path = tmp_path / "config-a.json"
    config_b_path = tmp_path / "config-b.json"
    config_a = dict(base, output_dir=str(output_a))
    config_b = dict(base, output_dir=str(output_b))
    config_a_path.write_text(json.dumps(config_a), encoding="utf-8")
    config_b_path.write_text(json.dumps(config_b), encoding="utf-8")

    result_a = run_experiment(load_config(config_a_path))
    result_b = run_experiment(load_config(config_b_path))

    assert result_a["train"]["best_val_loss"] == result_b["train"]["best_val_loss"]
    assert result_a["eval"]["greedy-v1"]["overall_solve_rate"] == result_b["eval"]["greedy-v1"]["overall_solve_rate"]

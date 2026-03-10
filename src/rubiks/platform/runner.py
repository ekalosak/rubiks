from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from rubiks.cube import Cube
from rubiks.platform.config import ExperimentConfig, config_to_dict, load_config, validate_config
from rubiks.platform.dataset import build_solver_trajectory_dataset
from rubiks.platform.encoder import ENCODER_REGISTRY
from rubiks.platform.evaluation import evaluate_strategy
from rubiks.platform.inference import INFERENCE_REGISTRY
from rubiks.platform.model import MODEL_REGISTRY
from rubiks.platform.trainer import TRAINER_REGISTRY, load_checkpoint, save_checkpoint


def _artifact_paths(output_dir: str) -> dict[str, Path]:
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    return {
        "root": root,
        "checkpoint": root / "checkpoint.npz",
        "metrics": root / "metrics.json",
        "config": root / "config.snapshot.json",
    }


def run_experiment(config: ExperimentConfig) -> dict[str, Any]:
    validate_config(config)
    paths = _artifact_paths(config.output_dir)

    encoder = ENCODER_REGISTRY.create(config.encoder.name, **config.encoder.params)
    model_params = {
        "input_dim": int(getattr(encoder, "output_dim", 24)),
        "action_count": len(Cube.legal_moves()),
        "seed": config.seed,
        **config.model.params,
    }
    model = MODEL_REGISTRY.create(config.model.name, **model_params)

    results: dict[str, Any] = {"mode": config.mode, "seed": config.seed}

    if config.mode in {"train", "train_then_eval"}:
        trainer = TRAINER_REGISTRY.create(
            config.trainer.name,
            **config.trainer.params,
            epochs=config.train.epochs,
            batch_size=config.train.batch_size,
            learning_rate=config.train.learning_rate,
            val_split=config.train.val_split,
            patience=config.train.patience,
            seed=config.seed,
        )
        dataset = build_solver_trajectory_dataset(
            encoder=encoder,
            samples=config.train.samples,
            scramble_depths=config.train.scramble_depths,
            seed=config.seed,
        )
        train_result = trainer.fit(model, dataset)
        checkpoint_meta = {
            "seed": config.seed,
            "train": {
                "best_val_loss": train_result.best_val_loss,
                "epochs_completed": train_result.epochs_completed,
                "dataset_examples": int(dataset.targets.shape[0]),
            },
        }
        save_checkpoint(paths["checkpoint"], model, metadata=checkpoint_meta)
        results["train"] = {
            "best_val_loss": train_result.best_val_loss,
            "epochs_completed": train_result.epochs_completed,
            "dataset_metadata": dataset.metadata,
        }

    if config.mode in {"eval", "train_then_eval"}:
        if config.mode == "eval":
            load_checkpoint(paths["checkpoint"], model)
        eval_results: dict[str, Any] = {}
        for strategy_config in config.inference:
            strategy = INFERENCE_REGISTRY.create(strategy_config.name, **strategy_config.params)
            eval_results[strategy_config.name] = evaluate_strategy(
                encoder=encoder,
                model=model,
                strategy=strategy,
                depths=config.eval.depths,
                episodes_per_depth=config.eval.episodes_per_depth,
                max_moves=config.eval.max_moves,
                seed=config.seed,
            )
        results["eval"] = eval_results

    paths["config"].write_text(json.dumps(config_to_dict(config), indent=2), encoding="utf-8")
    paths["metrics"].write_text(json.dumps(results, indent=2), encoding="utf-8")
    return results


def run_experiment_from_path(config_path: str | Path) -> dict[str, Any]:
    config = load_config(config_path)
    return run_experiment(config)

from __future__ import annotations

import random

import numpy as np

from rubiks.cube import Cube
from rubiks.platform.dataset import build_solver_trajectory_dataset
from rubiks.platform.encoder import ENCODER_REGISTRY
from rubiks.platform.inference import BeamStrategy, GreedyStrategy, TemperatureStrategy
from rubiks.platform.model import MODEL_REGISTRY
from rubiks.platform.trainer import TRAINER_REGISTRY


def test_encoder_model_contract_shapes() -> None:
    encoder = ENCODER_REGISTRY.create("sticker-v1")
    model = MODEL_REGISTRY.create("mlp-policy-v1", input_dim=24, action_count=len(Cube.legal_moves()), seed=0)

    obs = encoder.encode_cube(Cube())
    logits = model.predict_logits(obs)

    assert obs.shape == (24,)
    assert logits.shape == (1, len(Cube.legal_moves()))


def test_trainer_contract_produces_losses() -> None:
    encoder = ENCODER_REGISTRY.create("sticker-v1")
    dataset = build_solver_trajectory_dataset(
        encoder=encoder,
        samples=12,
        scramble_depths=(1, 2),
        seed=3,
    )
    model = MODEL_REGISTRY.create("mlp-policy-v1", input_dim=24, action_count=len(Cube.legal_moves()), seed=3)
    trainer = TRAINER_REGISTRY.create(
        "supervised-v1",
        epochs=3,
        batch_size=8,
        learning_rate=0.05,
        val_split=0.2,
        patience=2,
        seed=3,
    )

    result = trainer.fit(model, dataset)
    assert result.epochs_completed >= 1
    assert len(result.train_losses) == result.epochs_completed


def test_inference_strategies_return_valid_actions() -> None:
    encoder = ENCODER_REGISTRY.create("sticker-v1")
    model = MODEL_REGISTRY.create("mlp-policy-v1", input_dim=24, action_count=len(Cube.legal_moves()), seed=5)
    cube = Cube()
    rng = random.Random(5)

    greedy = GreedyStrategy().select_action(cube=cube, encoder=encoder, model=model, rng=rng)
    temp = TemperatureStrategy(temperature=0.9).select_action(cube=cube, encoder=encoder, model=model, rng=rng)
    beam = BeamStrategy(width=2, horizon=2).select_action(cube=cube, encoder=encoder, model=model, rng=rng)

    for action in (greedy, temp, beam):
        assert isinstance(action, int)
        assert 0 <= action < len(Cube.legal_moves())

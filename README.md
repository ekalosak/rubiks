# Rubiks

A 2x2x2 Rubik's Cube environment and experiment platform for CPU training, inference strategy comparisons, and reproducible evaluation runs.

## Usage

Requirements:
- Python 3.12+
- uv

Install deps:

	uv sync

Run the game REPL:

	uv run rubiks

REPL commands:
- show
- is_solved
- scramble [n]
- help
- quit
- Move sequences, for example: R U R' U'

Run tests:

	uv run pytest

Run end-to-end baseline experiment:

	uv run python -c "from rubiks import run_experiment_from_path; run_experiment_from_path('configs/baseline-train-eval.json')"

This writes `checkpoint.npz`, `metrics.json`, and `config.snapshot.json` under the configured output directory.

Run eval-only using a saved checkpoint:

	uv run python -c "from rubiks import run_experiment_from_path; run_experiment_from_path('configs/baseline-eval-only.json')"

## Experiment Platform

The platform is config-driven and registry-based so components can be swapped without changing the runner orchestration.

Component families:
- encoder
- model
- trainer
- inference strategy

Built-in baseline components:
- sticker-v1 encoder
- mlp-policy-v1 model
- supervised-v1 trainer
- greedy-v1, temperature-v1, beam-v1 inference strategies

Sample configs:
- configs/baseline-train-eval.json
- configs/baseline-eval-only.json

Runner modes:
- train
- eval
- train_then_eval

Artifacts per run:
- checkpoint.npz
- metrics.json
- config.snapshot.json

## Gymnasium Environment

The package provides a Gymnasium-compatible environment for the 2x2x2 cube.
Importing `rubiks` auto-registers `rubiks/RubiksCube-v0`.

Register and build via Gymnasium:

```python
import gymnasium as gym
import rubiks

env = gym.make("rubiks/RubiksCube-v0", scramble_moves=4, max_steps=50)
obs, info = env.reset(seed=42)

for _ in range(50):
	action = env.action_space.sample()
	obs, reward, terminated, truncated, info = env.step(action)
	if terminated or truncated:
		break

env.close()
```

Direct class usage:

```python
from rubiks import RubiksCubeEnv

env = RubiksCubeEnv(scramble_moves=3, render_mode="ansi")
obs, info = env.reset(seed=0)
text = env.render()
```


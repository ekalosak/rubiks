# Rubiks

An RL gym and agent for solving Rubiks cubes.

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


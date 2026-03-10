from __future__ import annotations

from io import StringIO

import gymnasium as gym
from gymnasium.utils.env_checker import check_env
import numpy as np
import pytest

from rubiks import ENV_ID, Cube, RubiksCubeEnv


def test_action_mapping_is_stable_and_complete() -> None:
    env = RubiksCubeEnv()
    assert env.action_to_move == Cube.legal_moves()
    assert env.action_space.n == len(Cube.legal_moves())


def test_reset_returns_valid_observation_and_info() -> None:
    env = RubiksCubeEnv(scramble_moves=3)
    obs, info = env.reset(seed=7)

    assert env.observation_space.contains(obs)
    assert isinstance(info["scramble"], tuple)
    assert len(info["scramble"]) == 3
    assert info["steps"] == 0


def test_reset_with_same_seed_and_options_is_deterministic() -> None:
    env1 = RubiksCubeEnv()
    env2 = RubiksCubeEnv()

    obs1, info1 = env1.reset(seed=123, options={"scramble_moves": 5})
    obs2, info2 = env2.reset(seed=123, options={"scramble_moves": 5})

    assert np.array_equal(obs1, obs2)
    assert info1["scramble"] == info2["scramble"]


def test_step_returns_gymnasium_5_tuple() -> None:
    env = RubiksCubeEnv()
    env.reset(seed=0)
    step = env.step(0)
    assert len(step) == 5


def test_step_applies_expected_move_and_reports_info() -> None:
    env = RubiksCubeEnv()
    env.reset(seed=0)

    action = env.action_to_move.index("R")
    obs, reward, terminated, truncated, info = env.step(action)

    assert env.observation_space.contains(obs)
    assert reward == 0.0
    assert terminated is False
    assert truncated is False
    assert info["move"] == "R"
    assert info["steps"] == 1


def test_invalid_action_raises() -> None:
    env = RubiksCubeEnv()
    env.reset(seed=0)
    with pytest.raises(ValueError):
        env.step(env.action_space.n)


def test_termination_and_reward_when_solved() -> None:
    env = RubiksCubeEnv(solved_reward=2.0, unsolved_reward=-0.5)
    env.reset(seed=0)

    action_r = env.action_to_move.index("R")
    action_r_inv = env.action_to_move.index("R'")
    env.step(action_r)
    _, reward, terminated, truncated, info = env.step(action_r_inv)

    assert terminated is True
    assert truncated is False
    assert reward == 2.0
    assert info["is_solved"] is True


def test_truncation_when_max_steps_reached() -> None:
    env = RubiksCubeEnv(max_steps=1)
    env.reset(seed=0)

    action = env.action_to_move.index("R")
    _, _, terminated, truncated, _ = env.step(action)
    assert terminated is False
    assert truncated is True


def test_render_ansi_and_human_modes() -> None:
    env_ansi = RubiksCubeEnv(render_mode="ansi")
    env_ansi.reset(seed=0)
    text = env_ansi.render()
    assert isinstance(text, str)
    assert text

    stream = StringIO()
    env_human = RubiksCubeEnv(render_mode="human", out_stream=stream)
    env_human.reset(seed=0)
    result = env_human.render()
    assert result is None
    assert stream.getvalue().strip()


def test_environment_is_registered_for_gym_make() -> None:
    env = gym.make(ENV_ID)
    obs, _ = env.reset(seed=1)
    assert env.observation_space.contains(obs)


def test_env_checker_passes() -> None:
    env = RubiksCubeEnv()
    check_env(env)

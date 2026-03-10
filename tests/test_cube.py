from __future__ import annotations

import random

import pytest

from rubiks import Cube


def test_initial_cube_is_solved() -> None:
    cube = Cube()
    assert cube.is_solved()


@pytest.mark.parametrize("move", ["U", "D", "F", "B", "R", "L"])
def test_move_then_inverse_restores_state(move: str) -> None:
    cube = Cube()
    before = cube.copy()
    cube.apply_move(move).apply_move(f"{move}'")
    assert cube._state == before._state
    assert cube.is_solved()


def test_double_turn_applied_twice_restores_state() -> None:
    cube = Cube()
    before = cube.copy()
    cube.apply_move("R2").apply_move("R2")
    assert cube._state == before._state


def test_composable_sequence_is_deterministic() -> None:
    sequence = "R U R' U'"
    c1 = Cube().apply_moves(sequence)
    c2 = Cube().apply_moves(sequence)
    assert c1._state == c2._state


def test_non_identity_sequence_unsolves_cube() -> None:
    cube = Cube().apply_moves("R U")
    assert not cube.is_solved()


def test_scramble_default_applies_four_moves() -> None:
    cube = Cube(rng=random.Random(42))
    moves = cube.scramble()
    assert len(moves) == 4
    assert all(m in Cube.legal_moves() for m in moves)


def test_scramble_accepts_custom_count() -> None:
    cube = Cube(rng=random.Random(123))
    moves = cube.scramble(n_moves=7)
    assert len(moves) == 7


def test_scramble_negative_rejected() -> None:
    cube = Cube()
    with pytest.raises(ValueError):
        cube.scramble(n_moves=-1)


@pytest.mark.parametrize("move", ["X", "U3", "", "R''"])
def test_invalid_move_rejected(move: str) -> None:
    cube = Cube()
    with pytest.raises(ValueError):
        cube.apply_move(move)

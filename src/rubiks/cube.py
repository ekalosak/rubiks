"""Core Rubik's cube domain model.

The initial implementation supports a 3D 2x2x2 cube while keeping APIs
parameterized for future topology extensions.
"""

from __future__ import annotations

from dataclasses import dataclass
import random
import re
from typing import Iterable

Vector = tuple[int, int, int]
Position = Vector

FACE_NORMALS: dict[str, Vector] = {
    "U": (0, 1, 0),
    "D": (0, -1, 0),
    "F": (0, 0, 1),
    "B": (0, 0, -1),
    "R": (1, 0, 0),
    "L": (-1, 0, 0),
}

MOVE_RE = re.compile(r"^([UDFBRL])(2|')?$")

# Clockwise quarter-turn direction in right-hand-rule coordinates.
MOVE_SPECS: dict[str, tuple[str, int, int]] = {
    "U": ("y", 1, 1),
    "D": ("y", -1, -1),
    "R": ("x", 1, 1),
    "L": ("x", -1, -1),
    "F": ("z", 1, -1),
    "B": ("z", -1, 1),
}


def _rotate_90(vector: Vector, axis: str, direction: int) -> Vector:
    """Rotate vector by +/-90 degrees about axis.

    direction=+1 means +90 in right-hand-rule orientation.
    """
    x, y, z = vector
    if axis == "x":
        return (x, -direction * z, direction * y)
    if axis == "y":
        return (direction * z, y, -direction * x)
    if axis == "z":
        return (-direction * y, direction * x, z)
    raise ValueError(f"Unsupported axis: {axis}")


@dataclass(frozen=True)
class Topology:
    """Topology descriptor for future extensibility."""

    dimensions: int = 3
    size: int = 2


class Cube:
    """Rubik's cube state and move engine.

    Supported move notation:
    - Base moves: U D F B R L
    - Inverse turns: append `'` (example: R')
    - Double turns: append `2` (example: F2)
    """

    def __init__(
        self,
        *,
        size: int = 2,
        dimensions: int = 3,
        rng: random.Random | None = None,
    ) -> None:
        self.topology = Topology(dimensions=dimensions, size=size)
        if self.topology.dimensions != 3:
            raise NotImplementedError("Only 3D topology is currently supported")
        if self.topology.size != 2:
            raise NotImplementedError("Only size=2 is currently supported")

        self._coords = tuple(range(-(size - 1), size, 2))
        self._max = self._coords[-1]
        self._rng = rng or random.Random()
        self._state: dict[tuple[Position, Vector], str] = {}
        self._initialize_solved_state()

    @staticmethod
    def legal_moves() -> tuple[str, ...]:
        base = ("U", "D", "F", "B", "R", "L")
        suffix = ("", "'", "2")
        return tuple(m + s for m in base for s in suffix)

    def copy(self) -> Cube:
        clone = Cube(size=self.topology.size, dimensions=self.topology.dimensions)
        clone._state = dict(self._state)
        return clone

    def _initialize_solved_state(self) -> None:
        for face, normal in FACE_NORMALS.items():
            nx, ny, nz = normal
            for a in self._coords:
                for b in self._coords:
                    x = nx * self._max if nx else a
                    y = ny * self._max if ny else (a if nx else b)
                    z = nz * self._max if nz else b
                    if nz:
                        x = a
                        y = b
                    self._state[((x, y, z), normal)] = face

    def is_solved(self) -> bool:
        for face, normal in FACE_NORMALS.items():
            colors = [
                color
                for (position, sticker_normal), color in self._state.items()
                if sticker_normal == normal
            ]
            if any(color != face for color in colors):
                return False
        return True

    def apply_moves(self, moves: Iterable[str] | str) -> Cube:
        if isinstance(moves, str):
            moves = [token for token in moves.split() if token]
        for move in moves:
            self.apply_move(move)
        return self

    def apply_move(self, move: str) -> Cube:
        token = move.strip().upper()
        match = MOVE_RE.match(token)
        if not match:
            raise ValueError(f"Invalid move: {move}")

        face, modifier = match.groups()
        axis, layer_sign, clockwise_dir = MOVE_SPECS[face]
        turns = 2 if modifier == "2" else 1
        turn_dir = clockwise_dir
        if modifier == "'":
            turn_dir *= -1

        for _ in range(turns):
            self._rotate_layer(axis=axis, layer_value=layer_sign * self._max, direction=turn_dir)
        return self

    def _rotate_layer(self, *, axis: str, layer_value: int, direction: int) -> None:
        axis_index = {"x": 0, "y": 1, "z": 2}[axis]
        new_state: dict[tuple[Position, Vector], str] = {}

        for (position, normal), color in self._state.items():
            if position[axis_index] == layer_value:
                new_position = _rotate_90(position, axis, direction)
                new_normal = _rotate_90(normal, axis, direction)
                new_state[(new_position, new_normal)] = color
            else:
                new_state[(position, normal)] = color

        self._state = new_state

    def scramble(self, n_moves: int = 4, *, rng: random.Random | None = None) -> list[str]:
        if n_moves < 0:
            raise ValueError("n_moves must be >= 0")
        source = rng or self._rng
        pool = self.legal_moves()
        moves = [source.choice(pool) for _ in range(n_moves)]
        self.apply_moves(moves)
        return moves

    def face_grid(self, face: str) -> list[list[str]]:
        face = face.upper()
        if face not in FACE_NORMALS:
            raise ValueError(f"Unknown face: {face}")
        normal = FACE_NORMALS[face]
        size = self.topology.size
        grid = [["?" for _ in range(size)] for _ in range(size)]
        rank = {value: i for i, value in enumerate(self._coords)}

        for (position, sticker_normal), color in self._state.items():
            if sticker_normal != normal:
                continue
            row, col = self._row_col(face, position, rank)
            grid[row][col] = color

        return grid

    def _row_col(self, face: str, position: Position, rank: dict[int, int]) -> tuple[int, int]:
        x, y, z = position
        max_idx = self.topology.size - 1

        if face == "U":
            return rank[z], rank[x]
        if face == "D":
            return max_idx - rank[z], rank[x]
        if face == "F":
            return max_idx - rank[y], rank[x]
        if face == "B":
            return max_idx - rank[y], max_idx - rank[x]
        if face == "R":
            return max_idx - rank[y], max_idx - rank[z]
        if face == "L":
            return max_idx - rank[y], rank[z]
        raise ValueError(f"Unknown face: {face}")

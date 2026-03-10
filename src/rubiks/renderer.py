"""ASCII rendering utilities for cube state."""

from __future__ import annotations

from .cube import Cube


def render_ascii_net(cube: Cube) -> str:
    """Render an unfolded cube net.

    Layout:
          U
      L F R B
          D
    """
    size = cube.topology.size
    pad = " " * (size * 2 + 1)

    def fmt(face: str) -> list[str]:
        return [" ".join(row) for row in cube.face_grid(face)]

    up = fmt("U")
    left = fmt("L")
    front = fmt("F")
    right = fmt("R")
    back = fmt("B")
    down = fmt("D")

    lines: list[str] = []
    for row in up:
        lines.append(f"{pad}{row}")
    for i in range(size):
        lines.append(f"{left[i]}   {front[i]}   {right[i]}   {back[i]}")
    for row in down:
        lines.append(f"{pad}{row}")

    return "\n".join(lines)

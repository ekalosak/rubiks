from __future__ import annotations

from rubiks import Cube
from rubiks.renderer import render_ascii_net


def test_renderer_contains_all_faces() -> None:
    text = render_ascii_net(Cube())
    for face in ["U", "D", "F", "B", "R", "L"]:
        assert face in text


def test_renderer_changes_after_move() -> None:
    cube = Cube()
    before = render_ascii_net(cube)
    cube.apply_move("R")
    after = render_ascii_net(cube)
    assert before != after

"""Terminal REPL for playing with the Rubik's cube."""

from __future__ import annotations

from typing import TextIO

from .cube import Cube
from .renderer import render_ascii_net

HELP_TEXT = """Commands:
  show                 Render cube as ASCII net
  scramble [n]         Apply n random moves (default: 4)
  is_solved            Print whether the cube is solved
  <moves>              Apply move sequence, e.g. R U R' U'
  help                 Show this help
  quit / exit          Leave the REPL
"""


def _write_line(stream: TextIO, text: str = "") -> None:
    stream.write(f"{text}\n")


def run_repl(
    cube: Cube | None = None,
    *,
    in_stream: TextIO | None = None,
    out_stream: TextIO | None = None,
) -> int:
    cube = cube or Cube()
    out = out_stream
    if out is None:
        import sys

        out = sys.stdout

    _write_line(out, "Rubiks 2x2x2 REPL. Type 'help' for commands.")
    _write_line(out, render_ascii_net(cube))

    while True:
        if in_stream is None:
            try:
                line = input("rubiks> ")
            except EOFError:
                _write_line(out)
                return 0
        else:
            out.write("rubiks> ")
            raw = in_stream.readline()
            if raw == "":
                _write_line(out)
                return 0
            line = raw.strip()

        if not line:
            continue

        parts = line.split()
        command = parts[0].lower()

        if command in {"quit", "exit"}:
            _write_line(out, "Goodbye!")
            return 0

        if command == "help":
            _write_line(out, HELP_TEXT.rstrip())
            continue

        if command == "show":
            _write_line(out, render_ascii_net(cube))
            continue

        if command == "is_solved":
            _write_line(out, "yes" if cube.is_solved() else "no")
            continue

        if command == "scramble":
            n_moves = 4
            if len(parts) > 2:
                _write_line(out, "Usage: scramble [n_moves]")
                continue
            if len(parts) == 2:
                try:
                    n_moves = int(parts[1])
                except ValueError:
                    _write_line(out, "Invalid scramble count: must be an integer")
                    continue
            if n_moves < 0:
                _write_line(out, "Invalid scramble count: must be >= 0")
                continue
            moves = cube.scramble(n_moves=n_moves)
            _write_line(out, f"Scrambled with: {' '.join(moves) if moves else '(no moves)'}")
            continue

        try:
            cube.apply_moves(line)
        except ValueError as exc:
            _write_line(out, str(exc))
            _write_line(out, "Type 'help' to see supported commands and move notation.")
            continue
        _write_line(out, "Applied.")

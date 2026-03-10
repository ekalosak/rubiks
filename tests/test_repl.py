from __future__ import annotations

from io import StringIO

from rubiks.repl import run_repl


def _run_session(script: str) -> str:
    in_stream = StringIO(script)
    out_stream = StringIO()
    code = run_repl(in_stream=in_stream, out_stream=out_stream)
    assert code == 0
    return out_stream.getvalue()


def test_repl_help_and_quit() -> None:
    output = _run_session("help\nquit\n")
    assert "Commands:" in output
    assert "Goodbye!" in output


def test_repl_invalid_move_is_friendly() -> None:
    output = _run_session("X\nquit\n")
    assert "Invalid move" in output
    assert "Type 'help'" in output


def test_repl_scramble_and_solved_command() -> None:
    output = _run_session("is_solved\nscramble 2\nis_solved\nquit\n")
    assert "yes" in output
    assert "Scrambled with:" in output

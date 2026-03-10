"""Rubiks package public API."""

from .cube import Cube
from .repl import run_repl


def main() -> None:
    """CLI entrypoint for interactive play."""
    run_repl()


__all__ = ["Cube", "run_repl", "main"]

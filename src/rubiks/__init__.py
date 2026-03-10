"""Rubiks package public API."""

from .cube import Cube
from .gym_env import ENV_ID, RubiksCubeEnv, register_env
from .repl import run_repl

register_env()


def main() -> None:
    """CLI entrypoint for interactive play."""
    run_repl()


__all__ = ["Cube", "RubiksCubeEnv", "ENV_ID", "run_repl", "main"]

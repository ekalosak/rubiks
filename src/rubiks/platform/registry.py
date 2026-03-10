from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Generic, TypeVar

T = TypeVar("T")


@dataclass
class Registry(Generic[T]):
    _factories: dict[str, Callable[..., T]] = field(default_factory=dict)

    def register(self, name: str, factory: Callable[..., T]) -> None:
        key = name.strip().lower()
        if not key:
            raise ValueError("Registry name cannot be empty")
        if key in self._factories:
            raise ValueError(f"Component {name!r} is already registered")
        self._factories[key] = factory

    def create(self, name: str, **kwargs: object) -> T:
        key = name.strip().lower()
        if key not in self._factories:
            options = ", ".join(sorted(self._factories)) or "<none>"
            raise ValueError(f"Unknown component {name!r}. Available: {options}")
        return self._factories[key](**kwargs)

    def names(self) -> tuple[str, ...]:
        return tuple(sorted(self._factories.keys()))

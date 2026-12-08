# pylint: disable=missing-docstring,too-few-public-methods
from __future__ import annotations

from typing import Generic, TypeAlias, TypeVar

T = TypeVar("T")

MaybeWrapped: TypeAlias = "Wrapped[T] | T"


class Wrapped(Generic[T]):
    value: T

    def __init__(self, v: MaybeWrapped[T], /) -> None:  # <= triggers E1126
        self.value = v.value if isinstance(v, Wrapped) else v

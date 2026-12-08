# pylint: disable=missing-docstring
from __future__ import annotations

from typing import TypeAlias, TypeVar

T = TypeVar("T")

Alias1: TypeAlias = list[T]
Alias2: TypeAlias = "list[T]"

x1: Alias1[int]  # ok
x2: Alias2[int]  # <= triggers E1126 (invalid-sequence-index)

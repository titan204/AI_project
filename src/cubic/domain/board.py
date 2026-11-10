"""The 4x4x4 grid (M1). Holds data only - no rules, no search.
Representation (decided): flat list of 64 cells, index = x + 4*y + 16*z."""
from __future__ import annotations

from typing import Optional

from cubic.domain.types import BOARD_SIZE, Coordinate, PlayerId


class Board:
    """A 4x4x4 grid of cells, each empty or owned by a player."""

    def __init__(self) -> None:
        """Create an empty board."""
        self._cells: list[Optional[PlayerId]] = [None] * (BOARD_SIZE**3)

    def _index(self, coordinate: Coordinate) -> int:
        """Flat index of a coordinate; ValueError if any axis is outside 0..3."""
        for axis in (coordinate.x, coordinate.y, coordinate.z):
            if not 0 <= axis < BOARD_SIZE:
                raise ValueError(f"coordinate out of range: {coordinate}")
        return coordinate.x + BOARD_SIZE * coordinate.y + BOARD_SIZE**2 * coordinate.z

    def get(self, coordinate: Coordinate) -> Optional[PlayerId]:
        """Owner of the cell, or None if empty."""
        return self._cells[self._index(coordinate)]

    def place(self, coordinate: Coordinate, player: PlayerId) -> None:
        """Put a marker. ValueError if out of range or occupied."""
        index = self._index(coordinate)
        if self._cells[index] is not None:
            raise ValueError(f"cell already occupied: {coordinate}")
        self._cells[index] = player

    def remove(self, coordinate: Coordinate) -> None:
        """Clear the cell (make/unmake during search)."""
        self._cells[self._index(coordinate)] = None

    def copy(self) -> "Board":
        """Independent copy of this board."""
        new = Board()
        new._cells = list(self._cells)
        return new
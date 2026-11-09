"""The 4x4x4 grid (M1). Holds data only - no rules, no search.
Representation (decided): flat list of 64 cells, index = x + 4*y + 16*z."""
from __future__ import annotations

from typing import Optional

from cubic.domain.types import Coordinate, PlayerId


class Board:
    def __init__(self) -> None:
        raise NotImplementedError("Board.__init__: not implemented (team task)")

    def get(self, coordinate: Coordinate) -> Optional[PlayerId]:
        """Owner of the cell, or None if empty."""
        raise NotImplementedError("Board.get: not implemented (team task)")

    def place(self, coordinate: Coordinate, player: PlayerId) -> None:
        """Put a marker. ValueError if out of range or occupied."""
        raise NotImplementedError("Board.place: not implemented (team task)")

    def remove(self, coordinate: Coordinate) -> None:
        """Clear the cell (make/unmake during search)."""
        raise NotImplementedError("Board.remove: not implemented (team task)")

    def copy(self) -> "Board":
        """Independent copy of this board."""
        raise NotImplementedError("Board.copy: not implemented (team task)")

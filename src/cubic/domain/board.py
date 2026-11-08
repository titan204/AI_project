"""Board contract. The internal representation is an implementation choice
of the team (see OPEN_QUESTIONS.md Q2); consumers must only use this interface."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional

from cubic.domain.types import Coordinate, PlayerId


class Board(ABC):
    """State of the 4x4x4 grid. Holds data only - no rules, no search."""

    @abstractmethod
    def get(self, coordinate: Coordinate) -> Optional[PlayerId]:
        """Owner of the cell, or None if empty."""

    @abstractmethod
    def place(self, coordinate: Coordinate, player: PlayerId) -> None:
        """Put a marker on the cell."""

    @abstractmethod
    def remove(self, coordinate: Coordinate) -> None:
        """Clear the cell (supports make/unmake during search)."""

    @abstractmethod
    def copy(self) -> "Board":
        """Independent copy of this board."""

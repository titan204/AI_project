"""Move-ordering contract (improves pruning efficiency).
Whether/how to use it is a team decision - see OPEN_QUESTIONS.md Q5."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Sequence

from cubic.domain.board import Board
from cubic.domain.types import Move


class MoveOrderer(ABC):
    @abstractmethod
    def order(self, board: Board, moves: Sequence[Move]) -> list[Move]:
        """Return `moves` in the order they should be searched."""

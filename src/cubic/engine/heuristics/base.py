"""Heuristic contract. Concrete Cubic heuristics (spatial patterns,
open lines, threats...) are added as sibling modules implementing this."""
from __future__ import annotations

from abc import ABC, abstractmethod

from cubic.domain.board import Board
from cubic.domain.types import PlayerId


class HeuristicFunction(ABC):
    """Scores a position from the point of view of `perspective`.

    Score scale and win/loss sentinel values: see OPEN_QUESTIONS.md Q4.
    """

    @abstractmethod
    def evaluate(self, board: Board, perspective: PlayerId) -> float:
        """Higher is better for `perspective`."""

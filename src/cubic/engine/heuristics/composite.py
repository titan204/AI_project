"""Weighted sum of heuristics (M2)."""
from __future__ import annotations

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import PlayerId
from cubic.engine.scoring import HEURISTIC_LIMIT

class WeightedSumHeuristic:
    """Combines several heuristics into one weighted, clamped score."""
    def __init__(self, parts: list[tuple[object, float]]) -> None:
         """Store the (heuristic, weight) pairs to combine."""
         self._parts = list(parts)

    def evaluate(self, board: Board, perspective: PlayerId) -> float:
        """Return the clamped weighted sum of all parts' scores."""
        score = 0.0
        for heuristic, weight in self._parts:
            score += weight * heuristic.evaluate(board, perspective)
        return max(-HEURISTIC_LIMIT, min(HEURISTIC_LIMIT, score))

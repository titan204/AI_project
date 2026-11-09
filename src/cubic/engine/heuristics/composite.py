"""Weighted sum of heuristics (M2)."""
from __future__ import annotations

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import PlayerId


class WeightedSumHeuristic:
    def __init__(self, parts: list[tuple[object, float]]) -> None:
        raise NotImplementedError("WeightedSumHeuristic.__init__: not implemented (team task)")

    def evaluate(self, board: Board, perspective: PlayerId) -> float:
        raise NotImplementedError("WeightedSumHeuristic.evaluate: not implemented (team task)")

"""Cell-weight heuristic (M2)."""
from __future__ import annotations

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import PlayerId


class PositionalHeuristic:
    def __init__(self, rules: RulesEngine) -> None:
        raise NotImplementedError("PositionalHeuristic.__init__: not implemented (team task)")

    def evaluate(self, board: Board, perspective: PlayerId) -> float:
        raise NotImplementedError("PositionalHeuristic.evaluate: not implemented (team task)")

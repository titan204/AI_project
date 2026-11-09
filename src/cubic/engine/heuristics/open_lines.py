"""Open-line counting heuristic (M2)."""
from __future__ import annotations

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import PlayerId


class OpenLinesHeuristic:
    def __init__(self, rules: RulesEngine) -> None:
        raise NotImplementedError("OpenLinesHeuristic.__init__: not implemented (team task)")

    def evaluate(self, board: Board, perspective: PlayerId) -> float:
        raise NotImplementedError("OpenLinesHeuristic.evaluate: not implemented (team task)")

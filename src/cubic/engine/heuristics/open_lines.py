"""Open-line counting heuristic (M2)."""
from __future__ import annotations

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import PlayerId


class OpenLinesHeuristic:
    def __init__(self, rules: RulesEngine) -> None:
       self.rules = rules

    def evaluate(self, board: Board, perspective: PlayerId) -> float:
        opponent = self.rules.get_opponent(perspective)
        
        perspective_open_lines = self.rules.count_open_lines(board, perspective)
        opponent_open_lines = self.rules.count_open_lines(board, opponent)
        
        score = float(perspective_open_lines - opponent_open_lines)
        return score
"""Open-line counting heuristic (M2)."""
from __future__ import annotations

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.engine.scoring import HEURISTIC_LIMIT
from cubic.domain.types import PlayerId, opponent , Coordinate

_LINE_WEIGHTS = {1: 1.0, 2: 10.0, 3: 100.0}

class OpenLinesHeuristic:
    def __init__(self, rules: RulesEngine) -> None:
       self.rules = rules

    def _count_line(
        self, board: Board, line: tuple[Coordinate, ...], player: PlayerId
    ) -> float:
        """Weight a line by player's pieces; 0.0 if the line is dead."""
        rival = opponent(player)
        mine = 0
        for coord in line:
            cell = board.get(coord)
            if cell == rival:
                return 0.0
            if cell == player:
                mine += 1
        return _LINE_WEIGHTS.get(mine, 0.0)
    def evaluate(self, board: Board, perspective: PlayerId) -> float:
       rival = opponent(perspective)
       score = 0.0
       for line in self._rules.winning_lines():
            score += self._count_line(board, line, perspective)
            score -= self._count_line(board, line, rival)
       return max(-HEURISTIC_LIMIT, min(HEURISTIC_LIMIT, score))

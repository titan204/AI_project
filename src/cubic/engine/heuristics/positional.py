"""Cell-weight heuristic (M2)."""
from __future__ import annotations

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import PlayerId


class PositionalHeuristic:
    def __init__(self, rules: RulesEngine) -> None:
        """Weight each cell by the number of winning lines through it."""
        counts = {}
        cells = {}
        for line in rules.winning_lines():
            for coord in line:
                key = (coord.x, coord.y, coord.z)
                counts[key] = counts.get(key, 0) + 1
                cells[key] = coord
        self._weights = [(cells[key], float(n)) for key, n in counts.items()]


    def evaluate(self, board: Board, perspective: PlayerId) -> float:
        """Return the positional score from the perspective's view."""
        score = 0.0
        for coord, weight in self._weights:
            cell = board.get(coord)
            if cell == perspective:
                score += weight
            elif cell:
                score -= weight
        return score
"""Open-line counting heuristic (M2)."""
from __future__ import annotations

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import PlayerId
from cubic.engine.scoring import HEURISTIC_LIMIT

class OpenLinesHeuristic:
    def __init__(self, rules: RulesEngine) -> None:
       self.rules = rules

    def _count_line(self, board: Board, line: tuple, perspective: PlayerId) -> float:
        """حساب وزن الخط بناءً على عدد القطع: {1: 1, 2: 10, 3: 100}، والخط الميت = 0."""
        opponent = self.rules.get_opponent(perspective)
        my_count = 0
        opponent_count = 0
        
        for coord in line:
            cell_value = board.get(coord)
            if cell_value == perspective:
                my_count += 1
            elif cell_value == opponent:
                opponent_count += 1
                
        if opponent_count > 0:
            return 0.0
            
        weights = {1: 1.0, 2: 10.0, 3: 100.0, 4: 1000.0}
        return weights.get(my_count, 0.0)
    def evaluate(self, board: Board, perspective: PlayerId) -> float:
        opponent = self.rules.get_opponent(perspective)
        
        perspective_open_lines = self.rules.count_open_lines(board, perspective)
        opponent_open_lines = self.rules.count_open_lines(board, opponent)
        
        score = float(perspective_open_lines - opponent_open_lines)
        
        # تطبيق الـ clamp عند HEURISTIC_LIMIT

        if score > HEURISTIC_LIMIT:
            return HEURISTIC_LIMIT
        if score < -HEURISTIC_LIMIT:
            return -HEURISTIC_LIMIT
        return score
"""Move ordering (M2). Every class has order(board, moves) -> list[Move]."""
from __future__ import annotations

from typing import Sequence

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import Move


class CenterFirstOrderer:
    
    def __init__(self, rules: RulesEngine) -> None:
        """Weight each cell by the number of winning lines through it."""
        self._weights = {}
        for line in rules.winning_lines():
            for coord in line:
                key = (coord.x, coord.y, coord.z)
                self._weights[key] = self._weights.get(key, 0) + 1



    def order(self, board: Board, moves: Sequence[Move]) -> list[Move]:
         """Return the moves sorted by cell weight, ties keep their input order."""
         return sorted(
            moves,
            key=lambda move: -self._weights.get(
                (move.coordinate.x, move.coordinate.y, move.coordinate.z), 0
            ),
        )


class HeuristicOrderer:
   

    def __init__(self, heuristic: object) -> None:
        """Store the heuristic used to score each resulting position."""
        self._heuristic = heuristic
    def order(self, board: Board, moves: Sequence[Move]) -> list[Move]:
      """Return the moves sorted by resulting score, best first, board unchanged."""
      scores = []
      for move in moves:
            board.place(move.coordinate, move.player)
            try:
                scores.append(self._heuristic.evaluate(board, move.player))
            finally:
                board.remove(move.coordinate)
      ranked = sorted(range(len(moves)), key=lambda i: -scores[i])
      return [moves[i] for i in ranked]
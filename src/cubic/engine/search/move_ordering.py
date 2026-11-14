"""Move ordering (M2). Every class has order(board, moves) -> list[Move]."""
from __future__ import annotations

from typing import Sequence

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import Move


class CenterFirstOrderer:
    
    def __init__(self, rules: RulesEngine) -> None:
            raise NotImplementedError("CenterFirstOrderer.__init__: not implemented (team task)")



    def order(self, board: Board, moves: Sequence[Move]) -> list[Move]:
        raise NotImplementedError("CenterFirstOrderer.order: not implemented (team task)")




class HeuristicOrderer:
   

    def __init__(self, heuristic: object) -> None:
         raise NotImplementedError("HeuristicOrderer.__init__: not implemented (team task)")
    
    def order(self, board: Board, moves: Sequence[Move]) -> list[Move]:
       raise NotImplementedError("HeuristicOrderer.order: not implemented (team task)")
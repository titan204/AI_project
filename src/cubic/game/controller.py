"""Game session orchestration (M4)."""
from __future__ import annotations

from typing import Callable

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import GameStatus, Move, PlayerId
from cubic.engine.search.models import SearchResult


class IllegalMoveError(ValueError):
    """Agent returned a move that is not legal now."""


class GameController:
    def __init__(
        self,
        board: Board,
        rules: RulesEngine,
        agents: dict[PlayerId, object],
        on_move: Callable[[Move, SearchResult | None], None] | None = None,
    ) -> None:
        self._board = board
        self._rules = rules
        self._agents = agents
        self._on_move = on_move
        self._current = PlayerId.FIRST

    @property
    def board(self) -> Board:
        return self._board

    @property
    def current_player(self) -> PlayerId:
        return self._current

    def play_turn(self) -> GameStatus:
        raise NotImplementedError("play_turn: not implemented (team task)")

    def reset(self) -> None:
        raise NotImplementedError("reset: not implemented (team task)")

"""Game session orchestration (M4)."""
from __future__ import annotations

from typing import Callable

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import BOARD_SIZE, Coordinate, GameStatus, Move, PlayerId, opponent
from cubic.engine.search.models import SearchResult


class IllegalMoveError(ValueError):
    """Agent returned a move that is not legal now."""


class GameController:
    """Runs one game: asks agents for moves, validates and applies them."""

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
        """The board being played on."""
        return self._board

    @property
    def current_player(self) -> PlayerId:
        """The player whose turn it is."""
        return self._current

    def play_turn(self) -> GameStatus:
        """Play one turn and return the resulting status; IllegalMoveError on a bad move."""
        status = self._rules.status(self._board)
        if status is not GameStatus.IN_PROGRESS:
            return status
        player = self._current
        agent = self._agents[player]
        move = agent.choose_move(self._board, player)  # type: ignore[attr-defined]
        if move.player is not player or not self._rules.is_legal(self._board, move):
            raise IllegalMoveError(f"illegal move for {player}: {move}")
        self._board.place(move.coordinate, move.player)
        if self._on_move is not None:
            self._on_move(move, getattr(agent, "last_result", None))
        self._current = opponent(player)
        return self._rules.status(self._board)

    def reset(self) -> None:
        """Clear the board and give the first turn back to FIRST."""
        for z in range(BOARD_SIZE):
            for y in range(BOARD_SIZE):
                for x in range(BOARD_SIZE):
                    self._board.remove(Coordinate(x, y, z))
        self._current = PlayerId.FIRST

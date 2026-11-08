"""Game session orchestration. TO BE IMPLEMENTED by the game-flow team."""
from __future__ import annotations

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import GameStatus, PlayerId
from cubic.game.agents import PlayerAgent


class GameController:
    """Owns one game: board, rules, agents, whose turn it is."""

    def __init__(
        self,
        board: Board,
        rules: RulesEngine,
        agents: dict[PlayerId, PlayerAgent],
    ) -> None:
        self._board = board
        self._rules = rules
        self._agents = agents

    def play_turn(self) -> GameStatus:
        raise NotImplementedError("play_turn: not implemented (team task)")

    def reset(self) -> None:
        raise NotImplementedError("reset: not implemented (team task)")

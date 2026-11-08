"""Participants of a game. The controller treats humans and AI uniformly."""
from __future__ import annotations

from abc import ABC, abstractmethod

from cubic.domain.board import Board
from cubic.domain.types import Move, PlayerId
from cubic.engine.search.base import SearchAlgorithm
from cubic.engine.search.models import SearchConfig, SearchResult


class PlayerAgent(ABC):
    @abstractmethod
    def choose_move(self, board: Board, player: PlayerId) -> Move:
        """Produce the next move for `player`."""


class HumanAgent(PlayerAgent):
    """Obtains its move from the UI layer through an injected callback/port."""

    def choose_move(self, board: Board, player: PlayerId) -> Move:
        raise NotImplementedError("HumanAgent: not implemented (team task)")


class AIAgent(PlayerAgent):
    """Delegates to an injected SearchAlgorithm."""

    def __init__(self, search: SearchAlgorithm, config: SearchConfig) -> None:
        self._search = search
        self._config = config
        self.last_result: SearchResult | None = None

    def choose_move(self, board: Board, player: PlayerId) -> Move:
        raise NotImplementedError("AIAgent: not implemented (team task)")

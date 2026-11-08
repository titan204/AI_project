"""Search contract shared by Minimax and Alpha-Beta."""
from __future__ import annotations

from abc import ABC, abstractmethod

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import PlayerId
from cubic.engine.heuristics.base import HeuristicFunction
from cubic.engine.search.models import SearchConfig, SearchResult


class SearchAlgorithm(ABC):
    """Chooses a move. Collaborators are injected, never constructed here."""

    def __init__(self, rules: RulesEngine, heuristic: HeuristicFunction) -> None:
        self._rules = rules
        self._heuristic = heuristic

    @abstractmethod
    def find_best_move(
        self, board: Board, player: PlayerId, config: SearchConfig
    ) -> SearchResult:
        """Return the best move for `player` within `config` limits."""

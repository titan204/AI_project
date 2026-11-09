"""Plain Minimax, no pruning (M3)."""
from __future__ import annotations

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import Move, PlayerId, opponent
from cubic.engine.search.common import SearchContext, run_iterative_deepening, terminal_score
from cubic.engine.search.models import SearchConfig, SearchResult


class MinimaxSearch:
    """Minimax search without pruning."""

    def __init__(self, rules: RulesEngine, heuristic: object) -> None:
        """`heuristic`: any object with evaluate(board, perspective)."""
        self._rules = rules
        self._heuristic = heuristic

    def find_best_move(
        self, board: Board, player: PlayerId, config: SearchConfig
    ) -> SearchResult:
        """Return the best move for player within config limits."""
        return run_iterative_deepening(
            self._search_root,
            self._rules,
            board,
            player,
            config,
        )

    def _search_root(
        self,
        board: Board,
        player: PlayerId,
        depth: int,
        ctx: SearchContext,
    ) -> tuple[float, list[Move]]:
        """Entry point called by iterative deepening for one depth."""
        score, pv = self._minimax(board, player, player, depth, ctx)
        return score, pv

    def _minimax(
        self,
        board: Board,
        current_player: PlayerId,
        perspective: PlayerId,
        depth: int,
        ctx: SearchContext,
    ) -> tuple[float, list[Move]]:
        """Recursive minimax returning (score, principal_variation).

        current_player: whose turn it is now.
        perspective: the root maximising player (score viewpoint).
        depth: remaining depth to search.
        """
        ctx.tick()

        # Check terminal
        ts = terminal_score(self._rules, board, perspective, depth)
        if ts is not None:
            return ts, []

        # Leaf — use heuristic
        if depth == 0:
            score = self._heuristic.evaluate(board, perspective)  # type: ignore[union-attr]
            return score, []

        moves = self._rules.legal_moves(board, current_player)
        if not moves:
            # No legal moves but game not terminal — treat as draw
            return 0.0, []

        is_maximising = current_player is perspective
        best_score = float("-inf") if is_maximising else float("inf")
        best_pv: list[Move] = []

        for move in moves:
            board.place(move.coordinate, move.player)
            try:
                score, child_pv = self._minimax(
                    board,
                    opponent(current_player),
                    perspective,
                    depth - 1,
                    ctx,
                )
            finally:
                board.remove(move.coordinate)

            if is_maximising:
                if score > best_score:
                    best_score = score
                    best_pv = [move] + child_pv
            else:
                if score < best_score:
                    best_score = score
                    best_pv = [move] + child_pv

        return best_score, best_pv

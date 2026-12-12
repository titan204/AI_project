"""Minimax with Alpha-Beta pruning; `orderer`: any object with order(board, moves) (M3)."""
from __future__ import annotations

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import Move, PlayerId, opponent
from cubic.engine.search.common import SearchContext, run_iterative_deepening, terminal_score
from cubic.engine.search.models import SearchConfig, SearchResult


class AlphaBetaSearch:
    """Minimax search with alpha-beta pruning and optional move ordering."""

    def __init__(
        self,
        rules: RulesEngine,
        heuristic: object,
        orderer: object | None = None,
    ) -> None:
        """`heuristic`: any object with evaluate(board, perspective)."""
        self._rules = rules
        self._heuristic = heuristic
        self._orderer = orderer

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
        score, pv = self._alpha_beta(
            board, player, player, depth,
            float("-inf"), float("inf"), ctx,
        )
        return score, pv

    def _alpha_beta(
        self,
        board: Board,
        current_player: PlayerId,
        perspective: PlayerId,
        depth: int,
        alpha: float,
        beta: float,
        ctx: SearchContext,
    ) -> tuple[float, list[Move]]:
        """Recursive alpha-beta returning (score, principal_variation).

        current_player: whose turn it is now.
        perspective: the root maximising player (score viewpoint).
        depth: remaining depth.
        alpha, beta: pruning window from perspective's viewpoint.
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
            return 0.0, []

        # Optional move ordering
        if self._orderer is not None:
            moves = self._orderer.order(board, moves)  # type: ignore[union-attr]

        is_maximising = current_player is perspective

        best_score = float("-inf") if is_maximising else float("inf")
        best_pv: list[Move] = []

        for i, move in enumerate(moves):
            board.place(move.coordinate, move.player)
            try:
                score, child_pv = self._alpha_beta(
                    board,
                    opponent(current_player),
                    perspective,
                    depth - 1,
                    alpha,
                    beta,
                    ctx,
                )
            finally:
                board.remove(move.coordinate)

            if is_maximising:
                if score > best_score:
                    best_score = score
                    best_pv = [move] + child_pv
                if best_score > alpha:
                    alpha = best_score
                if alpha >= beta:
                    # Beta cutoff — count remaining moves as pruned
                    ctx.count_pruned(len(moves) - i - 1)
                    ctx.count_cutoff()
                    break
            else:
                if score < best_score:
                    best_score = score
                    best_pv = [move] + child_pv
                if best_score < beta:
                    beta = best_score
                if beta <= alpha:
                    # Alpha cutoff — count remaining moves as pruned
                    ctx.count_pruned(len(moves) - i - 1)
                    ctx.count_cutoff()
                    break

        return best_score, best_pv

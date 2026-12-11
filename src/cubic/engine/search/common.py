"""Shared search utilities for Minimax and Alpha-Beta (M3)."""
from __future__ import annotations

import time
from typing import Callable, Optional

from cubic.domain.board import Board
from cubic.domain.types import Coordinate, GameStatus, Move, PlayerId
from cubic.engine.scoring import WIN_SCORE
from cubic.engine.search.models import SearchConfig, SearchResult, SearchStatistics


class SearchTimeout(Exception):
    """Search time has expired."""


class SearchContext:
    """Tracks timing and statistics during a search."""

    _CHECK_INTERVAL: int = 256

    def __init__(self, deadline: Optional[float] = None) -> None:
        """Create a context with an optional absolute deadline (perf_counter)."""
        self.nodes_visited: int = 0
        self.nodes_pruned: int = 0
        self.cutoffs: int = 0
        self._deadline: Optional[float] = deadline
        self._start: float = time.perf_counter()

    def tick(self) -> None:
        """Increment node count; check deadline roughly every 256 nodes."""
        self.nodes_visited += 1
        if (
            self._deadline is not None
            and (self.nodes_visited & (self._CHECK_INTERVAL - 1)) == 0
            and time.perf_counter() >= self._deadline
        ):
            raise SearchTimeout

    def count_pruned(self, count: int) -> None:
        """Add the number of skipped moves from a cutoff."""
        if count > 0:
            self.nodes_pruned += count

    def count_cutoff(self) -> None:
        self.cutoffs += 1

    def to_statistics(self, depth_reached: int) -> SearchStatistics:
        """Build the statistics snapshot expected by SearchResult."""
        return SearchStatistics(
            nodes_visited=self.nodes_visited,
            nodes_pruned=self.nodes_pruned,
            elapsed_seconds=time.perf_counter() - self._start,
            depth_reached=depth_reached,
            cutoffs=self.cutoffs,
        )


def terminal_score(
    rules: object,
    board: Board,
    player: PlayerId,
    depth_left: int,
) -> Optional[float]:
    """Score a terminal position, or return None if in progress.

    player is the perspective (maximising) side.
    Win  = +WIN_SCORE + depth_left
    Loss = -(WIN_SCORE + depth_left)
    Draw = 0.0
    """
    status = rules.status(board)  # type: ignore[union-attr]
    if status is GameStatus.IN_PROGRESS:
        return None
    if status is GameStatus.DRAW:
        return 0.0
    winner = rules.winner(board)  # type: ignore[union-attr]
    if winner is player:
        return WIN_SCORE + depth_left
    return -(WIN_SCORE + depth_left)


def run_iterative_deepening(
    search_fn: Callable[[Board, PlayerId, int, SearchContext], tuple[float, list[Move]]],
    rules: object,
    board: Board,
    player: PlayerId,
    config: SearchConfig,
) -> SearchResult:
    """Run iterative deepening from depth 1 to config.max_depth.

    search_fn(work_board, player, depth, ctx) -> (score, pv).
    The function must operate on the supplied board (already a copy).
    """
    deadline: Optional[float] = None
    if config.time_limit_seconds is not None:
        deadline = time.perf_counter() + config.time_limit_seconds

    work_board = board.copy()

    # Legal fallback — guaranteed when legal moves exist
    legal = rules.legal_moves(work_board, player)  # type: ignore[union-attr]
    if not legal:
        # Terminal: no legal moves. Return a dummy result.
        ctx = SearchContext(deadline)
        ts = terminal_score(rules, work_board, player, 0)
        score = ts if ts is not None else 0.0
        dummy_move = Move(player, Coordinate(0, 0, 0))
        return SearchResult(
            best_move=dummy_move,
            score=score,
            statistics=ctx.to_statistics(0),
            principal_variation=[],
        )

    fallback_move = legal[0]
    best_result: Optional[SearchResult] = None

    for depth in range(1, config.max_depth + 1):
        ctx = SearchContext(deadline)
        try:
            score, pv = search_fn(work_board, player, depth, ctx)
            move = pv[0] if pv else fallback_move
            best_result = SearchResult(
                best_move=move,
                score=score,
                statistics=ctx.to_statistics(depth),
                principal_variation=list(pv),
            )
        except SearchTimeout:
            if best_result is None:
                # Timeout during depth 1 — return fallback
                best_result = SearchResult(
                    best_move=fallback_move,
                    score=0.0,
                    statistics=ctx.to_statistics(0),
                    principal_variation=[],
                )
            break

    assert best_result is not None
    return best_result

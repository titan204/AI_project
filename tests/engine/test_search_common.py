"""Tests for engine/search/common.py (M3)."""
from __future__ import annotations

import time
from typing import Optional
from unittest.mock import patch

import pytest

from cubic.domain.types import Coordinate, GameStatus, Move, PlayerId, opponent
from cubic.engine.scoring import WIN_SCORE
from cubic.engine.search.common import (
    SearchContext,
    SearchTimeout,
    run_iterative_deepening,
    terminal_score,
)
from cubic.engine.search.models import SearchConfig, SearchResult, SearchStatistics


# ---------------------------------------------------------------------------
# Stubs — M1 (Board, RulesEngine) not yet implemented
# ---------------------------------------------------------------------------

class _StubBoard:
    """Minimal Board stub for testing search utilities."""

    def __init__(self) -> None:
        self._cells: dict[tuple[int, int, int], PlayerId] = {}

    def get(self, coord: Coordinate) -> Optional[PlayerId]:
        return self._cells.get((coord.x, coord.y, coord.z))

    def place(self, coord: Coordinate, player: PlayerId) -> None:
        key = (coord.x, coord.y, coord.z)
        if key in self._cells:
            raise ValueError("occupied")
        self._cells[key] = player

    def remove(self, coord: Coordinate) -> None:
        key = (coord.x, coord.y, coord.z)
        self._cells.pop(key, None)

    def copy(self) -> _StubBoard:
        b = _StubBoard()
        b._cells = dict(self._cells)
        return b


class _StubRules:
    """Minimal RulesEngine stub configurable for testing."""

    def __init__(
        self,
        status_val: GameStatus = GameStatus.IN_PROGRESS,
        winner_val: Optional[PlayerId] = None,
        legal: Optional[list[Move]] = None,
    ) -> None:
        self._status = status_val
        self._winner = winner_val
        self._legal = legal if legal is not None else []

    def status(self, board: object) -> GameStatus:
        return self._status

    def winner(self, board: object) -> Optional[PlayerId]:
        return self._winner

    def legal_moves(self, board: object, player: PlayerId) -> list[Move]:
        return list(self._legal)


class ZeroHeuristic:
    """Heuristic stub returning 0.0 for any position."""

    def evaluate(self, board: object, perspective: PlayerId) -> float:
        return 0.0


# ===================================================================
# SearchTimeout
# ===================================================================

class TestSearchTimeout:
    def test_is_exception(self) -> None:
        assert issubclass(SearchTimeout, Exception)

    def test_can_be_raised_and_caught(self) -> None:
        with pytest.raises(SearchTimeout):
            raise SearchTimeout


# ===================================================================
# SearchContext
# ===================================================================

class TestSearchContext:
    def test_initial_counters(self) -> None:
        ctx = SearchContext()
        assert ctx.nodes_visited == 0
        assert ctx.nodes_pruned == 0

    def test_tick_increments_nodes(self) -> None:
        ctx = SearchContext()
        for _ in range(10):
            ctx.tick()
        assert ctx.nodes_visited == 10

    def test_tick_no_deadline_no_timeout(self) -> None:
        ctx = SearchContext(deadline=None)
        for _ in range(1000):
            ctx.tick()
        assert ctx.nodes_visited == 1000

    def test_tick_raises_timeout_after_deadline(self) -> None:
        # Deadline already passed
        ctx = SearchContext(deadline=time.perf_counter() - 1.0)
        with pytest.raises(SearchTimeout):
            for _ in range(300):
                ctx.tick()

    def test_tick_checks_every_256_nodes(self) -> None:
        """Deadline expired but not checked until node 256."""
        ctx = SearchContext(deadline=time.perf_counter() - 1.0)
        # First 255 ticks should NOT raise
        for _ in range(255):
            ctx.tick()
        assert ctx.nodes_visited == 255
        # 256th tick should raise
        with pytest.raises(SearchTimeout):
            ctx.tick()

    def test_count_pruned_positive(self) -> None:
        ctx = SearchContext()
        ctx.count_pruned(5)
        assert ctx.nodes_pruned == 5
        ctx.count_pruned(3)
        assert ctx.nodes_pruned == 8

    def test_count_pruned_zero_ignored(self) -> None:
        ctx = SearchContext()
        ctx.count_pruned(0)
        assert ctx.nodes_pruned == 0

    def test_count_pruned_negative_ignored(self) -> None:
        ctx = SearchContext()
        ctx.count_pruned(-2)
        assert ctx.nodes_pruned == 0

    def test_to_statistics_type(self) -> None:
        ctx = SearchContext()
        ctx.tick()
        stats = ctx.to_statistics(depth_reached=3)
        assert isinstance(stats, SearchStatistics)

    def test_to_statistics_values(self) -> None:
        ctx = SearchContext()
        for _ in range(42):
            ctx.tick()
        ctx.count_pruned(7)
        stats = ctx.to_statistics(depth_reached=2)
        assert stats.nodes_visited == 42
        assert stats.nodes_pruned == 7
        assert stats.depth_reached == 2
        assert stats.elapsed_seconds >= 0.0


# ===================================================================
# terminal_score
# ===================================================================

class TestTerminalScore:
    def test_in_progress_returns_none(self) -> None:
        rules = _StubRules(GameStatus.IN_PROGRESS)
        board = _StubBoard()
        assert terminal_score(rules, board, PlayerId.FIRST, 5) is None

    def test_draw_returns_zero(self) -> None:
        rules = _StubRules(GameStatus.DRAW)
        board = _StubBoard()
        assert terminal_score(rules, board, PlayerId.FIRST, 5) == 0.0

    def test_win_returns_positive(self) -> None:
        rules = _StubRules(GameStatus.WON, winner_val=PlayerId.FIRST)
        board = _StubBoard()
        score = terminal_score(rules, board, PlayerId.FIRST, 3)
        assert score == WIN_SCORE + 3

    def test_loss_returns_negative(self) -> None:
        rules = _StubRules(GameStatus.WON, winner_val=PlayerId.SECOND)
        board = _StubBoard()
        score = terminal_score(rules, board, PlayerId.FIRST, 3)
        assert score == -(WIN_SCORE + 3)

    def test_depth_left_affects_score(self) -> None:
        rules = _StubRules(GameStatus.WON, winner_val=PlayerId.FIRST)
        board = _StubBoard()
        s1 = terminal_score(rules, board, PlayerId.FIRST, 5)
        s2 = terminal_score(rules, board, PlayerId.FIRST, 2)
        assert s1 is not None and s2 is not None
        assert s1 > s2  # deeper remaining depth = better

    def test_perspective_symmetry(self) -> None:
        """Win for FIRST viewed from SECOND is a loss."""
        rules = _StubRules(GameStatus.WON, winner_val=PlayerId.FIRST)
        board = _StubBoard()
        assert terminal_score(rules, board, PlayerId.SECOND, 1) == -(WIN_SCORE + 1)


# ===================================================================
# run_iterative_deepening
# ===================================================================

class TestRunIterativeDeepening:
    @staticmethod
    def _make_search_fn(
        result_by_depth: dict[int, tuple[float, list[Move]]],
    ):
        """Return a search_fn that returns predetermined results per depth."""

        def search_fn(
            board: object,
            player: PlayerId,
            depth: int,
            ctx: SearchContext,
        ) -> tuple[float, list[Move]]:
            ctx.tick()
            return result_by_depth[depth]

        return search_fn

    def test_depth_progression(self) -> None:
        """Should search depth 1, then 2, up to max_depth."""
        depths_searched: list[int] = []
        m = Move(PlayerId.FIRST, Coordinate(0, 0, 0))

        def fn(board, player, depth, ctx):
            ctx.tick()
            depths_searched.append(depth)
            return 0.0, [m]

        rules = _StubRules(
            GameStatus.IN_PROGRESS,
            legal=[m],
        )
        board = _StubBoard()
        config = SearchConfig(max_depth=4, time_limit_seconds=None)
        run_iterative_deepening(fn, rules, board, player=PlayerId.FIRST, config=config)
        assert depths_searched == [1, 2, 3, 4]

    def test_returns_last_completed_depth(self) -> None:
        m1 = Move(PlayerId.FIRST, Coordinate(0, 0, 0))
        m2 = Move(PlayerId.FIRST, Coordinate(1, 0, 0))

        call_count = 0

        def fn(board, player, depth, ctx):
            nonlocal call_count
            call_count += 1
            ctx.tick()
            if depth == 3:
                raise SearchTimeout
            if depth == 1:
                return 1.0, [m1]
            return 2.0, [m2]

        rules = _StubRules(GameStatus.IN_PROGRESS, legal=[m1, m2])
        board = _StubBoard()
        config = SearchConfig(max_depth=5, time_limit_seconds=None)
        result = run_iterative_deepening(fn, rules, board, PlayerId.FIRST, config)
        assert result.best_move == m2
        assert result.score == 2.0
        assert result.statistics.depth_reached == 2

    def test_fallback_on_depth1_timeout(self) -> None:
        m = Move(PlayerId.FIRST, Coordinate(1, 1, 1))

        def fn(board, player, depth, ctx):
            raise SearchTimeout

        rules = _StubRules(GameStatus.IN_PROGRESS, legal=[m])
        board = _StubBoard()
        config = SearchConfig(max_depth=3, time_limit_seconds=None)
        result = run_iterative_deepening(fn, rules, board, PlayerId.FIRST, config)
        # Must return a legal move
        assert result.best_move == m

    def test_terminal_position_no_legal_moves(self) -> None:
        rules = _StubRules(GameStatus.DRAW, legal=[])
        board = _StubBoard()
        config = SearchConfig(max_depth=3, time_limit_seconds=None)
        result = run_iterative_deepening(
            lambda *a: (0.0, []),
            rules, board, PlayerId.FIRST, config,
        )
        assert result.score == 0.0

    def test_board_copy_is_used(self) -> None:
        """Ensure the original board is not the one passed to search_fn."""
        m = Move(PlayerId.FIRST, Coordinate(0, 0, 0))
        original_board = _StubBoard()
        boards_seen: list[object] = []

        def fn(board, player, depth, ctx):
            ctx.tick()
            boards_seen.append(board)
            return 0.0, [m]

        rules = _StubRules(GameStatus.IN_PROGRESS, legal=[m])
        config = SearchConfig(max_depth=1, time_limit_seconds=None)
        run_iterative_deepening(fn, rules, original_board, PlayerId.FIRST, config)
        assert len(boards_seen) == 1
        assert boards_seen[0] is not original_board

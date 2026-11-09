"""Tests for engine/search/alpha_beta.py (M3)."""
from __future__ import annotations

import time
from typing import Optional, Sequence

import pytest

from cubic.domain.types import Coordinate, GameStatus, Move, PlayerId, opponent
from cubic.engine.scoring import WIN_SCORE
from cubic.engine.search.alpha_beta import AlphaBetaSearch
from cubic.engine.search.minimax import MinimaxSearch
from cubic.engine.search.models import SearchConfig, SearchResult, SearchStatistics


# ---------------------------------------------------------------------------
# Stubs — same as test_minimax (M1/M2 not yet implemented)
# ---------------------------------------------------------------------------

class _StubBoard:
    """Minimal Board stub for search tests."""

    def __init__(self) -> None:
        self._cells: dict[tuple[int, int, int], PlayerId] = {}
        self.copy_count: int = 0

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
        b.copy_count = 0
        self.copy_count += 1
        return b

    def _occupied(self) -> set[tuple[int, int, int]]:
        return set(self._cells.keys())

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, _StubBoard):
            return NotImplemented
        return self._cells == other._cells


_ALL_COORDS_4x4x4 = [
    (x, y, z) for z in range(4) for y in range(4) for x in range(4)
]


def _build_win_lines() -> list[tuple[tuple[int, int, int], ...]]:
    """Generate all 76 winning lines for 4x4x4 Cubic."""
    lines: list[tuple[tuple[int, int, int], ...]] = []
    rng = range(4)
    for z in rng:
        for y in rng:
            lines.append(tuple((x, y, z) for x in rng))
    for z in rng:
        for x in rng:
            lines.append(tuple((x, y, z) for y in rng))
    for y in rng:
        for x in rng:
            lines.append(tuple((x, y, z) for z in rng))
    for z in rng:
        lines.append(tuple((i, i, z) for i in rng))
        lines.append(tuple((3 - i, i, z) for i in rng))
    for y in rng:
        lines.append(tuple((i, y, i) for i in rng))
        lines.append(tuple((3 - i, y, i) for i in rng))
    for x in rng:
        lines.append(tuple((x, i, i) for i in rng))
        lines.append(tuple((x, 3 - i, i) for i in rng))
    lines.append(tuple((i, i, i) for i in rng))
    lines.append(tuple((3 - i, i, i) for i in rng))
    lines.append(tuple((i, 3 - i, i) for i in rng))
    lines.append(tuple((3 - i, 3 - i, i) for i in rng))
    return lines


_WIN_LINES = _build_win_lines()
assert len(_WIN_LINES) == 76


class _SmartRules:
    """Rules stub that actually checks wins and legal moves on _StubBoard."""

    def legal_moves(self, board: _StubBoard, player: PlayerId) -> list[Move]:
        if self.status(board) is not GameStatus.IN_PROGRESS:
            return []
        return [
            Move(player, Coordinate(*xyz))
            for xyz in _ALL_COORDS_4x4x4
            if board.get(Coordinate(*xyz)) is None
        ]

    def status(self, board: _StubBoard) -> GameStatus:
        if self.winner(board) is not None:
            return GameStatus.WON
        if all(board.get(Coordinate(*xyz)) is not None for xyz in _ALL_COORDS_4x4x4):
            return GameStatus.DRAW
        return GameStatus.IN_PROGRESS

    def winner(self, board: _StubBoard) -> Optional[PlayerId]:
        for line in _WIN_LINES:
            cells = [board.get(Coordinate(*c)) for c in line]
            if cells[0] is not None and all(c is cells[0] for c in cells):
                return cells[0]
        return None


class ZeroHeuristic:
    """Heuristic stub returning 0.0."""

    def evaluate(self, board: object, perspective: PlayerId) -> float:
        return 0.0


class _SimpleHeuristic:
    """Counts own pieces minus opponent pieces."""

    def evaluate(self, board: _StubBoard, perspective: PlayerId) -> float:
        own = sum(
            1 for xyz in _ALL_COORDS_4x4x4
            if board.get(Coordinate(*xyz)) is perspective
        )
        opp = sum(
            1 for xyz in _ALL_COORDS_4x4x4
            if board.get(Coordinate(*xyz)) is opponent(perspective)
        )
        return float(own - opp)


class _ReverseOrderer:
    """Orderer stub that reverses the move list (deterministic)."""

    def order(self, board: object, moves: Sequence[Move]) -> list[Move]:
        return list(reversed(moves))


class _IdentityOrderer:
    """Orderer stub that returns moves unchanged."""

    def order(self, board: object, moves: Sequence[Move]) -> list[Move]:
        return list(moves)


def _make_board(first=(), second=()) -> _StubBoard:
    b = _StubBoard()
    for xyz in first:
        b.place(Coordinate(*xyz), PlayerId.FIRST)
    for xyz in second:
        b.place(Coordinate(*xyz), PlayerId.SECOND)
    return b


# ===================================================================
# Tests
# ===================================================================

class TestAlphaBetaInit:
    def test_constructor_without_orderer(self) -> None:
        rules = _SmartRules()
        h = ZeroHeuristic()
        search = AlphaBetaSearch(rules, h)
        assert search._rules is rules
        assert search._heuristic is h
        assert search._orderer is None

    def test_constructor_with_orderer(self) -> None:
        rules = _SmartRules()
        h = ZeroHeuristic()
        orderer = _ReverseOrderer()
        search = AlphaBetaSearch(rules, h, orderer)
        assert search._orderer is orderer


class TestAlphaBetaBasic:
    def test_returns_search_result(self) -> None:
        board = _make_board()
        rules = _SmartRules()
        search = AlphaBetaSearch(rules, ZeroHeuristic())
        config = SearchConfig(max_depth=1, time_limit_seconds=None)
        result = search.find_best_move(board, PlayerId.FIRST, config)
        assert isinstance(result, SearchResult)

    def test_returns_legal_move(self) -> None:
        board = _make_board()
        rules = _SmartRules()
        search = AlphaBetaSearch(rules, ZeroHeuristic())
        config = SearchConfig(max_depth=1, time_limit_seconds=None)
        result = search.find_best_move(board, PlayerId.FIRST, config)
        assert result.best_move.player is PlayerId.FIRST


class TestAlphaBetaWin:
    def test_finds_immediate_win(self) -> None:
        board = _make_board(
            first=[(0, 0, 0), (1, 0, 0), (2, 0, 0)],
            second=[(0, 1, 0), (1, 1, 0), (2, 1, 0)],
        )
        rules = _SmartRules()
        search = AlphaBetaSearch(rules, ZeroHeuristic())
        config = SearchConfig(max_depth=2, time_limit_seconds=None)
        result = search.find_best_move(board, PlayerId.FIRST, config)
        assert result.best_move.coordinate == Coordinate(3, 0, 0)
        assert result.score > WIN_SCORE

    def test_blocks_opponent_immediate_win(self) -> None:
        board = _make_board(
            first=[(0, 1, 0), (1, 1, 0)],
            second=[(0, 0, 0), (1, 0, 0), (2, 0, 0)],
        )
        rules = _SmartRules()
        search = AlphaBetaSearch(rules, ZeroHeuristic())
        config = SearchConfig(max_depth=2, time_limit_seconds=None)
        result = search.find_best_move(board, PlayerId.FIRST, config)
        assert result.best_move.coordinate == Coordinate(3, 0, 0)


def _make_small_board() -> _StubBoard:
    """Board with layers z=0..2 full (48 cells), z=3 empty (16 cells). No winning lines."""
    first_cells = [
        (0, 0, 0), (0, 0, 1), (0, 1, 2), (0, 2, 0), (0, 2, 1), (0, 3, 2),
        (1, 0, 0), (1, 1, 1), (1, 1, 2), (1, 2, 0), (1, 3, 1), (1, 3, 2),
        (2, 0, 2), (2, 1, 0), (2, 1, 1), (2, 2, 2), (2, 3, 0), (2, 3, 1),
        (3, 0, 1), (3, 0, 2), (3, 1, 0), (3, 2, 1), (3, 2, 2), (3, 3, 0),
    ]
    second_cells = [
        (0, 0, 2), (0, 1, 0), (0, 1, 1), (0, 2, 2), (0, 3, 0), (0, 3, 1),
        (1, 0, 1), (1, 0, 2), (1, 1, 0), (1, 2, 1), (1, 2, 2), (1, 3, 0),
        (2, 0, 0), (2, 0, 1), (2, 1, 2), (2, 2, 0), (2, 2, 1), (2, 3, 2),
        (3, 0, 0), (3, 1, 1), (3, 1, 2), (3, 2, 0), (3, 3, 1), (3, 3, 2),
    ]
    return _make_board(first=first_cells, second=second_cells)


class TestAlphaBetaScoreEqualsMinimax:
    """Critical: Alpha-Beta must produce the same score as Minimax."""

    @staticmethod
    def _run_both(board, player, heuristic, depth):
        rules = _SmartRules()
        mm = MinimaxSearch(rules, heuristic)
        ab = AlphaBetaSearch(rules, heuristic)
        config = SearchConfig(max_depth=depth, time_limit_seconds=None)
        mm_result = mm.find_best_move(board, player, config)
        ab_result = ab.find_best_move(board, player, config)
        return mm_result, ab_result

    def test_scores_equal_depth_2_zero_heuristic(self) -> None:
        board = _make_board(
            first=[(0, 0, 0), (1, 0, 0), (2, 0, 0)],
            second=[(0, 1, 0), (1, 1, 0), (2, 1, 0)],
        )
        mm_r, ab_r = self._run_both(board, PlayerId.FIRST, ZeroHeuristic(), 2)
        assert mm_r.score == ab_r.score

    def test_scores_equal_depth_3_zero_heuristic(self) -> None:
        board = _make_small_board()
        mm_r, ab_r = self._run_both(board, PlayerId.FIRST, ZeroHeuristic(), 3)
        assert mm_r.score == ab_r.score

    def test_scores_equal_depth_2_simple_heuristic(self) -> None:
        board = _make_small_board()
        mm_r, ab_r = self._run_both(board, PlayerId.FIRST, _SimpleHeuristic(), 2)
        assert mm_r.score == ab_r.score

    def test_scores_equal_depth_3_simple_heuristic(self) -> None:
        board = _make_small_board()
        mm_r, ab_r = self._run_both(board, PlayerId.FIRST, _SimpleHeuristic(), 3)
        assert mm_r.score == ab_r.score

    def test_scores_equal_depth_2_second_player(self) -> None:
        board = _make_small_board()
        mm_r, ab_r = self._run_both(board, PlayerId.SECOND, _SimpleHeuristic(), 2)
        assert mm_r.score == ab_r.score


class TestAlphaBetaPruning:
    def test_visits_no_more_than_minimax(self) -> None:
        """Alpha-Beta should visit <= nodes compared to Minimax on same position."""
        board = _make_small_board()
        rules = _SmartRules()
        h = _SimpleHeuristic()
        config = SearchConfig(max_depth=3, time_limit_seconds=None)

        mm = MinimaxSearch(rules, h)
        mm_result = mm.find_best_move(board, PlayerId.FIRST, config)

        ab = AlphaBetaSearch(rules, h)
        ab_result = ab.find_best_move(board, PlayerId.FIRST, config)

        assert ab_result.statistics.nodes_visited <= mm_result.statistics.nodes_visited
        assert ab_result.score == mm_result.score

    def test_pruning_count_positive(self) -> None:
        """On a non-trivial position, alpha-beta should prune some nodes."""
        board = _make_small_board()
        rules = _SmartRules()
        search = AlphaBetaSearch(rules, _SimpleHeuristic())
        config = SearchConfig(max_depth=3, time_limit_seconds=None)
        result = search.find_best_move(board, PlayerId.FIRST, config)
        assert result.statistics.nodes_pruned > 0


class TestAlphaBetaMoveOrdering:
    def test_with_orderer(self) -> None:
        board = _make_board(
            first=[(0, 0, 0), (1, 0, 0), (2, 0, 0)],
            second=[(0, 1, 0), (1, 1, 0), (2, 1, 0)],
        )
        rules = _SmartRules()
        search = AlphaBetaSearch(rules, ZeroHeuristic(), _IdentityOrderer())
        config = SearchConfig(max_depth=2, time_limit_seconds=None)
        result = search.find_best_move(board, PlayerId.FIRST, config)
        assert isinstance(result, SearchResult)
        # Should still find the winning move
        assert result.best_move.coordinate == Coordinate(3, 0, 0)

    def test_without_orderer(self) -> None:
        board = _make_board(
            first=[(0, 0, 0), (1, 0, 0), (2, 0, 0)],
            second=[(0, 1, 0), (1, 1, 0), (2, 1, 0)],
        )
        rules = _SmartRules()
        search = AlphaBetaSearch(rules, ZeroHeuristic(), None)
        config = SearchConfig(max_depth=2, time_limit_seconds=None)
        result = search.find_best_move(board, PlayerId.FIRST, config)
        assert result.best_move.coordinate == Coordinate(3, 0, 0)

    def test_orderer_changes_pruning(self) -> None:
        """Different orderers may lead to different pruning counts."""
        board = _make_small_board()
        rules = _SmartRules()
        config = SearchConfig(max_depth=3, time_limit_seconds=None)
        r1 = AlphaBetaSearch(rules, _SimpleHeuristic(), None).find_best_move(
            board, PlayerId.FIRST, config,
        )
        r2 = AlphaBetaSearch(rules, _SimpleHeuristic(), _ReverseOrderer()).find_best_move(
            board, PlayerId.FIRST, config,
        )
        # Scores must be equal regardless of ordering
        assert r1.score == r2.score


class TestAlphaBetaPV:
    def test_pv_first_is_best_move(self) -> None:
        board = _make_board(
            first=[(0, 0, 0), (1, 0, 0), (2, 0, 0)],
            second=[(0, 1, 0), (1, 1, 0), (2, 1, 0)],
        )
        rules = _SmartRules()
        search = AlphaBetaSearch(rules, ZeroHeuristic())
        config = SearchConfig(max_depth=2, time_limit_seconds=None)
        result = search.find_best_move(board, PlayerId.FIRST, config)
        assert len(result.principal_variation) >= 1
        assert result.principal_variation[0] == result.best_move


class TestAlphaBetaBoardRestoration:
    def test_original_board_unchanged(self) -> None:
        board = _make_board(first=[(0, 0, 0)], second=[(1, 1, 1)])
        snapshot = dict(board._cells)
        rules = _SmartRules()
        search = AlphaBetaSearch(rules, ZeroHeuristic())
        config = SearchConfig(max_depth=2, time_limit_seconds=None)
        search.find_best_move(board, PlayerId.FIRST, config)
        assert board._cells == snapshot

    def test_moves_undone_on_exception(self) -> None:
        class _BombHeuristic:
            def __init__(self) -> None:
                self._calls = 0

            def evaluate(self, board: object, perspective: PlayerId) -> float:
                self._calls += 1
                if self._calls >= 3:
                    raise RuntimeError("boom")
                return 0.0

        board = _make_board()
        rules = _SmartRules()
        search = AlphaBetaSearch(rules, _BombHeuristic())
        config = SearchConfig(max_depth=1, time_limit_seconds=None)
        with pytest.raises(RuntimeError, match="boom"):
            search.find_best_move(board, PlayerId.FIRST, config)
        assert len(board._cells) == 0


class TestAlphaBetaTimeLimit:
    def test_respects_time_limit(self) -> None:
        board = _make_board()
        rules = _SmartRules()
        search = AlphaBetaSearch(rules, ZeroHeuristic())
        config = SearchConfig(max_depth=100, time_limit_seconds=0.001)
        start = time.perf_counter()
        result = search.find_best_move(board, PlayerId.FIRST, config)
        elapsed = time.perf_counter() - start
        assert elapsed < 5.0
        assert isinstance(result, SearchResult)
        assert result.best_move is not None

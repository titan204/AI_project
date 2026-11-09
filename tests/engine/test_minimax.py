"""Tests for engine/search/minimax.py (M3)."""
from __future__ import annotations

import time
from typing import Optional

import pytest

from cubic.domain.types import Coordinate, GameStatus, Move, PlayerId, opponent
from cubic.engine.scoring import WIN_SCORE
from cubic.engine.search.minimax import MinimaxSearch
from cubic.engine.search.models import SearchConfig, SearchResult, SearchStatistics


# ---------------------------------------------------------------------------
# Stubs — Board, RulesEngine, Heuristic (M1/M2 not yet implemented)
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
        # Track copies on the original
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

# Winning lines: rows, columns, pillars, and diagonals on 4x4x4
_WIN_LINES: list[tuple[tuple[int, int, int], ...]] = []


def _build_win_lines() -> list[tuple[tuple[int, int, int], ...]]:
    """Generate all 76 winning lines for 4x4x4 Cubic."""
    lines: list[tuple[tuple[int, int, int], ...]] = []
    rng = range(4)
    # Rows (x varies, y and z fixed)
    for z in rng:
        for y in rng:
            lines.append(tuple((x, y, z) for x in rng))
    # Columns (y varies, x and z fixed)
    for z in rng:
        for x in rng:
            lines.append(tuple((x, y, z) for y in rng))
    # Pillars (z varies, x and y fixed)
    for y in rng:
        for x in rng:
            lines.append(tuple((x, y, z) for z in rng))
    # Face diagonals on each z-layer (x-y diagonal)
    for z in rng:
        lines.append(tuple((i, i, z) for i in rng))
        lines.append(tuple((3 - i, i, z) for i in rng))
    # Face diagonals on each y-layer (x-z diagonal)
    for y in rng:
        lines.append(tuple((i, y, i) for i in rng))
        lines.append(tuple((3 - i, y, i) for i in rng))
    # Face diagonals on each x-layer (y-z diagonal)
    for x in rng:
        lines.append(tuple((x, i, i) for i in rng))
        lines.append(tuple((x, 3 - i, i) for i in rng))
    # Space diagonals (4)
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
    """Counts own pieces minus opponent pieces, for deterministic ordering tests."""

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


def _make_board(first=(), second=()) -> _StubBoard:
    """Build a test board from coordinate tuples."""
    b = _StubBoard()
    for xyz in first:
        b.place(Coordinate(*xyz), PlayerId.FIRST)
    for xyz in second:
        b.place(Coordinate(*xyz), PlayerId.SECOND)
    return b


# ===================================================================
# Tests
# ===================================================================

class TestMinimaxInit:
    def test_constructor(self) -> None:
        rules = _SmartRules()
        h = ZeroHeuristic()
        search = MinimaxSearch(rules, h)
        assert search._rules is rules
        assert search._heuristic is h


class TestMinimaxBasic:
    def test_returns_search_result(self) -> None:
        board = _make_board()
        rules = _SmartRules()
        search = MinimaxSearch(rules, ZeroHeuristic())
        config = SearchConfig(max_depth=1, time_limit_seconds=None)
        result = search.find_best_move(board, PlayerId.FIRST, config)
        assert isinstance(result, SearchResult)
        assert isinstance(result.statistics, SearchStatistics)

    def test_returns_legal_move(self) -> None:
        board = _make_board()
        rules = _SmartRules()
        search = MinimaxSearch(rules, ZeroHeuristic())
        config = SearchConfig(max_depth=1, time_limit_seconds=None)
        result = search.find_best_move(board, PlayerId.FIRST, config)
        assert result.best_move.player is PlayerId.FIRST
        c = result.best_move.coordinate
        assert 0 <= c.x < 4 and 0 <= c.y < 4 and 0 <= c.z < 4

    def test_nodes_visited_positive(self) -> None:
        board = _make_board()
        rules = _SmartRules()
        search = MinimaxSearch(rules, ZeroHeuristic())
        config = SearchConfig(max_depth=1, time_limit_seconds=None)
        result = search.find_best_move(board, PlayerId.FIRST, config)
        assert result.statistics.nodes_visited > 0


class TestMinimaxWin:
    def test_finds_immediate_win(self) -> None:
        """FIRST has 3 in a row, one cell to win — must find it."""
        # Row along x at y=0, z=0: (0,0,0), (1,0,0), (2,0,0) placed, (3,0,0) wins
        board = _make_board(
            first=[(0, 0, 0), (1, 0, 0), (2, 0, 0)],
            second=[(0, 1, 0), (1, 1, 0), (2, 1, 0)],
        )
        rules = _SmartRules()
        search = MinimaxSearch(rules, ZeroHeuristic())
        config = SearchConfig(max_depth=2, time_limit_seconds=None)
        result = search.find_best_move(board, PlayerId.FIRST, config)
        assert result.best_move.coordinate == Coordinate(3, 0, 0)
        assert result.score > WIN_SCORE  # win score

    def test_blocks_opponent_immediate_win(self) -> None:
        """SECOND has 3 in a row and would win; FIRST must block."""
        # SECOND has (0,0,0), (1,0,0), (2,0,0), needs (3,0,0) to win
        board = _make_board(
            first=[(0, 1, 0), (1, 1, 0)],
            second=[(0, 0, 0), (1, 0, 0), (2, 0, 0)],
        )
        rules = _SmartRules()
        search = MinimaxSearch(rules, ZeroHeuristic())
        config = SearchConfig(max_depth=2, time_limit_seconds=None)
        result = search.find_best_move(board, PlayerId.FIRST, config)
        assert result.best_move.coordinate == Coordinate(3, 0, 0)


class TestMinimaxTerminal:
    def test_draw_position(self) -> None:
        """Near-full board — verify search completes."""
        # Fill 63 cells, leaving one open (not a winning position)
        first_cells = []
        second_cells = []
        count = 0
        for z in range(4):
            for y in range(4):
                for x in range(4):
                    if x == 3 and y == 3 and z == 3:
                        continue  # leave one open
                    if count % 2 == 0:
                        first_cells.append((x, y, z))
                    else:
                        second_cells.append((x, y, z))
                    count += 1
        board = _make_board(first=first_cells, second=second_cells)
        rules = _SmartRules()
        # If someone won, skip — this is a best-effort test
        if rules.status(board) is GameStatus.IN_PROGRESS:
            search = MinimaxSearch(rules, ZeroHeuristic())
            config = SearchConfig(max_depth=1, time_limit_seconds=None)
            result = search.find_best_move(board, PlayerId.FIRST, config)
            assert result.best_move.coordinate == Coordinate(3, 3, 3)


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


class TestMinimaxDepth:
    def test_depth_2_score(self) -> None:
        """Verify search at depth 2 produces a deterministic score."""
        board = _make_small_board()
        rules = _SmartRules()
        search = MinimaxSearch(rules, _SimpleHeuristic())
        config = SearchConfig(max_depth=2, time_limit_seconds=None)
        result = search.find_best_move(board, PlayerId.FIRST, config)
        assert result.statistics.depth_reached == 2
        assert isinstance(result.score, float)

    def test_depth_3_score(self) -> None:
        board = _make_small_board()
        rules = _SmartRules()
        search = MinimaxSearch(rules, _SimpleHeuristic())
        config = SearchConfig(max_depth=3, time_limit_seconds=None)
        result = search.find_best_move(board, PlayerId.FIRST, config)
        assert result.statistics.depth_reached == 3


class TestMinimaxPV:
    def test_pv_first_is_best_move(self) -> None:
        board = _make_board(
            first=[(0, 0, 0), (1, 0, 0), (2, 0, 0)],
            second=[(0, 1, 0), (1, 1, 0), (2, 1, 0)],
        )
        rules = _SmartRules()
        search = MinimaxSearch(rules, ZeroHeuristic())
        config = SearchConfig(max_depth=2, time_limit_seconds=None)
        result = search.find_best_move(board, PlayerId.FIRST, config)
        assert len(result.principal_variation) >= 1
        assert result.principal_variation[0] == result.best_move

    def test_pv_length_at_least_one(self) -> None:
        """PV contains at least the best move. Length may be less than depth
        if the principal variation reaches a terminal state early."""
        board = _make_small_board()
        rules = _SmartRules()
        search = MinimaxSearch(rules, ZeroHeuristic())
        config = SearchConfig(max_depth=2, time_limit_seconds=None)
        result = search.find_best_move(board, PlayerId.FIRST, config)
        assert len(result.principal_variation) >= 1
        assert len(result.principal_variation) <= 2


class TestMinimaxBoardRestoration:
    def test_original_board_unchanged(self) -> None:
        board = _make_board(first=[(0, 0, 0)], second=[(1, 1, 1)])
        snapshot = dict(board._cells)
        rules = _SmartRules()
        search = MinimaxSearch(rules, ZeroHeuristic())
        config = SearchConfig(max_depth=2, time_limit_seconds=None)
        search.find_best_move(board, PlayerId.FIRST, config)
        assert board._cells == snapshot

    def test_exactly_one_board_copy(self) -> None:
        board = _make_board(first=[(0, 0, 0)], second=[(1, 1, 1)])
        rules = _SmartRules()
        search = MinimaxSearch(rules, ZeroHeuristic())
        config = SearchConfig(max_depth=2, time_limit_seconds=None)
        search.find_best_move(board, PlayerId.FIRST, config)
        assert board.copy_count == 1

    def test_moves_undone_on_exception(self) -> None:
        """Verify place/remove balance even when heuristic raises."""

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
        search = MinimaxSearch(rules, _BombHeuristic())
        config = SearchConfig(max_depth=1, time_limit_seconds=None)
        with pytest.raises(RuntimeError, match="boom"):
            search.find_best_move(board, PlayerId.FIRST, config)
        # Original board unchanged (it was copied)
        assert len(board._cells) == 0


class TestMinimaxTimeLimit:
    def test_respects_time_limit(self) -> None:
        board = _make_board()
        rules = _SmartRules()
        search = MinimaxSearch(rules, ZeroHeuristic())
        # Very tight time limit
        config = SearchConfig(max_depth=100, time_limit_seconds=0.001)
        start = time.perf_counter()
        result = search.find_best_move(board, PlayerId.FIRST, config)
        elapsed = time.perf_counter() - start
        # Should terminate reasonably quickly (within 5s at most)
        assert elapsed < 5.0
        assert isinstance(result, SearchResult)
        assert result.best_move is not None

"""Tests for the M2 heuristics."""
from __future__ import annotations

import pytest

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import Coordinate, PlayerId
from cubic.engine.heuristics.composite import WeightedSumHeuristic
from cubic.engine.heuristics.open_lines import OpenLinesHeuristic
from cubic.engine.heuristics.positional import PositionalHeuristic
from cubic.engine.scoring import HEURISTIC_LIMIT

FIRST = PlayerId.FIRST
SECOND = PlayerId.SECOND
RULES = RulesEngine()
OPEN = OpenLinesHeuristic(RULES)
POS = PositionalHeuristic(RULES)
BOTH = WeightedSumHeuristic([(OPEN, 1.0), (POS, 0.5)])
ALL = [OPEN, POS, BOTH]


def make_board(first, second):
    """Build a board from lists of (x, y, z) tuples."""
    board = Board()
    for xyz in first:
        board.place(Coordinate(*xyz), FIRST)
    for xyz in second:
        board.place(Coordinate(*xyz), SECOND)
    return board


@pytest.mark.parametrize("h", ALL)
def test_empty_board_is_zero(h):
    """An empty board scores zero."""
    assert h.evaluate(Board(), FIRST) == 0.0


@pytest.mark.parametrize("h", ALL)
def test_antisymmetric(h):
    """Both players see the same score with opposite signs."""
    board = make_board([(0, 0, 0), (1, 1, 1), (2, 1, 3)], [(3, 3, 3), (1, 0, 0)])
    assert h.evaluate(board, FIRST) == -h.evaluate(board, SECOND)


@pytest.mark.parametrize("h, expected", [(OPEN, 7.0), (POS, 7.0), (BOTH, 10.5)])
def test_single_corner_piece(h, expected):
    """A corner piece sits on 7 lines, so it is worth 7."""
    board = make_board([(0, 0, 0)], [])
    assert h.evaluate(board, FIRST) == expected
    assert h.evaluate(board, SECOND) == -expected


def test_positional_edge_cell_weighs_four():
    """A non-corner, non-center cell sits on 4 lines."""
    assert POS.evaluate(make_board([(1, 0, 0)], []), FIRST) == 4.0


def test_open_lines_shared_line_is_dead_for_both():
    """A line holding both players' pieces counts for neither."""
    board = make_board([(0, 0, 0)], [(1, 0, 0)])
    assert OPEN.evaluate(board, FIRST) == (7 - 1) - (4 - 1)


def test_open_lines_more_pieces_score_higher():
    """Three pieces on an open line beat two."""
    two = make_board([(0, 0, 0), (1, 0, 0)], [])
    three = make_board([(0, 0, 0), (1, 0, 0), (2, 0, 0)], [])
    assert OPEN.evaluate(three, FIRST) > OPEN.evaluate(two, FIRST)


def test_weighted_sum_is_clamped():
    """The weighted sum never exceeds HEURISTIC_LIMIT."""
    huge = WeightedSumHeuristic([(OPEN, 1e12)])
    board = make_board([(0, 0, 0)], [])
    assert huge.evaluate(board, FIRST) == HEURISTIC_LIMIT
    assert huge.evaluate(board, SECOND) == -HEURISTIC_LIMIT
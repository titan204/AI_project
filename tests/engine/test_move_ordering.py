"""Tests for the M2 move orderers."""
from __future__ import annotations

import pytest

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import Coordinate, PlayerId
from cubic.engine.heuristics.positional import PositionalHeuristic
from cubic.engine.search.move_ordering import CenterFirstOrderer, HeuristicOrderer

FIRST = PlayerId.FIRST
SECOND = PlayerId.SECOND
RULES = RulesEngine()


def cell_weights():
    """Return {(x, y, z): number of winning lines through that cell}."""
    weights = {}
    for line in RULES.winning_lines():
        for c in line:
            key = (c.x, c.y, c.z)
            weights[key] = weights.get(key, 0) + 1
    return weights


def weight_of(move, weights):
    """Return the weight of the cell a move plays on."""
    c = move.coordinate
    return weights[(c.x, c.y, c.z)]


def snapshot(board):
    """Return every cell value along every winning line."""
    return [board.get(c) for line in RULES.winning_lines() for c in line]


def test_center_first_is_permutation_sorted_by_weight():
    """Same moves, highest cell weight first."""
    board = Board()
    moves = RULES.legal_moves(board, FIRST)
    ordered = CenterFirstOrderer(RULES).order(board, moves)
    assert sorted(map(str, ordered)) == sorted(map(str, moves))
    w = cell_weights()
    weights = [weight_of(m, w) for m in ordered]
    assert weights == sorted(weights, reverse=True)
    assert weights[0] == 7 and weights[-1] == 4


def test_center_first_is_stable():
    """Moves with equal weight keep their input order."""
    board = Board()
    moves = RULES.legal_moves(board, FIRST)
    ordered = CenterFirstOrderer(RULES).order(board, moves)
    w = cell_weights()
    for weight in (7, 4):
        same = [m for m in ordered if weight_of(m, w) == weight]
        expected = [m for m in moves if weight_of(m, w) == weight]
        assert same == expected


def test_heuristic_orderer_is_permutation_and_best_first():
    """Same moves, best heuristic score first."""
    board = Board()
    moves = RULES.legal_moves(board, FIRST)
    ordered = HeuristicOrderer(PositionalHeuristic(RULES)).order(board, moves)
    assert sorted(map(str, ordered)) == sorted(map(str, moves))
    w = cell_weights()
    weights = [weight_of(m, w) for m in ordered]
    assert weights == sorted(weights, reverse=True)


def test_heuristic_orderer_leaves_board_unchanged():
    """The board is identical before and after ordering."""
    board = Board()
    board.place(Coordinate(0, 0, 0), FIRST)
    before = snapshot(board)
    moves = RULES.legal_moves(board, SECOND)
    HeuristicOrderer(PositionalHeuristic(RULES)).order(board, moves)
    assert snapshot(board) == before


class _Boom:
    """A heuristic that always fails."""

    def evaluate(self, board, perspective):
        """Raise to simulate a failing heuristic."""
        raise RuntimeError("boom")


def test_heuristic_orderer_restores_board_even_if_heuristic_fails():
    """The finally block undoes the temporary place."""
    board = Board()
    before = snapshot(board)
    moves = RULES.legal_moves(board, FIRST)
    with pytest.raises(RuntimeError):
        HeuristicOrderer(_Boom()).order(board, moves)
    assert snapshot(board) == before
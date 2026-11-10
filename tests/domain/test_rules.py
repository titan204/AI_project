"""Tests for domain.rules.RulesEngine."""
from __future__ import annotations

import pytest

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import Coordinate, GameStatus, Move, PlayerId
from tests.helpers import board_with


def test_there_are_76_distinct_lines_of_four() -> None:
    lines = list(RulesEngine().winning_lines())
    assert len(lines) == 76
    assert all(len(line) == 4 for line in lines)
    assert len({frozenset(line) for line in lines}) == 76


def test_every_line_wins_for_each_player() -> None:
    rules = RulesEngine()
    for line in rules.winning_lines():
        xyz = [(c.x, c.y, c.z) for c in line]
        board = board_with(first=xyz)
        assert rules.winner(board) is PlayerId.FIRST
        assert rules.status(board) is GameStatus.WON
        board = board_with(second=xyz)
        assert rules.winner(board) is PlayerId.SECOND


def test_empty_board_in_progress_with_64_moves() -> None:
    rules, board = RulesEngine(), Board()
    assert rules.status(board) is GameStatus.IN_PROGRESS
    assert rules.winner(board) is None
    assert len(rules.legal_moves(board, PlayerId.FIRST)) == 64


def test_three_in_a_row_is_not_a_win() -> None:
    board = board_with(first=[(0, 0, 0), (1, 0, 0), (2, 0, 0)])
    assert RulesEngine().winner(board) is None


def test_mixed_line_is_not_a_win() -> None:
    board = board_with(first=[(0, 0, 0), (1, 0, 0), (2, 0, 0)], second=[(3, 0, 0)])
    assert RulesEngine().winner(board) is None


def test_legal_moves_empty_when_game_over() -> None:
    rules = RulesEngine()
    board = board_with(first=[(0, 0, 0), (1, 0, 0), (2, 0, 0), (3, 0, 0)])
    assert rules.legal_moves(board, PlayerId.SECOND) == []


def test_is_legal() -> None:
    rules = RulesEngine()
    board = board_with(first=[(0, 0, 0)])
    assert rules.is_legal(board, Move(PlayerId.SECOND, Coordinate(1, 0, 0)))
    assert not rules.is_legal(board, Move(PlayerId.SECOND, Coordinate(0, 0, 0)))
    assert not rules.is_legal(board, Move(PlayerId.SECOND, Coordinate(4, 0, 0)))


def test_is_illegal_after_game_over() -> None:
    rules = RulesEngine()
    board = board_with(first=[(0, 0, 0), (1, 0, 0), (2, 0, 0), (3, 0, 0)])
    assert not rules.is_legal(board, Move(PlayerId.SECOND, Coordinate(0, 1, 0)))


def _draw_board() -> Board:
    """Fill the board so that no line is ever monochrome (checked below)."""
    rules = RulesEngine()
    n = 4
    for pattern in range(1 << 16):
        board = Board()
        # 16-bit pattern decides the 16 cells of layer pattern; reuse across layers
        # with alternating flips: layer z uses pattern xor (z odd).
        for z in range(n):
            for y in range(n):
                for x in range(n):
                    bit = (pattern >> (x + 4 * y)) & 1
                    owner = PlayerId.FIRST if (bit ^ (z & 1) ^ ((x + y) & 1)) else PlayerId.SECOND
                    board.place(Coordinate(x, y, z), owner)
        if rules.winner(board) is None:
            return board
    raise AssertionError("no draw board found")


def test_full_board_without_winner_is_draw() -> None:
    rules = RulesEngine()
    board = _draw_board()
    assert rules.status(board) is GameStatus.DRAW
    assert rules.legal_moves(board, PlayerId.FIRST) == []
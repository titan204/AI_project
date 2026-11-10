"""Tests for domain.board.Board."""
from __future__ import annotations

import pytest

from cubic.domain.board import Board
from cubic.domain.types import Coordinate, PlayerId


def test_new_board_is_empty() -> None:
    board = Board()
    for z in range(4):
        for y in range(4):
            for x in range(4):
                assert board.get(Coordinate(x, y, z)) is None


def test_place_get_remove() -> None:
    board = Board()
    c = Coordinate(1, 2, 3)
    board.place(c, PlayerId.FIRST)
    assert board.get(c) is PlayerId.FIRST
    board.remove(c)
    assert board.get(c) is None


def test_place_on_occupied_raises() -> None:
    board = Board()
    c = Coordinate(0, 0, 0)
    board.place(c, PlayerId.FIRST)
    with pytest.raises(ValueError):
        board.place(c, PlayerId.SECOND)


@pytest.mark.parametrize(
    "bad", [Coordinate(4, 0, 0), Coordinate(0, -1, 0), Coordinate(0, 0, 4)]
)
def test_out_of_range_raises(bad: Coordinate) -> None:
    board = Board()
    with pytest.raises(ValueError):
        board.get(bad)
    with pytest.raises(ValueError):
        board.place(bad, PlayerId.FIRST)
    with pytest.raises(ValueError):
        board.remove(bad)


def test_cells_are_independent() -> None:
    board = Board()
    board.place(Coordinate(1, 0, 0), PlayerId.FIRST)
    assert board.get(Coordinate(0, 1, 0)) is None
    assert board.get(Coordinate(0, 0, 1)) is None


def test_copy_is_independent() -> None:
    board = Board()
    board.place(Coordinate(0, 0, 0), PlayerId.FIRST)
    clone = board.copy()
    clone.place(Coordinate(1, 1, 1), PlayerId.SECOND)
    clone.remove(Coordinate(0, 0, 0))
    assert board.get(Coordinate(0, 0, 0)) is PlayerId.FIRST
    assert board.get(Coordinate(1, 1, 1)) is None
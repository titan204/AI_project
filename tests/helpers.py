"""Shared test helper (M1 owns)."""
from cubic.domain.board import Board
from cubic.domain.types import Coordinate, PlayerId


def board_with(first=(), second=()) -> Board:
    """Board with FIRST on `first` and SECOND on `second` ((x, y, z) tuples)."""
    board = Board()
    for xyz in first:
        board.place(Coordinate(*xyz), PlayerId.FIRST)
    for xyz in second:
        board.place(Coordinate(*xyz), PlayerId.SECOND)
    return board

"""Legality, win/draw detection (M1). Single source of truth for the rules."""
from __future__ import annotations

from typing import Iterable, Optional

from cubic.domain.board import Board
from cubic.domain.types import (
    BOARD_SIZE,
    Coordinate,
    GameStatus,
    Move,
    PlayerId,
)


class RulesEngine:
    """Rules of Cubic: legal moves, winner and game status."""

    def __init__(self) -> None:
        """Build the 76 winning lines once."""
        self._lines: tuple[tuple[Coordinate, ...], ...] = self._build_lines()

    @staticmethod
    def _build_lines() -> tuple[tuple[Coordinate, ...], ...]:
        """All 76 lines: 48 axis-parallel, 24 face diagonals, 4 space diagonals."""
        n = BOARD_SIZE
        rng = range(n)
        rev = [n - 1 - i for i in rng]
        lines: list[tuple[Coordinate, ...]] = []
        for a in rng:
            for b in rng:
                lines.append(tuple(Coordinate(i, a, b) for i in rng))  # along x
                lines.append(tuple(Coordinate(a, i, b) for i in rng))  # along y
                lines.append(tuple(Coordinate(a, b, i) for i in rng))  # along z
        for k in rng:
            lines.append(tuple(Coordinate(i, i, k) for i in rng))  # plane z=k
            lines.append(tuple(Coordinate(i, rev[i], k) for i in rng))
            lines.append(tuple(Coordinate(i, k, i) for i in rng))  # plane y=k
            lines.append(tuple(Coordinate(i, k, rev[i]) for i in rng))
            lines.append(tuple(Coordinate(k, i, i) for i in rng))  # plane x=k
            lines.append(tuple(Coordinate(k, i, rev[i]) for i in rng))
        lines.append(tuple(Coordinate(i, i, i) for i in rng))  # space diagonals
        lines.append(tuple(Coordinate(i, i, rev[i]) for i in rng))
        lines.append(tuple(Coordinate(i, rev[i], i) for i in rng))
        lines.append(tuple(Coordinate(rev[i], i, i) for i in rng))
        return tuple(lines)

    def legal_moves(self, board: Board, player: PlayerId) -> list[Move]:
        """One Move per empty cell; empty list if the game is over."""
        if self.status(board) is not GameStatus.IN_PROGRESS:
            return []
        n = BOARD_SIZE
        moves: list[Move] = []
        for z in range(n):
            for y in range(n):
                for x in range(n):
                    coordinate = Coordinate(x, y, z)
                    if board.get(coordinate) is None:
                        moves.append(Move(player, coordinate))
        return moves

    def is_legal(self, board: Board, move: Move) -> bool:
        """Cell in range and empty, and game still in progress."""
        c = move.coordinate
        if not all(0 <= v < BOARD_SIZE for v in (c.x, c.y, c.z)):
            return False
        if board.get(c) is not None:
            return False
        return self.status(board) is GameStatus.IN_PROGRESS

    def status(self, board: Board) -> GameStatus:
        """IN_PROGRESS, WON or DRAW."""
        if self.winner(board) is not None:
            return GameStatus.WON
        n = BOARD_SIZE
        for z in range(n):
            for y in range(n):
                for x in range(n):
                    if board.get(Coordinate(x, y, z)) is None:
                        return GameStatus.IN_PROGRESS
        return GameStatus.DRAW

    def winner(self, board: Board) -> Optional[PlayerId]:
        """The winning side, or None."""
        for line in self._lines:
            owner = board.get(line[0])
            if owner is not None and all(board.get(c) is owner for c in line[1:]):
                return owner
        return None

    def winning_lines(self) -> Iterable[tuple[Coordinate, ...]]:
        """All 76 lines of four."""
        return self._lines
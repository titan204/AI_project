"""Tests for game/controller.py (M4)."""
from __future__ import annotations

import pytest

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import Coordinate, GameStatus, Move, PlayerId
from cubic.game.controller import GameController, IllegalMoveError
from tests.helpers import board_with


class _ScriptedAgent:
    def __init__(self, coords: list[tuple[int, int, int]]) -> None:
        self._coords = list(coords)

    def choose_move(self, board: Board, player: PlayerId) -> Move:
        return Move(player, Coordinate(*self._coords.pop(0)))


def _controller(first, second, board=None, on_move=None) -> GameController:
    return GameController(
        board or Board(),
        RulesEngine(),
        {PlayerId.FIRST: _ScriptedAgent(first), PlayerId.SECOND: _ScriptedAgent(second)},
        on_move=on_move,
    )


def test_turns_alternate_and_place_markers() -> None:
    c = _controller([(0, 0, 0)], [(1, 0, 0)])
    assert c.current_player is PlayerId.FIRST
    assert c.play_turn() is GameStatus.IN_PROGRESS
    assert c.board.get(Coordinate(0, 0, 0)) is PlayerId.FIRST
    assert c.current_player is PlayerId.SECOND
    c.play_turn()
    assert c.board.get(Coordinate(1, 0, 0)) is PlayerId.SECOND
    assert c.current_player is PlayerId.FIRST


def test_illegal_move_occupied_raises() -> None:
    c = _controller([(0, 0, 0)], [(0, 0, 0)])
    c.play_turn()
    with pytest.raises(IllegalMoveError):
        c.play_turn()


def test_illegal_move_out_of_range_raises() -> None:
    c = _controller([(4, 0, 0)], [])
    with pytest.raises(IllegalMoveError):
        c.play_turn()


def test_move_for_wrong_player_raises() -> None:
    class Cheat:
        def choose_move(self, board, player):
            return Move(PlayerId.SECOND, Coordinate(0, 0, 0))

    c = GameController(Board(), RulesEngine(), {PlayerId.FIRST: Cheat(), PlayerId.SECOND: Cheat()})
    with pytest.raises(IllegalMoveError):
        c.play_turn()


def test_win_is_reported_and_finished_game_is_not_played() -> None:
    board = board_with(
        first=[(0, 0, 0), (1, 0, 0), (2, 0, 0)],
        second=[(0, 1, 0), (1, 1, 0), (2, 1, 0)],
    )
    c = _controller([(3, 0, 0)], [], board=board)
    assert c.play_turn() is GameStatus.WON
    assert c.play_turn() is GameStatus.WON  # no agent call (SECOND has no moves queued)
    assert board.get(Coordinate(3, 0, 0)) is PlayerId.FIRST


def test_on_move_called_with_move_and_no_result_for_plain_agent() -> None:
    seen = []
    c = _controller([(0, 0, 0)], [], on_move=lambda m, r: seen.append((m, r)))
    c.play_turn()
    assert seen == [(Move(PlayerId.FIRST, Coordinate(0, 0, 0)), None)]


def test_reset_empties_board_and_restores_first_turn() -> None:
    c = _controller([(0, 0, 0)], [(1, 1, 1)])
    c.play_turn()
    c.play_turn()
    c.reset()
    assert c.current_player is PlayerId.FIRST
    assert all(
        c.board.get(Coordinate(x, y, z)) is None
        for x in range(4)
        for y in range(4)
        for z in range(4)
    )

"""Tests for game/agents.py (M4)."""
from __future__ import annotations

from cubic.domain.board import Board
from cubic.domain.types import Coordinate, Move, PlayerId
from cubic.engine.search.models import SearchConfig, SearchResult, SearchStatistics
from cubic.game.agents import AIAgent, HumanAgent


def test_human_agent_returns_callback_move() -> None:
    board = Board()
    expected = Move(PlayerId.FIRST, Coordinate(1, 2, 3))
    calls = []

    def request(b: Board, p: PlayerId) -> Move:
        calls.append((b, p))
        return expected

    assert HumanAgent(request).choose_move(board, PlayerId.FIRST) == expected
    assert calls == [(board, PlayerId.FIRST)]


class _FakeSearch:
    def __init__(self, result: SearchResult) -> None:
        self.result = result
        self.args = None

    def find_best_move(self, board, player, config):
        self.args = (board, player, config)
        return self.result


def test_ai_agent_returns_best_move_and_stores_result() -> None:
    move = Move(PlayerId.SECOND, Coordinate(0, 0, 0))
    result = SearchResult(move, 1.0, SearchStatistics(1, 0, 0.0, 1))
    search = _FakeSearch(result)
    config = SearchConfig(2, None)
    agent = AIAgent(search, config)
    board = Board()
    assert agent.last_result is None
    assert agent.choose_move(board, PlayerId.SECOND) == move
    assert agent.last_result is result
    assert search.args == (board, PlayerId.SECOND, config)

"""Headless AI-vs-AI game (M4): no Tk window involved."""
from __future__ import annotations

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import GameStatus, PlayerId
from cubic.engine.heuristics.composite import WeightedSumHeuristic
from cubic.engine.heuristics.open_lines import OpenLinesHeuristic
from cubic.engine.heuristics.positional import PositionalHeuristic
from cubic.engine.search.alpha_beta import AlphaBetaSearch
from cubic.engine.search.models import SearchConfig
from cubic.engine.search.move_ordering import CenterFirstOrderer
from cubic.game.agents import AIAgent
from cubic.game.controller import GameController


def test_ai_vs_ai_finishes_without_exceptions() -> None:
    rules = RulesEngine()
    heuristic = WeightedSumHeuristic(
        [(OpenLinesHeuristic(rules), 1.0), (PositionalHeuristic(rules), 1.0)]
    )
    search = AlphaBetaSearch(rules, heuristic, CenterFirstOrderer(rules))
    config = SearchConfig(1, None)
    controller = GameController(
        Board(),
        rules,
        {PlayerId.FIRST: AIAgent(search, config), PlayerId.SECOND: AIAgent(search, config)},
    )
    status = GameStatus.IN_PROGRESS
    turns = 0
    while status is GameStatus.IN_PROGRESS:
        status = controller.play_turn()
        turns += 1
        assert turns <= 64
    assert status in (GameStatus.WON, GameStatus.DRAW)

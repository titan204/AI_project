"""Headless AI-vs-AI game (M4): no Tk window involved."""
from __future__ import annotations

import pytest

from cubic.app.composition import (
    SelectableHeuristic,
    SelectableSearch,
    build_heuristics,
    build_searches,
)
from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import Coordinate, GameStatus, PlayerId
from cubic.engine.heuristics.composite import WeightedSumHeuristic
from cubic.engine.heuristics.open_lines import OpenLinesHeuristic
from cubic.engine.heuristics.positional import PositionalHeuristic
from cubic.engine.search.alpha_beta import AlphaBetaSearch
from cubic.engine.search.models import SearchConfig
from cubic.engine.search.move_ordering import CenterFirstOrderer
from cubic.game.agents import AIAgent
from cubic.game.controller import GameController


def test_selectable_heuristic_switches_between_hf1_hf2_and_both() -> None:
    rules = RulesEngine()
    options = build_heuristics(rules)
    selector = SelectableHeuristic(options, next(iter(options)))
    board = Board()
    board.place(Coordinate(0, 0, 0), PlayerId.FIRST)
    board.place(Coordinate(1, 0, 0), PlayerId.FIRST)

    hf1_score = OpenLinesHeuristic(rules).evaluate(board, PlayerId.FIRST)
    hf2_score = PositionalHeuristic(rules).evaluate(board, PlayerId.FIRST)

    assert selector.evaluate(board, PlayerId.FIRST) == hf1_score + hf2_score
    selector.select("OpenLines (HF1)")
    assert selector.evaluate(board, PlayerId.FIRST) == hf1_score
    selector.select("Positional (HF2)")
    assert selector.evaluate(board, PlayerId.FIRST) == hf2_score
    with pytest.raises(ValueError):
        selector.select("Unknown")


def test_selectable_search_switches_between_alpha_beta_and_minimax() -> None:
    rules = RulesEngine()
    heuristics = build_heuristics(rules)
    heuristic = SelectableHeuristic(heuristics, next(iter(heuristics)))
    searches = build_searches(rules, heuristic)
    selector = SelectableSearch(searches, next(iter(searches)))
    board = Board()
    board.place(Coordinate(0, 0, 0), PlayerId.FIRST)
    board.place(Coordinate(1, 1, 1), PlayerId.SECOND)
    config = SearchConfig(2, None)

    ab_order = selector.find_best_move(board, PlayerId.FIRST, config)
    selector.select("Alpha-Beta")
    ab_plain = selector.find_best_move(board, PlayerId.FIRST, config)
    selector.select("Minimax")
    mm = selector.find_best_move(board, PlayerId.FIRST, config)

    assert ab_order.score == ab_plain.score == mm.score
    assert ab_order.statistics.nodes_pruned > 0
    assert ab_plain.statistics.nodes_pruned > 0
    assert mm.statistics.nodes_pruned == 0
    with pytest.raises(ValueError):
        selector.select("Unknown")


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

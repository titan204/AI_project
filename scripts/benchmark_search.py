"""Benchmark search algorithms and heuristics.

Run: PYTHONPATH=src python scripts/benchmark_search.py
"""
from __future__ import annotations

import time

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import Coordinate, PlayerId
from cubic.engine.heuristics.composite import WeightedSumHeuristic
from cubic.engine.heuristics.open_lines import OpenLinesHeuristic
from cubic.engine.heuristics.positional import PositionalHeuristic
from cubic.engine.search.alpha_beta import AlphaBetaSearch
from cubic.engine.search.minimax import MinimaxSearch
from cubic.engine.search.models import SearchConfig
from cubic.engine.search.move_ordering import CenterFirstOrderer

DEPTHS = (1, 2, 3)
OPENING = [(1, 1, 1), (2, 2, 2), (0, 0, 0), (3, 3, 3)]


def _position() -> Board:
    """A small fixed mid-opening position (alternating FIRST/SECOND)."""
    board = Board()
    for i, xyz in enumerate(OPENING):
        player = PlayerId.FIRST if i % 2 == 0 else PlayerId.SECOND
        board.place(Coordinate(*xyz), player)
    return board


def _benchmark_algorithms() -> None:
    """Print nodes / pruned / time for each algorithm at each depth."""
    rules = RulesEngine()
    heuristic = WeightedSumHeuristic(
        [(OpenLinesHeuristic(rules), 1.0), (PositionalHeuristic(rules), 1.0)]
    )
    searches = {
        "minimax": MinimaxSearch(rules, heuristic),
        "alpha-beta": AlphaBetaSearch(rules, heuristic),
        "alpha-beta+order": AlphaBetaSearch(rules, heuristic, CenterFirstOrderer(rules)),
    }
    print(f"{'algorithm':<18}{'depth':>6}{'score':>12}{'nodes':>10}{'pruned':>10}{'cutoffs':>10}{'time(s)':>10}")
    for depth in DEPTHS:
        for name, search in searches.items():
            start = time.perf_counter()
            result = search.find_best_move(
                _position(), PlayerId.FIRST, SearchConfig(depth, None)
            )
            elapsed = time.perf_counter() - start
            stats = result.statistics
            print(
                f"{name:<18}{depth:>6}{result.score:>12.1f}"
                f"{stats.nodes_visited:>10}{stats.nodes_pruned:>10}"
                f"{stats.cutoffs:>10}{elapsed:>10.3f}"
            )


def _benchmark_heuristics() -> None:
    """Print nodes / pruned / cutoffs / ratio / time per heuristic per depth."""
    rules = RulesEngine()
    open_lines = OpenLinesHeuristic(rules)
    positional = PositionalHeuristic(rules)
    heuristics = {
        "open-lines": open_lines,
        "positional": positional,
        "weighted-sum": WeightedSumHeuristic(
            [(open_lines, 1.0), (positional, 1.0)]
        ),
    }
    print(
        f"\n{'heuristic':<18}{'depth':>6}{'nodes':>10}{'pruned':>10}"
        f"{'cutoffs':>9}{'ratio':>9}{'time(s)':>10}"
    )
    for depth in DEPTHS:
        for name, heuristic in heuristics.items():
            search = AlphaBetaSearch(rules, heuristic)
            start = time.perf_counter()
            result = search.find_best_move(
                _position(), PlayerId.FIRST, SearchConfig(depth, None)
            )
            elapsed = time.perf_counter() - start
            stats = result.statistics
            visited_pruned = stats.nodes_visited + stats.nodes_pruned
            ratio = 100.0 * stats.nodes_pruned / visited_pruned if visited_pruned else 0.0
            print(
                f"{name:<18}{depth:>6}{stats.nodes_visited:>10}"
                f"{stats.nodes_pruned:>10}{stats.cutoffs:>9}"
                f"{ratio:>8.2f}%{elapsed:>10.3f}"
            )


def main() -> None:
    _benchmark_algorithms()
    _benchmark_heuristics()


if __name__ == "__main__":
    main()

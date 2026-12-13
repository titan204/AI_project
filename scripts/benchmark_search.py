"""Benchmark Minimax vs Alpha-Beta across HF1, HF2, move ordering, and test cases.

Run: PYTHONPATH=src python scripts/benchmark_search.py --depth 1 --depth 2 --depth 3 --time-limit 5 --seed 42
"""
from __future__ import annotations

import argparse
import csv
import random
import time
from pathlib import Path

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import Coordinate, PlayerId
from cubic.engine.heuristics.open_lines import OpenLinesHeuristic
from cubic.engine.heuristics.positional import PositionalHeuristic
from cubic.engine.search.alpha_beta import AlphaBetaSearch
from cubic.engine.search.minimax import MinimaxSearch
from cubic.engine.search.models import SearchConfig
from cubic.engine.search.move_ordering import CenterFirstOrderer

DEFAULT_DEPTHS = (1, 2, 3)

# Fixed deterministic positions: (first_coords, second_coords), FIRST to move.
TEST_CASES: dict[str, tuple[list[tuple[int, int, int]], list[tuple[int, int, int]]]] = {
    "opening": (
        [(1, 1, 1), (0, 0, 0)],
        [(2, 2, 2), (3, 3, 3)],
    ),
    "midgame": (
        [
            (0, 0, 1), (0, 1, 2), (0, 2, 2), (1, 0, 0), (1, 1, 2), (1, 2, 0),
            (1, 3, 3), (2, 0, 0), (2, 0, 2), (2, 1, 0), (2, 2, 1), (2, 2, 3),
            (2, 3, 0), (2, 3, 2), (3, 0, 1), (3, 0, 3), (3, 1, 1), (3, 1, 3),
            (3, 2, 0), (3, 2, 2), (3, 3, 1), (3, 3, 3),
        ],
        [
            (0, 1, 1), (0, 1, 3), (0, 2, 3), (0, 3, 0), (0, 3, 2), (1, 0, 3),
            (1, 1, 1), (1, 2, 1), (1, 2, 3), (1, 3, 0), (1, 3, 2), (2, 0, 1),
            (2, 0, 3), (2, 1, 1), (2, 1, 3), (2, 2, 0), (2, 3, 3), (3, 0, 0),
            (3, 1, 0), (3, 1, 2), (3, 2, 1), (3, 2, 3),
        ],
    ),
    "threat_block": (
        [
            (0, 1, 2), (0, 2, 0), (0, 2, 2), (0, 3, 1), (1, 0, 0), (1, 0, 2),
            (1, 1, 0), (1, 1, 2), (1, 2, 0), (1, 2, 2), (1, 3, 3), (2, 0, 0),
            (2, 1, 0), (2, 1, 2), (2, 2, 1), (2, 2, 3), (2, 3, 0), (2, 3, 2),
            (3, 0, 1), (3, 0, 3), (3, 1, 1), (3, 1, 3), (3, 2, 0), (3, 2, 2),
        ],
        [
            (0, 0, 0), (0, 0, 2), (0, 1, 1), (0, 2, 1), (0, 2, 3), (0, 3, 0),
            (1, 0, 3), (1, 1, 1), (1, 1, 3), (1, 2, 1), (1, 3, 0), (1, 3, 2),
            (2, 0, 3), (2, 1, 1), (2, 1, 3), (2, 2, 0), (2, 2, 2), (2, 3, 1),
            (3, 0, 0), (3, 1, 0), (3, 1, 2), (3, 2, 1), (3, 2, 3), (3, 3, 2),
        ],
    ),
    "winning_attack": (
        [
            (0, 0, 1), (0, 0, 3), (0, 1, 0), (0, 2, 0), (0, 2, 2), (0, 3, 1),
            (0, 3, 3), (1, 0, 0), (1, 0, 2), (1, 1, 0), (1, 1, 2), (1, 3, 3),
            (2, 0, 0), (2, 0, 2), (2, 1, 0), (2, 1, 2), (2, 2, 1), (2, 2, 3),
            (2, 3, 2), (3, 0, 1), (3, 1, 1), (3, 2, 0), (3, 2, 2), (3, 3, 3),
        ],
        [
            (0, 0, 0), (0, 0, 2), (0, 1, 3), (0, 2, 1), (0, 2, 3), (0, 3, 2),
            (1, 0, 1), (1, 0, 3), (1, 1, 1), (1, 1, 3), (1, 3, 2), (2, 0, 1),
            (2, 1, 1), (2, 2, 0), (2, 2, 2), (2, 3, 1), (2, 3, 3), (3, 0, 0),
            (3, 0, 2), (3, 1, 0), (3, 1, 2), (3, 2, 1), (3, 2, 3), (3, 3, 2),
        ],
    ),
}


def _build_board(case_name: str) -> Board:
    """Create a fresh board for the named test case."""
    first, second = TEST_CASES[case_name]
    board = Board()
    for xyz in first:
        board.place(Coordinate(*xyz), PlayerId.FIRST)
    for xyz in second:
        board.place(Coordinate(*xyz), PlayerId.SECOND)
    return board


def _parse_args() -> argparse.Namespace:
    """Parse benchmark CLI flags."""
    parser = argparse.ArgumentParser(description="Benchmark Cubic search configurations.")
    parser.add_argument("--depth", type=int, action="append", dest="depths")
    parser.add_argument("--time-limit", type=float, default=5.0)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--csv", type=Path, default=None)
    args = parser.parse_args()
    if not args.depths:
        args.depths = list(DEFAULT_DEPTHS)
    if args.time_limit is not None and args.time_limit <= 0:
        args.time_limit = None
    return args


def main() -> None:
    """Run all configurations across all test cases and print/save results."""
    args = _parse_args()
    random.seed(args.seed)

    rules = RulesEngine()
    hf1 = OpenLinesHeuristic(rules)
    hf2 = PositionalHeuristic(rules)
    orderer = CenterFirstOrderer(rules)
    configs = [
        ("MM+HF1", "HF1", "None", MinimaxSearch(rules, hf1)),
        ("MM+HF2", "HF2", "None", MinimaxSearch(rules, hf2)),
        ("AB+HF1", "HF1", "None", AlphaBetaSearch(rules, hf1)),
        ("AB+HF2", "HF2", "None", AlphaBetaSearch(rules, hf2)),
        ("AB+HF1+Order", "HF1", "CenterFirst", AlphaBetaSearch(rules, hf1, orderer)),
        ("AB+HF2+Order", "HF2", "CenterFirst", AlphaBetaSearch(rules, hf2, orderer)),
    ]

    header = (
        f"{'case':<15}{'config':<14}{'depth':>6}{'reached':>8}"
        f"{'move':>11}{'score':>12}{'nodes':>9}{'pruned':>9}{'ratio':>8}{'time(s)':>9}"
    )
    print(header)
    rows: list[list[object]] = []
    for case_name in TEST_CASES:
        for depth in args.depths:
            for name, heuristic_name, order_name, search in configs:
                start = time.perf_counter()
                result = search.find_best_move(
                    _build_board(case_name),
                    PlayerId.FIRST,
                    SearchConfig(depth, args.time_limit),
                )
                elapsed = time.perf_counter() - start
                stats = result.statistics
                ratio = (
                    stats.nodes_pruned / stats.nodes_visited
                    if stats.nodes_visited > 0
                    else 0.0
                )
                c = result.best_move.coordinate
                move_str = f"({c.x},{c.y},{c.z})"
                print(
                    f"{case_name:<15}{name:<14}{depth:>6}{stats.depth_reached:>8}"
                    f"{move_str:>11}{result.score:>12.1f}"
                    f"{stats.nodes_visited:>9}{stats.nodes_pruned:>9}{ratio:>8.2f}{elapsed:>9.3f}"
                )
                rows.append([
                    case_name, name, heuristic_name, order_name,
                    depth, stats.depth_reached, move_str,
                    f"{result.score:.1f}", stats.nodes_visited, stats.nodes_pruned,
                    f"{ratio:.4f}", f"{elapsed:.3f}",
                ])

    if args.csv is not None:
        args.csv.parent.mkdir(parents=True, exist_ok=True)
        with args.csv.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "case", "config", "heuristic", "ordering", "requested_depth",
                "depth_reached", "best_move", "score", "nodes_visited",
                "nodes_pruned", "pruning_ratio", "time_s",
            ])
            writer.writerows(rows)


if __name__ == "__main__":
    main()

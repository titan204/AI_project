"""Composition root: the only place that builds and wires concrete classes (M4)."""
from __future__ import annotations

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import Coordinate, GameStatus, Move, PlayerId
from cubic.engine.heuristics.composite import WeightedSumHeuristic
from cubic.engine.heuristics.open_lines import OpenLinesHeuristic
from cubic.engine.heuristics.positional import PositionalHeuristic
from cubic.engine.search.alpha_beta import AlphaBetaSearch
from cubic.engine.search.minimax import MinimaxSearch
from cubic.engine.search.models import SearchConfig, SearchResult
from cubic.engine.search.move_ordering import CenterFirstOrderer
from cubic.game.agents import AIAgent, HumanAgent
from cubic.game.controller import GameController
from cubic.ui.contracts import GameWindowClosed
from cubic.ui.tk.view import TkGameView

AI_PLAYER = PlayerId.SECOND
AI_MAX_DEPTH = 4
AI_TIME_LIMIT_SECONDS = 3.0


def build_heuristics(rules: RulesEngine) -> dict[str, object]:
    """Create the selectable heuristic options (Both, HF1, HF2)."""
    open_lines = OpenLinesHeuristic(rules)
    positional = PositionalHeuristic(rules)
    return {
        "Both (OpenLines + Positional)": WeightedSumHeuristic(
            [(open_lines, 1.0), (positional, 1.0)]
        ),
        "OpenLines (HF1)": open_lines,
        "Positional (HF2)": positional,
    }


def build_searches(rules: RulesEngine, heuristic: object) -> dict[str, object]:
    """Create the selectable search algorithms (Alpha-Beta+Order, Alpha-Beta, Minimax)."""
    return {
        "Alpha-Beta + Order": AlphaBetaSearch(rules, heuristic, CenterFirstOrderer(rules)),
        "Alpha-Beta": AlphaBetaSearch(rules, heuristic),
        "Minimax": MinimaxSearch(rules, heuristic),
    }


class _SelectableOption:
    """Holds named concrete implementations and tracks the active key."""

    def __init__(self, options: dict[str, object], default_name: str) -> None:
        """Store named implementations and activate `default_name`."""
        if default_name not in options:
            raise ValueError(f"unknown option: {default_name}")
        self._options = dict(options)
        self._current = default_name

    @property
    def current(self) -> str:
        """Name of the currently active option."""
        return self._current

    def select(self, name: str) -> None:
        """Switch the active option by name."""
        if name not in self._options:
            raise ValueError(f"unknown option: {name}")
        self._current = name

    def _active(self) -> object:
        """Return the active implementation."""
        return self._options[self._current]


class SelectableHeuristic(_SelectableOption):
    """Delegates evaluation to whichever heuristic option is currently active."""

    def evaluate(self, board: Board, perspective: PlayerId) -> float:
        """Evaluate `board` using the active heuristic."""
        return self._active().evaluate(board, perspective)  # type: ignore[attr-defined]


class SelectableSearch(_SelectableOption):
    """Delegates search to whichever algorithm option is currently active."""

    def find_best_move(
        self, board: Board, player: PlayerId, config: SearchConfig
    ) -> SearchResult:
        """Run `find_best_move` on the active search algorithm."""
        return self._active().find_best_move(board, player, config)  # type: ignore[attr-defined]


def _winning_cells(rules: RulesEngine, board: Board, winner: PlayerId | None) -> list[Coordinate]:
    """Cells of the first line fully owned by the winner, or [] if none."""
    if winner is None:
        return []
    for line in rules.winning_lines():
        if all(board.get(c) is winner for c in line):
            return list(line)
    return []


def run() -> None:
    """Build the application and run games until the window is closed."""
    rules = RulesEngine()
    board = Board()
    heuristic_options = build_heuristics(rules)
    heuristic = SelectableHeuristic(heuristic_options, next(iter(heuristic_options)))
    search_options = build_searches(rules, heuristic)
    search = SelectableSearch(search_options, next(iter(search_options)))
    view = TkGameView(
        heuristic_options=list(heuristic_options),
        on_heuristic_change=heuristic.select,
        algorithm_options=list(search_options),
        on_algorithm_change=search.select,
    )
    human = HumanAgent(view.request_human_move)
    ai = AIAgent(search, SearchConfig(AI_MAX_DEPTH, AI_TIME_LIMIT_SECONDS))

    def on_move(move: Move, result: SearchResult | None) -> None:
        view.render_board(board)
        if result is not None:
            view.show_ai_decision(move, result)

    controller = GameController(
        board,
        rules,
        {PlayerId.FIRST: human, PlayerId.SECOND: ai},
        on_move=on_move,
    )
    try:
        while True:
            view.render_board(board)
            status = GameStatus.IN_PROGRESS
            while status is GameStatus.IN_PROGRESS:
                if controller.current_player is AI_PLAYER:
                    view.set_message("AI is thinking...")
                else:
                    view.set_message("Your turn")
                status = controller.play_turn()
            winner = rules.winner(board)
            view.show_status(status, winner)
            view.highlight_cells(_winning_cells(rules, board, winner))
            if not view.wait_for_new_game_or_close():
                break
            controller.reset()
    except GameWindowClosed:
        pass

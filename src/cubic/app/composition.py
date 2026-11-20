"""Composition root: the only place that builds and wires concrete classes (M4)."""
from __future__ import annotations

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import Coordinate, GameStatus, Move, PlayerId
from cubic.engine.heuristics.composite import WeightedSumHeuristic
from cubic.engine.heuristics.open_lines import OpenLinesHeuristic
from cubic.engine.heuristics.positional import PositionalHeuristic
from cubic.engine.search.alpha_beta import AlphaBetaSearch
from cubic.engine.search.models import SearchConfig, SearchResult
from cubic.engine.search.move_ordering import CenterFirstOrderer
from cubic.game.agents import AIAgent, HumanAgent
from cubic.game.controller import GameController
from cubic.ui.contracts import GameWindowClosed
from cubic.ui.tk.view import TkGameView

AI_PLAYER = PlayerId.SECOND
AI_MAX_DEPTH = 4
AI_TIME_LIMIT_SECONDS = 3.0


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
    heuristic = WeightedSumHeuristic(
        [(OpenLinesHeuristic(rules), 1.0), (PositionalHeuristic(rules), 1.0)]
    )
    search = AlphaBetaSearch(rules, heuristic, CenterFirstOrderer(rules))
    view = TkGameView()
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

from __future__ import annotations

from typing import Callable, Sequence
import tkinter as tk

from cubic.domain.board import Board
from cubic.domain.types import BOARD_SIZE, Coordinate, GameStatus, Move, PlayerId
from cubic.engine.search.models import SearchResult
from cubic.ui.contracts import GameWindowClosed
from cubic.ui.tk import theme
from cubic.ui.tk.board_widget import BoardWidget
from cubic.ui.tk.decision_panel import DecisionPanel


class TkGameView:
    def __init__(
        self,
        root: object | None = None,
        heuristic_options: Sequence[str] = (),
        on_heuristic_change: Callable[[str], None] | None = None,
        algorithm_options: Sequence[str] = (),
        on_algorithm_change: Callable[[str], None] | None = None,
    ) -> None:
        self._root = root if root is not None else tk.Tk()
        self._root.title("Cubic Player - 4x4x4 Tic-Tac-Toe")
        self._root.configure(background=theme.BACKGROUND)
        self._root.resizable(False, False)

        self._closed = False
        self._pending: Coordinate | None = None
        self._click_var = tk.IntVar(master=self._root, value=0)
        self._new_game_var = tk.IntVar(master=self._root, value=0)
        self._selector_vars: list[tk.StringVar] = []

        top = tk.Frame(self._root, background=theme.BACKGROUND)
        top.pack(padx=10, pady=(10, 4))
        self._board_widget = BoardWidget(top, self._on_cell_click)
        self._board_widget.pack(side="left")
        self._panel = DecisionPanel(top)
        self._panel.frame.pack(side="left", fill="y", padx=(10, 0))

        bottom = tk.Frame(self._root, background=theme.BACKGROUND)
        bottom.pack(fill="x", padx=10, pady=(4, 10))
        self._message = tk.Label(
            bottom, text="", anchor="w", background=theme.BACKGROUND,
            foreground=theme.TITLE_COLOR, font=("Segoe UI", 12),
        )
        self._message.pack(side="left", fill="x", expand=True)
        self._new_game_button = tk.Button(
            bottom, text="New Game", state="disabled", command=self._on_new_game
        )
        self._new_game_button.pack(side="right")
        self._add_selector(bottom, "Heuristic:", heuristic_options, on_heuristic_change)
        self._add_selector(bottom, "Algorithm:", algorithm_options, on_algorithm_change)

        self._root.protocol("WM_DELETE_WINDOW", self._on_close)
        self._refresh()

    def _refresh(self) -> None:
        if self._closed:
            return
        try:
            self._root.update_idletasks()
            self._root.update()
        except tk.TclError:
            self._closed = True

    def _wait(self, var: tk.IntVar) -> None:
        if self._closed:
            raise GameWindowClosed()
        try:
            self._root.wait_variable(var)
        except tk.TclError:
            self._closed = True
        if self._closed:
            raise GameWindowClosed()

    def _bump(self, var: tk.IntVar) -> None:
        var.set(var.get() + 1)

    def _on_cell_click(self, coordinate: Coordinate) -> None:
        self._pending = coordinate
        self._bump(self._click_var)

    def _add_selector(
        self,
        parent: tk.Frame,
        label_text: str,
        options: Sequence[str],
        on_change: Callable[[str], None] | None,
    ) -> None:
        """Pack a labeled dropdown option menu on the right side of `parent`."""
        if not options:
            return
        var = tk.StringVar(master=self._root, value=options[0])
        self._selector_vars.append(var)
        menu = tk.OptionMenu(
            parent,
            var,
            *options,
            command=lambda choice: on_change(choice) if on_change is not None else None,
        )
        menu.configure(
            background=theme.CELL_FILL,
            foreground=theme.TITLE_COLOR,
            highlightthickness=0,
            font=("Segoe UI", 10),
        )
        menu.pack(side="right", padx=(0, 12))
        tk.Label(
            parent,
            text=label_text,
            background=theme.BACKGROUND,
            foreground=theme.TITLE_COLOR,
            font=("Segoe UI", 10, "bold"),
        ).pack(side="right", padx=(8, 4))

    def _on_new_game(self) -> None:
        self._bump(self._new_game_var)

    def _on_close(self) -> None:
        self._closed = True
        try:
            self._bump(self._click_var)
            self._bump(self._new_game_var)
            self._root.destroy()
        except tk.TclError:
            pass

    @staticmethod
    def _is_empty(board: Board) -> bool:
        return all(
            board.get(Coordinate(x, y, z)) is None
            for z in range(BOARD_SIZE)
            for y in range(BOARD_SIZE)
            for x in range(BOARD_SIZE)
        )

    def render_board(self, board: Board) -> None:
        if self._closed:
            return
        if self._is_empty(board):
            self._board_widget.set_last_move(None)
            self._board_widget.clear_highlights()
            self._panel.clear()
        self._board_widget.render(board)
        self._refresh()

    def request_human_move(self, board: Board, player: PlayerId) -> Move:
        self._pending = None
        self._board_widget.set_interactive(True)
        try:
            self._wait(self._click_var)
        finally:
            if not self._closed:
                self._board_widget.set_interactive(False)
        coordinate = self._pending
        if coordinate is None:
            raise GameWindowClosed()
        self._board_widget.set_last_move(coordinate)
        return Move(player, coordinate)

    def show_ai_decision(self, move: Move, result: SearchResult) -> None:
        if self._closed:
            return
        self._board_widget.set_last_move(move.coordinate)
        self._panel.show(move, result)
        self._refresh()

    def show_status(self, status: GameStatus, winner: PlayerId | None) -> None:
        if status is GameStatus.WON:
            symbol = "X" if winner is PlayerId.FIRST else "O"
            self.set_message(f"Game over: {symbol} wins!")
        elif status is GameStatus.DRAW:
            self.set_message("Game over: draw")
        else:
            self.set_message("")

    def set_message(self, text: str) -> None:
        if self._closed:
            return
        self._message.configure(text=text)
        self._refresh()

    def highlight_cells(self, coords: list[Coordinate]) -> None:
        if self._closed:
            return
        self._board_widget.highlight_cells(coords)
        self._refresh()

    def wait_for_new_game_or_close(self) -> bool:
        if self._closed:
            return False
        self._new_game_button.configure(state="normal")
        try:
            self._wait(self._new_game_var)
        except GameWindowClosed:
            return False
        self._new_game_button.configure(state="disabled")
        self.set_message("")
        return True
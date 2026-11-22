from __future__ import annotations

import tkinter as tk

from cubic.domain.types import Move, PlayerId
from cubic.engine.search.models import SearchResult
from cubic.ui.tk import theme

_MAX_VARIATION_MOVES = 5


def _format_coordinate(move: Move) -> str:
    c = move.coordinate
    return f"Layer {c.z + 1}, row {c.y + 1}, col {c.x + 1}"


def _format_short(move: Move) -> str:
    c = move.coordinate
    symbol = "X" if move.player is PlayerId.FIRST else "O"
    return f"{symbol} L{c.z + 1}R{c.y + 1}C{c.x + 1}"


def format_decision(move: Move, result: SearchResult) -> list[tuple[str, str]]:
    stats = result.statistics
    variation = result.principal_variation[:_MAX_VARIATION_MOVES]
    expected = " > ".join(_format_short(m) for m in variation) if variation else "-"
    return [
        ("Chosen move", _format_coordinate(move)),
        ("Score", f"{result.score:.1f}"),
        ("Depth reached", str(stats.depth_reached)),
        ("Nodes visited", f"{stats.nodes_visited:,}"),
        ("Nodes pruned", f"{stats.nodes_pruned:,}"),
        ("Time", f"{stats.elapsed_seconds:.2f} s"),
        ("Expected line", expected),
    ]


class DecisionPanel:
    def __init__(self, parent: object) -> None:
        self.frame = tk.LabelFrame(
            parent,
            text="AI decision",
            background=theme.BACKGROUND,
            foreground=theme.TITLE_COLOR,
            font=theme.TITLE_FONT,
            padx=10,
            pady=8,
        )
        self._placeholder = tk.Label(
            self.frame,
            text="No AI move yet",
            background=theme.BACKGROUND,
            foreground=theme.CELL_BORDER,
        )
        self._placeholder.grid(row=0, column=0, sticky="w")
        self._widgets: list[tk.Widget] = []

    def show(self, move: Move, result: SearchResult) -> None:
        self.clear()
        self._placeholder.grid_remove()
        for row, (label, value) in enumerate(format_decision(move, result)):
            name = tk.Label(
                self.frame, text=f"{label}:", anchor="w",
                background=theme.BACKGROUND, foreground=theme.TITLE_COLOR,
                font=("Segoe UI", 10, "bold"),
            )
            val = tk.Label(
                self.frame, text=value, anchor="w", justify="left", wraplength=210,
                background=theme.BACKGROUND, foreground=theme.TITLE_COLOR,
                font=("Segoe UI", 10),
            )
            name.grid(row=row, column=0, sticky="nw", padx=(0, 8), pady=2)
            val.grid(row=row, column=1, sticky="w", pady=2)
            self._widgets.extend([name, val])

    def clear(self) -> None:
        for widget in self._widgets:
            widget.destroy()
        self._widgets = []
        self._placeholder.grid()
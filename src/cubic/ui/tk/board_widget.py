"""Draws the 4 layers of the grid and reports clicks (M5). Layout math lives in layout.py."""
from __future__ import annotations

from typing import Callable, Iterable, Optional

from cubic.domain.board import Board
from cubic.domain.types import Coordinate


class BoardWidget:
    def __init__(self, parent: object, on_cell_click: Callable[[Coordinate], None]) -> None:
        raise NotImplementedError("BoardWidget.__init__: not implemented (team task)")

    def render(self, board: Board) -> None:
        raise NotImplementedError("BoardWidget.render: not implemented (team task)")

    def set_interactive(self, enabled: bool) -> None:
        raise NotImplementedError("BoardWidget.set_interactive: not implemented (team task)")

    def set_last_move(self, coord: Optional[Coordinate]) -> None:
        raise NotImplementedError("BoardWidget.set_last_move: not implemented (team task)")

    def highlight_cells(self, coords: Iterable[Coordinate]) -> None:
        raise NotImplementedError("BoardWidget.highlight_cells: not implemented (team task)")

    def clear_highlights(self) -> None:
        raise NotImplementedError("BoardWidget.clear_highlights: not implemented (team task)")

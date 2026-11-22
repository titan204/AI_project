"""Canvas widget that draws the four 4x4 layers and reports cell clicks."""
from __future__ import annotations

import tkinter as tk
from typing import Callable, Iterable

from cubic.domain.board import Board
from cubic.domain.types import Coordinate, PlayerId
from cubic.ui.tk import theme
from cubic.ui.tk.layout import (
    SIZE,
    BoardGeometry,
    canvas_size,
    cell_at_pixel,
    cell_origin,
    layer_title_center,
)


class BoardWidget(tk.Canvas):
    """Draws the 3D board, marks the last move and win line, and reports clicks."""

    def __init__(self, parent: tk.Misc, on_cell_click: Callable[[Coordinate], None]) -> None:
        """Create the canvas sized for the default geometry."""
        self._geometry = BoardGeometry()
        width, height = canvas_size(self._geometry)
        super().__init__(
            parent,
            width=width,
            height=height,
            background=theme.BACKGROUND,
            highlightthickness=0,
        )
        self._on_cell_click = on_cell_click
        self._state: dict[Coordinate, PlayerId | None] = {}
        self._interactive = False
        self._last_move: Coordinate | None = None
        self._highlights: frozenset[Coordinate] = frozenset()
        self._hover: Coordinate | None = None
        self.bind("<Button-1>", self._on_click)
        self.bind("<Motion>", self._on_motion)
        self.bind("<Leave>", self._on_leave)
        self.render(Board())

    def render(self, board: Board) -> None:
        """Snapshot the board state and redraw everything."""
        self._state = {
            coordinate: board.get(coordinate) for coordinate in self._all_coordinates()
        }
        self._redraw()

    def set_interactive(self, enabled: bool) -> None:
        """Allow or block clicks and hover feedback."""
        self._interactive = enabled
        if not enabled:
            self._hover = None
        self._redraw()

    def set_last_move(self, coordinate: Coordinate | None) -> None:
        """Mark the most recent move (or clear the mark with None)."""
        self._last_move = coordinate
        self._redraw()

    def highlight_cells(self, coordinates: Iterable[Coordinate]) -> None:
        """Highlight cells, e.g. the winning line."""
        self._highlights = frozenset(coordinates)
        self._redraw()

    def clear_highlights(self) -> None:
        """Remove all highlights."""
        self._highlights = frozenset()
        self._redraw()

    @staticmethod
    def _all_coordinates() -> list[Coordinate]:
        """Every cell of the board, in flat-index order."""
        return [
            Coordinate(x, y, z)
            for z in range(SIZE)
            for y in range(SIZE)
            for x in range(SIZE)
        ]

    def _coordinate_from_event(self, event: tk.Event) -> Coordinate | None:
        """Translate a mouse event into a cell (accounts for canvas scrolling)."""
        return cell_at_pixel(self._geometry, self.canvasx(event.x), self.canvasy(event.y))

    def _on_click(self, event: tk.Event) -> None:
        """Report a click only if interactive and the cell is empty."""
        if not self._interactive:
            return
        coordinate = self._coordinate_from_event(event)
        if coordinate is None or self._state.get(coordinate) is not None:
            return
        self._on_cell_click(coordinate)

    def _on_motion(self, event: tk.Event) -> None:
        """Track hover over empty cells while interactive."""
        if not self._interactive:
            return
        coordinate = self._coordinate_from_event(event)
        if coordinate is not None and self._state.get(coordinate) is not None:
            coordinate = None
        if coordinate != self._hover:
            self._hover = coordinate
            self._redraw()

    def _on_leave(self, _event: tk.Event) -> None:
        """Clear hover when the mouse leaves the canvas."""
        if self._hover is not None:
            self._hover = None
            self._redraw()

    def _redraw(self) -> None:
        """Clear the canvas and draw titles and all cells."""
        self.delete("all")
        for z in range(SIZE):
            cx, cy = layer_title_center(self._geometry, z)
            self.create_text(
                cx, cy, text=f"Layer {z + 1}", font=theme.TITLE_FONT, fill=theme.TITLE_COLOR
            )
        for coordinate in self._all_coordinates():
            self._draw_cell(coordinate)

    def _draw_cell(self, coordinate: Coordinate) -> None:
        """Draw one cell background, then its marker if occupied."""
        left, top = cell_origin(self._geometry, coordinate)
        size = self._geometry.cell_size
        fill, border, border_width = theme.CELL_FILL, theme.CELL_BORDER, theme.BORDER_WIDTH
        if coordinate == self._hover:
            fill = theme.CELL_HOVER
        if coordinate == self._last_move:
            fill, border = theme.LAST_MOVE_FILL, theme.LAST_MOVE_BORDER
            border_width = theme.HIGHLIGHT_BORDER_WIDTH
        if coordinate in self._highlights:
            fill, border = theme.HIGHLIGHT_FILL, theme.HIGHLIGHT_BORDER
            border_width = theme.HIGHLIGHT_BORDER_WIDTH
        self.create_rectangle(
            left, top, left + size, top + size, fill=fill, outline=border, width=border_width
        )
        player = self._state.get(coordinate)
        if player is not None:
            self._draw_marker(left, top, player)

    def _draw_marker(self, left: int, top: int, player: PlayerId) -> None:
        """Draw X (crossed lines) for FIRST and O (circle) for SECOND."""
        pad = theme.MARKER_PADDING
        right = left + self._geometry.cell_size - pad
        bottom = top + self._geometry.cell_size - pad
        left, top = left + pad, top + pad
        color = theme.PLAYER_COLORS[player]
        if player is PlayerId.FIRST:
            self.create_line(left, top, right, bottom, fill=color, width=theme.MARKER_WIDTH)
            self.create_line(left, bottom, right, top, fill=color, width=theme.MARKER_WIDTH)
        else:
            self.create_oval(
                left, top, right, bottom, outline=color, width=theme.MARKER_WIDTH
            )

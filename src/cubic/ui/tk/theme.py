"""Colors and fonts for the Tk UI (constants only)."""
from __future__ import annotations

from cubic.domain.types import PlayerId

BACKGROUND = "#f3f5f7"
CELL_FILL = "#ffffff"
CELL_BORDER = "#9fb0bf"
CELL_HOVER = "#e2f3f0"
LAST_MOVE_FILL = "#fdf1dc"
LAST_MOVE_BORDER = "#d98a00"
HIGHLIGHT_FILL = "#c9efe8"
HIGHLIGHT_BORDER = "#0f7b6c"
TITLE_COLOR = "#1b2733"

PLAYER_COLORS: dict[PlayerId, str] = {
    PlayerId.FIRST: "#c0392b",
    PlayerId.SECOND: "#1f6fb2",
}

TITLE_FONT = ("Segoe UI", 11, "bold")
MARKER_WIDTH = 4
MARKER_PADDING = 11
BORDER_WIDTH = 1
HIGHLIGHT_BORDER_WIDTH = 3

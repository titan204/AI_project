"""Pure pixel geometry for the 4-layer board (no tkinter, fully testable)."""
from __future__ import annotations

from dataclasses import dataclass

from cubic.domain.types import Coordinate

SIZE = 4


@dataclass(frozen=True)
class BoardGeometry:
    """Sizes in pixels; the four 4x4 layers are laid out side by side."""

    cell_size: int = 52
    cell_gap: int = 4
    layer_gap: int = 28
    margin: int = 16
    title_height: int = 28


def layer_width(geometry: BoardGeometry) -> int:
    """Width of one 4x4 layer including the gaps between its cells."""
    return SIZE * geometry.cell_size + (SIZE - 1) * geometry.cell_gap


def layer_origin_x(geometry: BoardGeometry, z: int) -> int:
    """Left pixel of layer ``z``."""
    return geometry.margin + z * (layer_width(geometry) + geometry.layer_gap)


def grid_top(geometry: BoardGeometry) -> int:
    """Top pixel of the cell grid (below the layer titles)."""
    return geometry.margin + geometry.title_height


def canvas_size(geometry: BoardGeometry) -> tuple[int, int]:
    """Total (width, height) needed to draw all four layers."""
    width = 2 * geometry.margin + SIZE * layer_width(geometry) + (SIZE - 1) * geometry.layer_gap
    height = grid_top(geometry) + layer_width(geometry) + geometry.margin
    return width, height


def cell_origin(geometry: BoardGeometry, coordinate: Coordinate) -> tuple[int, int]:
    """Top-left pixel of the cell at ``coordinate``."""
    step = geometry.cell_size + geometry.cell_gap
    px = layer_origin_x(geometry, coordinate.z) + coordinate.x * step
    py = grid_top(geometry) + coordinate.y * step
    return px, py


def layer_title_center(geometry: BoardGeometry, z: int) -> tuple[int, int]:
    """Pixel center where the title of layer ``z`` is drawn."""
    return (
        layer_origin_x(geometry, z) + layer_width(geometry) // 2,
        geometry.margin + geometry.title_height // 2,
    )


def _axis_index(offset: int, geometry: BoardGeometry) -> int | None:
    """Map an offset inside a layer to 0..3, or None when it is in a gap/outside."""
    if offset < 0:
        return None
    step = geometry.cell_size + geometry.cell_gap
    index, rest = divmod(offset, step)
    if index >= SIZE or rest >= geometry.cell_size:
        return None
    return index


def cell_at_pixel(geometry: BoardGeometry, px: float, py: float) -> Coordinate | None:
    """Return the cell under the pixel, or None for gaps, titles and margins."""
    px_i, py_i = int(px // 1), int(py // 1)
    layer_step = layer_width(geometry) + geometry.layer_gap
    rel_x = px_i - geometry.margin
    if rel_x < 0:
        return None
    z, in_layer_x = divmod(rel_x, layer_step)
    if z >= SIZE or in_layer_x >= layer_width(geometry):
        return None
    x = _axis_index(in_layer_x, geometry)
    y = _axis_index(py_i - grid_top(geometry), geometry)
    if x is None or y is None:
        return None
    return Coordinate(x, y, z)

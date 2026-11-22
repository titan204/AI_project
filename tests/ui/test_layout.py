"""Tests for the pure board layout (no Tk window is opened)."""
from __future__ import annotations

import itertools

import pytest

from cubic.domain.types import Coordinate
from cubic.ui.tk.layout import (
    BoardGeometry,
    canvas_size,
    cell_at_pixel,
    cell_origin,
    layer_title_center,
)

GEOMETRY = BoardGeometry()
ALL = [Coordinate(x, y, z) for z in range(4) for y in range(4) for x in range(4)]


def test_all_cells_count() -> None:
    assert len(ALL) == 64


@pytest.mark.parametrize("coordinate", ALL)
def test_round_trip_origin_center_and_corners(coordinate: Coordinate) -> None:
    left, top = cell_origin(GEOMETRY, coordinate)
    size = GEOMETRY.cell_size
    assert cell_at_pixel(GEOMETRY, left, top) == coordinate
    assert cell_at_pixel(GEOMETRY, left + size // 2, top + size // 2) == coordinate
    assert cell_at_pixel(GEOMETRY, left + size - 1, top + size - 1) == coordinate


def test_gap_between_cells_is_none() -> None:
    left, top = cell_origin(GEOMETRY, Coordinate(0, 0, 0))
    gap_x = left + GEOMETRY.cell_size + GEOMETRY.cell_gap // 2
    assert cell_at_pixel(GEOMETRY, gap_x, top + 5) is None
    gap_y = top + GEOMETRY.cell_size + GEOMETRY.cell_gap // 2
    assert cell_at_pixel(GEOMETRY, left + 5, gap_y) is None


def test_gap_between_layers_is_none() -> None:
    left, top = cell_origin(GEOMETRY, Coordinate(3, 0, 0))
    gap_x = left + GEOMETRY.cell_size + GEOMETRY.layer_gap // 2
    assert cell_at_pixel(GEOMETRY, gap_x, top + 5) is None


def test_margin_title_and_outside_are_none() -> None:
    left, top = cell_origin(GEOMETRY, Coordinate(0, 0, 0))
    assert cell_at_pixel(GEOMETRY, 0, 0) is None
    assert cell_at_pixel(GEOMETRY, left + 5, top - 1) is None
    width, height = canvas_size(GEOMETRY)
    assert cell_at_pixel(GEOMETRY, width + 10, top + 5) is None
    assert cell_at_pixel(GEOMETRY, left + 5, height + 10) is None
    assert cell_at_pixel(GEOMETRY, -5, -5) is None


def test_layers_are_side_by_side_in_order() -> None:
    xs = [cell_origin(GEOMETRY, Coordinate(0, 0, z))[0] for z in range(4)]
    assert xs == sorted(xs) and len(set(xs)) == 4
    ys = {cell_origin(GEOMETRY, Coordinate(0, 0, z))[1] for z in range(4)}
    assert len(ys) == 1


def test_cells_do_not_overlap() -> None:
    size = GEOMETRY.cell_size
    rects = [(*cell_origin(GEOMETRY, c),) for c in ALL]
    for (ax, ay), (bx, by) in itertools.combinations(rects, 2):
        assert ax + size <= bx or bx + size <= ax or ay + size <= by or by + size <= ay


def test_canvas_fits_every_cell() -> None:
    width, height = canvas_size(GEOMETRY)
    size = GEOMETRY.cell_size
    for coordinate in ALL:
        left, top = cell_origin(GEOMETRY, coordinate)
        assert 0 <= left and left + size <= width
        assert 0 <= top and top + size <= height


def test_x_is_column_y_is_row() -> None:
    base = cell_origin(GEOMETRY, Coordinate(0, 0, 0))
    right = cell_origin(GEOMETRY, Coordinate(1, 0, 0))
    down = cell_origin(GEOMETRY, Coordinate(0, 1, 0))
    assert right[0] > base[0] and right[1] == base[1]
    assert down[1] > base[1] and down[0] == base[0]


def test_custom_geometry_round_trip() -> None:
    geometry = BoardGeometry(cell_size=30, cell_gap=2, layer_gap=10, margin=5, title_height=12)
    for coordinate in ALL:
        left, top = cell_origin(geometry, coordinate)
        assert cell_at_pixel(geometry, left + 1, top + 1) == coordinate


def test_title_centers_are_above_grid() -> None:
    top = cell_origin(GEOMETRY, Coordinate(0, 0, 0))[1]
    for z in range(4):
        assert layer_title_center(GEOMETRY, z)[1] < top

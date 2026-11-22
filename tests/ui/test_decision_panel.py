from cubic.domain.types import Coordinate, Move, PlayerId
from cubic.engine.search.models import SearchResult, SearchStatistics
from cubic.ui.tk.decision_panel import format_decision


def _result(variation=None):
    return SearchResult(
        best_move=Move(PlayerId.SECOND, Coordinate(0, 1, 2)),
        score=12.5,
        statistics=SearchStatistics(
            nodes_visited=1234, nodes_pruned=567, elapsed_seconds=0.256, depth_reached=3
        ),
        principal_variation=variation or [],
    )


def test_format_decision_rows():
    move = Move(PlayerId.SECOND, Coordinate(0, 1, 2))
    rows = dict(format_decision(move, _result()))
    assert rows["Chosen move"] == "Layer 3, row 2, col 1"
    assert rows["Score"] == "12.5"
    assert rows["Depth reached"] == "3"
    assert rows["Nodes visited"] == "1,234"
    assert rows["Nodes pruned"] == "567"
    assert rows["Time"] == "0.26 s"
    assert rows["Expected line"] == "-"


def test_expected_line_is_capped_at_five_moves():
    move = Move(PlayerId.SECOND, Coordinate(0, 0, 0))
    variation = [Move(PlayerId.FIRST, Coordinate(i % 4, 0, 0)) for i in range(8)]
    rows = dict(format_decision(move, _result(variation)))
    assert rows["Expected line"].count(">") == 4
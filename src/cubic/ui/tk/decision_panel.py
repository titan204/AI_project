"""Panel explaining the AI decision (M6)."""
from __future__ import annotations

from cubic.domain.types import Move
from cubic.engine.search.models import SearchResult


def format_decision(move: Move, result: SearchResult) -> list[tuple[str, str]]:
    """Pure function: (label, value) rows to display."""
    raise NotImplementedError("format_decision: not implemented (team task)")


class DecisionPanel:
    def __init__(self, parent: object) -> None:
        raise NotImplementedError("DecisionPanel.__init__: not implemented (team task)")

    def show(self, move: Move, result: SearchResult) -> None:
        raise NotImplementedError("DecisionPanel.show: not implemented (team task)")

    def clear(self) -> None:
        raise NotImplementedError("DecisionPanel.clear: not implemented (team task)")

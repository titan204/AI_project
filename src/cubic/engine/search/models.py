"""Data carried in and out of a search (definitions only)."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from cubic.domain.types import Move


@dataclass(frozen=True)
class SearchConfig:
    """Search limits. Concrete default values are the team's decision."""

    max_depth: int
    time_limit_seconds: Optional[float]


@dataclass
class SearchStatistics:
    """Counters supporting the 'optimisation' and documentation requirements."""

    nodes_visited: int
    nodes_pruned: int
    elapsed_seconds: float
    depth_reached: int
    cutoffs: int = 0


@dataclass
class SearchResult:
    """Chosen move plus data the UI needs to explain the AI's decision."""

    best_move: Move
    score: float
    statistics: SearchStatistics
    principal_variation: list[Move] = field(default_factory=list)

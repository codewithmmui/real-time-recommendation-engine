from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class RecommendationContext:
    device: str | None = None
    region: str | None = None
    page_type: str | None = None
    session_id: str | None = None
    time_of_day: str | None = None
    blocked_categories: set[str] = field(default_factory=set)


@dataclass(slots=True)
class Candidate:
    item_id: str
    score: float
    source: str
    sources: set[str] = field(default_factory=set)
    retrieval_scores: dict[str, float] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.sources.add(self.source)
        self.retrieval_scores[self.source] = self.score

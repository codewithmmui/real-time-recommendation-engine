from typing import Protocol

from recommendation.core.types import Candidate, RecommendationContext


class CandidateGenerator(Protocol):
    def generate(
        self, user_id: str, context: RecommendationContext, limit: int
    ) -> list[Candidate]: ...

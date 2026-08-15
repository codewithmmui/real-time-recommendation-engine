from __future__ import annotations

import time
import uuid
from dataclasses import dataclass

from recommendation.core.types import RecommendationContext
from recommendation.experimentation.assignments import assign_variant
from recommendation.inference.filtering import filter_candidates
from recommendation.ranking.reranker import diversify
from recommendation.retrieval.base import CandidateGenerator
from recommendation.retrieval.merger import merge_candidates


@dataclass
class RecommendationService:
    generators: list[CandidateGenerator]
    model_version: str = "demo-v1"

    def recommend(self, user_id: str, k: int, context: RecommendationContext) -> dict[str, object]:
        started = time.perf_counter()
        candidates = merge_candidates(
            [g.generate(user_id, context, max(k * 5, 50)) for g in self.generators]
        )
        filtered = filter_candidates(candidates, context)
        ranked = diversify(filtered, k)
        variant = assign_variant("ranking_v2", user_id)
        return {
            "user_id": user_id,
            "recommendations": [
                {
                    "item_id": c.item_id,
                    "score": round(c.score, 6),
                    "rank": rank,
                    "sources": sorted(c.sources),
                }
                for rank, c in enumerate(ranked, 1)
            ],
            "model_version": self.model_version,
            "experiment": {"name": "ranking_v2", "variant": variant},
            "request_id": str(uuid.uuid4()),
            "latency_ms": round((time.perf_counter() - started) * 1000, 3),
        }

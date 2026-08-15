from __future__ import annotations

import pandas as pd

from recommendation.core.types import Candidate, RecommendationContext


class PopularityGenerator:
    def __init__(
        self, items: pd.DataFrame, events: pd.DataFrame, source: str = "popularity"
    ) -> None:
        scored = events.groupby("item_id").size().rename("score")
        self.items = items.merge(scored, on="item_id", how="left").fillna({"score": 0})
        self.source = source

    def generate(self, user_id: str, context: RecommendationContext, limit: int) -> list[Candidate]:
        frame = self.items
        if context.region and "region" in frame:
            frame = frame[frame.region == context.region]
        return [
            Candidate(str(r.item_id), float(r.score), self.source, metadata=r._asdict())
            for r in frame.nlargest(limit, "score").itertuples(index=False)
        ]


class TrendingGenerator:
    def __init__(self, items: pd.DataFrame, events: pd.DataFrame, now: pd.Timestamp) -> None:
        timestamps = pd.to_datetime(events.timestamp, utc=True)
        recent = events[timestamps >= now - pd.Timedelta(days=2)]
        self.delegate = PopularityGenerator(items, recent, "trending")

    def generate(self, user_id: str, context: RecommendationContext, limit: int) -> list[Candidate]:
        return self.delegate.generate(user_id, context, limit)


class CategoryGenerator:
    def __init__(self, users: pd.DataFrame, items: pd.DataFrame) -> None:
        self.preferences = users.set_index("user_id").preferred_categories.to_dict()
        self.items = items

    def generate(self, user_id: str, context: RecommendationContext, limit: int) -> list[Candidate]:
        category = self.preferences.get(user_id)
        if category is None:
            return []
        frame = self.items[self.items.category == category].nlargest(limit, "popularity")
        return [
            Candidate(
                str(r.item_id), float(r.popularity), "category_affinity", metadata=r._asdict()
            )
            for r in frame.itertuples(index=False)
        ]

from __future__ import annotations

from typing import Any, Protocol

from recommendation.core.constants import EVENT_WEIGHTS
from recommendation.data.schemas import Event


class RedisLike(Protocol):
    def set(self, name: str, value: str, ex: int | None = None, nx: bool = False) -> Any: ...
    def hincrbyfloat(self, name: str, key: str, amount: float) -> Any: ...
    def hgetall(self, name: str) -> dict[Any, Any]: ...
    def expire(self, name: str, time: int) -> Any: ...


class OnlineFeatureStore:
    def __init__(
        self, client: RedisLike, dedup_ttl: int = 604800, feature_ttl: int = 2592000
    ) -> None:
        self.client = client
        self.dedup_ttl = dedup_ttl
        self.feature_ttl = feature_ttl

    def process_event(self, event: Event) -> bool:
        if not self.client.set(f"dedup:{event.event_id}", "1", ex=self.dedup_ttl, nx=True):
            return False
        weight = EVENT_WEIGHTS[event.event_type]
        for key in (f"features:user:{event.user_id}", f"features:item:{event.item_id}"):
            self.client.hincrbyfloat(key, f"count:{event.event_type}", 1)
            self.client.hincrbyfloat(key, "activity_score", weight)
            self.client.expire(key, self.feature_ttl)
        return True

    def get_user_features(self, user_id: str) -> dict[str, float]:
        raw = self.client.hgetall(f"features:user:{user_id}")
        return {(k.decode() if isinstance(k, bytes) else str(k)): float(v) for k, v in raw.items()}

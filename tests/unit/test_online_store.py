from datetime import UTC, datetime

from recommendation.data.schemas import Event
from recommendation.features.online_store import OnlineFeatureStore


class FakeRedis:
    def __init__(self):
        self.values = {}
        self.hashes = {}

    def set(self, name, value, ex=None, nx=False):
        if nx and name in self.values:
            return False
        self.values[name] = value
        return True

    def hincrbyfloat(self, name, key, amount):
        self.hashes.setdefault(name, {})
        self.hashes[name][key] = self.hashes[name].get(key, 0) + amount

    def hgetall(self, name):
        return self.hashes.get(name, {})

    def expire(self, name, time):
        return True


def test_duplicate_event_not_double_counted() -> None:
    store = OnlineFeatureStore(FakeRedis())
    event = Event(
        event_id="e",
        user_id="u",
        item_id="i",
        event_type="purchase",
        timestamp=datetime.now(UTC),
        session_id="s",
    )
    assert store.process_event(event)
    assert not store.process_event(event)
    assert store.get_user_features("u")["count:purchase"] == 1

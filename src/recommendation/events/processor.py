from recommendation.data.schemas import Event
from recommendation.features.online_store import OnlineFeatureStore


class EventProcessor:
    def __init__(self, store: OnlineFeatureStore) -> None:
        self.store = store

    def process(self, payload: bytes | str) -> bool:
        return self.store.process_event(Event.model_validate_json(payload))

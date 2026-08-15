from __future__ import annotations

import json
from typing import Any

from recommendation.data.schemas import Event


class EventProducer:
    def __init__(self, producer: Any, topic: str = "user-events") -> None:
        self.producer = producer
        self.topic = topic

    def publish(self, event: Event) -> None:
        self.producer.produce(
            self.topic, key=event.user_id, value=json.dumps(event.model_dump(mode="json"))
        )
        self.producer.poll(0)

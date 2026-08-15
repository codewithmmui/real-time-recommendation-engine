import os
from typing import Any, cast

import redis
from confluent_kafka import Consumer

from recommendation.events.processor import EventProcessor
from recommendation.features.online_store import OnlineFeatureStore


def main() -> None:
    consumer = Consumer(
        {
            "bootstrap.servers": os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092"),
            "group.id": "feature-processor",
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
        }
    )
    consumer.subscribe(["user-events"])
    redis_client = cast(Any, redis.Redis.from_url(os.getenv("REDIS_URL", "redis://redis:6379/0")))
    processor = EventProcessor(OnlineFeatureStore(redis_client))
    try:
        while True:
            message = consumer.poll(1)
            if message is None:
                continue
            if message.error():
                continue
            payload = message.value()
            if payload is None:
                continue
            processor.process(payload)
            consumer.commit(message=message)
    finally:
        consumer.close()


if __name__ == "__main__":
    main()

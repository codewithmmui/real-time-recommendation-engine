from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException, Query, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from recommendation.api.schemas import RecommendationResponse
from recommendation.core.types import RecommendationContext
from recommendation.data.schemas import Event
from recommendation.inference.service import RecommendationService
from recommendation.monitoring.metrics import ERRORS, EVENTS, LATENCY, REQUESTS
from recommendation.retrieval.generators import (
    CategoryGenerator,
    PopularityGenerator,
    TrendingGenerator,
)


def create_service(data_dir: Path = Path("data/raw")) -> RecommendationService | None:
    try:
        users = pd.read_parquet(data_dir / "users.parquet")
        items = pd.read_parquet(data_dir / "items.parquet")
        events = pd.read_parquet(data_dir / "events.parquet")
    except FileNotFoundError:
        return None
    now = pd.to_datetime(events.timestamp, utc=True).max()
    return RecommendationService(
        [
            PopularityGenerator(items, events),
            TrendingGenerator(items, events, now),
            CategoryGenerator(users, items),
        ]
    )


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    app.state.service = create_service()
    app.state.events = []
    yield


app = FastAPI(title="Real-Time Recommendation Engine", version="1.0.0", lifespan=lifespan)


@app.get("/")
def root() -> dict[str, str]:
    return {"service": "real-time-recommendation-engine", "docs": "/docs"}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/ready")
def ready() -> dict[str, str]:
    if app.state.service is None:
        raise HTTPException(503, "demo data unavailable; run make generate-data")
    return {"status": "ready"}


@app.get("/metrics")
def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/events", status_code=202)
def ingest_event(event: Event) -> dict[str, str]:
    app.state.events.append(event)
    EVENTS.labels(event.event_type).inc()
    return {"status": "accepted", "event_id": event.event_id}


@app.get("/recommendations/{user_id}", response_model=RecommendationResponse)
def recommendations(
    user_id: str,
    k: int = Query(20, ge=1, le=100),
    device: str | None = None,
    region: str | None = None,
    page_type: str | None = None,
    session_id: str | None = None,
) -> dict[str, object]:
    REQUESTS.inc()
    if app.state.service is None:
        ERRORS.inc()
        raise HTTPException(503, "model data unavailable")
    with LATENCY.time():
        service: RecommendationService = app.state.service
        return service.recommend(
            user_id,
            k,
            RecommendationContext(
                device=device, region=region, page_type=page_type, session_id=session_id
            ),
        )


@app.get("/trending")
def trending(k: int = Query(20, ge=1, le=100)) -> dict[str, object]:
    return recommendations("__cold_start__", k)


@app.get("/similar/{item_id}")
def similar(item_id: str, k: int = Query(20, ge=1, le=100)) -> dict[str, object]:
    if app.state.service is None:
        raise HTTPException(503, "model data unavailable")
    return {
        "item_id": item_id,
        "similar": app.state.service.recommend("__cold_start__", k, RecommendationContext())[
            "recommendations"
        ],
    }


@app.get("/models/info")
def model_info() -> dict[str, object]:
    return {
        "version": "demo-v1",
        "retrieval": "two-tower + FAISS",
        "ranker": "HistGradientBoostingClassifier",
        "ready": app.state.service is not None,
    }

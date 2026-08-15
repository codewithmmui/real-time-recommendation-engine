from datetime import UTC, datetime

import numpy as np
import pandas as pd
import pytest

from recommendation.core.exceptions import DataValidationError
from recommendation.core.types import Candidate, RecommendationContext
from recommendation.data.generate import generate
from recommendation.data.schemas import Event
from recommendation.data.validation import validate_frames
from recommendation.evaluation.metrics import (
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)
from recommendation.experimentation.assignments import assign_variant
from recommendation.features.offline import build_features
from recommendation.inference.filtering import filter_candidates
from recommendation.models.sampling import sample_negatives
from recommendation.ranking.reranker import diversify
from recommendation.retrieval.merger import merge_candidates


def test_generation_is_deterministic_and_valid() -> None:
    first = generate(20, 30, 100, 42)
    second = generate(20, 30, 100, 42)
    pd.testing.assert_frame_equal(first[2], second[2])
    validate_frames(*first)


def test_validation_rejects_duplicates() -> None:
    users, items, events = generate(5, 8, 20, 1)
    events.loc[1, "event_id"] = events.loc[0, "event_id"]
    with pytest.raises(DataValidationError):
        validate_frames(users, items, events)


def test_future_event_cannot_change_past_features() -> None:
    users, items, events = generate(5, 8, 20, 2)
    cutoff = pd.Timestamp("2026-07-01", tz="UTC")
    before = build_features(events, items, cutoff)[0]
    future = events.iloc[[0]].copy()
    future.timestamp = cutoff + pd.Timedelta(days=1)
    future.event_id = "future"
    after = build_features(pd.concat([events, future]), items, cutoff)[0]
    pd.testing.assert_frame_equal(before, after)


def test_merge_filter_and_diversity() -> None:
    a = Candidate("a", 0.9, "one", metadata={"inventory_count": 2, "category": "x", "brand": "b"})
    duplicate = Candidate("a", 0.8, "two", metadata=a.metadata)
    unavailable = Candidate("z", 1, "one", metadata={"inventory_count": 0})
    merged = merge_candidates([[a], [duplicate, unavailable]])
    assert len(merged) == 2 and merged[0].sources == {"one", "two"}
    assert [
        c.item_id for c in diversify(filter_candidates(merged, RecommendationContext()), 2)
    ] == ["a"]


def test_negative_sampling_excludes_positives() -> None:
    result = sample_negatives(0, {0: {1, 2}}, 5, 3, np.random.default_rng(1))
    assert not set(result) & {1, 2}


def test_metrics_known_example() -> None:
    actual = {"a", "c"}
    predicted = ["a", "b", "c"]
    assert precision_at_k(actual, predicted, 2) == 0.5
    assert recall_at_k(actual, predicted, 3) == 1
    assert ndcg_at_k(actual, predicted, 3) > 0.9
    assert reciprocal_rank(actual, predicted) == 1


def test_assignment_stable() -> None:
    assert assign_variant("x", "user") == assign_variant("x", "user")


def test_event_validation() -> None:
    with pytest.raises(ValueError):
        Event(
            event_id="e",
            user_id="u",
            item_id="i",
            event_type="bad",
            timestamp=datetime.now(UTC),
            session_id="s",
        )

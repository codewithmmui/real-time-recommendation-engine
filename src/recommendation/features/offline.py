from __future__ import annotations

import pandas as pd

from recommendation.core.constants import EVENT_WEIGHTS


def build_features(
    events: pd.DataFrame, items: pd.DataFrame, as_of: pd.Timestamp
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Build point-in-time features using events strictly before as_of."""
    timestamp = pd.Timestamp(as_of)
    if timestamp.tzinfo is None:
        timestamp = timestamp.tz_localize("UTC")
    history = events[pd.to_datetime(events.timestamp, utc=True) < timestamp].copy()
    history["weight"] = history.event_type.map(EVENT_WEIGHTS).astype(float)
    history["age_days"] = (
        timestamp - pd.to_datetime(history.timestamp, utc=True)
    ).dt.total_seconds() / 86400
    recent_7 = history[history.age_days <= 7]
    recent_30 = history[history.age_days <= 30]
    user = (
        history.groupby("user_id")
        .agg(user_activity_score=("weight", "sum"), days_since_last_interaction=("age_days", "min"))
        .reset_index()
    )
    for event, name, window in [
        ("product_view", "user_total_views_7d", recent_7),
        ("recommendation_click", "user_total_clicks_7d", recent_7),
        ("add_to_cart", "user_total_cart_30d", recent_30),
        ("purchase", "user_total_purchases_90d", history[history.age_days <= 90]),
    ]:
        counts = window[window.event_type == event].groupby("user_id").size().rename(name)
        user = user.merge(counts, on="user_id", how="left")
    item = history.groupby("item_id").agg(item_popularity_score=("weight", "sum")).reset_index()
    views = (
        recent_7[recent_7.event_type == "product_view"]
        .groupby("item_id")
        .size()
        .rename("item_views_7d")
    )
    item = items.merge(item.merge(views, on="item_id", how="left"), on="item_id", how="left")
    return user.fillna(0), item.fillna({"item_popularity_score": 0, "item_views_7d": 0})

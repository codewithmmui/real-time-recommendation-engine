from __future__ import annotations

import pandas as pd

from recommendation.core.constants import EVENT_TYPES
from recommendation.core.exceptions import DataValidationError


def validate_frames(users: pd.DataFrame, items: pd.DataFrame, events: pd.DataFrame) -> None:
    required = {
        "users": ({"user_id", "region", "preferred_categories"}, users),
        "items": ({"item_id", "category", "brand", "price", "inventory_count"}, items),
        "events": ({"event_id", "user_id", "item_id", "event_type", "timestamp"}, events),
    }
    for name, (columns, frame) in required.items():
        missing = columns - set(frame.columns)
        if missing:
            raise DataValidationError(f"{name}: missing columns {sorted(missing)}")
    if users.user_id.isna().any() or items.item_id.isna().any() or events.event_id.isna().any():
        raise DataValidationError("identifiers cannot be null")
    if events.event_id.duplicated().any():
        raise DataValidationError("duplicate event_id")
    invalid_types = set(events.event_type) - EVENT_TYPES
    if invalid_types:
        raise DataValidationError(f"invalid event types: {sorted(invalid_types)}")
    if not set(events.user_id).issubset(set(users.user_id)):
        raise DataValidationError("events reference unknown users")
    if not set(events.item_id).issubset(set(items.item_id)):
        raise DataValidationError("events reference unknown items")
    if (items.price < 0).any() or (items.inventory_count < 0).any():
        raise DataValidationError("price and inventory must be non-negative")
    parsed = pd.to_datetime(events.timestamp, utc=True, errors="coerce")
    if parsed.isna().any():
        raise DataValidationError("invalid timestamps")

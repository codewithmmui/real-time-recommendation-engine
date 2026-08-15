from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from recommendation.data.validation import validate_frames

CATEGORIES = ["electronics", "home", "fashion", "beauty", "sports", "books", "grocery"]
EVENTS = [
    "impression",
    "product_view",
    "search_click",
    "wishlist",
    "add_to_cart",
    "remove_from_cart",
    "recommendation_click",
    "purchase",
]
EVENT_PROBS = np.array([0.26, 0.31, 0.10, 0.05, 0.09, 0.02, 0.10, 0.07])


def generate(
    users_count: int, items_count: int, events_count: int, seed: int, drift_mode: str = "none"
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    now = pd.Timestamp("2026-08-15T00:00:00Z")
    preferred = rng.choice(CATEGORIES, users_count)
    users = pd.DataFrame(
        {
            "user_id": [f"user-{i}" for i in range(users_count)],
            "age_bucket": rng.choice(["18-24", "25-34", "35-44", "45+"], users_count),
            "region": rng.choice(["north", "south", "east", "west"], users_count),
            "device_preference": rng.choice(
                ["mobile", "desktop", "tablet"], users_count, p=[0.65, 0.3, 0.05]
            ),
            "signup_date": now - pd.to_timedelta(rng.integers(10, 1500, users_count), unit="D"),
            "preferred_categories": preferred,
            "avg_order_value": rng.lognormal(3.8, 0.45, users_count).round(2),
            "activity_level": rng.choice(
                ["low", "medium", "high"], users_count, p=[0.35, 0.45, 0.2]
            ),
        }
    )
    categories = rng.choice(CATEGORIES, items_count)
    popularity = rng.pareto(1.7, items_count) + 0.05
    popularity /= popularity.sum()
    items = pd.DataFrame(
        {
            "item_id": [f"item-{i}" for i in range(items_count)],
            "category": categories,
            "subcategory": [f"{c}-{rng.integers(1, 5)}" for c in categories],
            "brand": [
                f"brand-{i}" for i in rng.integers(0, max(10, items_count // 30), items_count)
            ],
            "price": rng.lognormal(3.6, 0.8, items_count).round(2),
            "created_at": now - pd.to_timedelta(rng.integers(0, 1000, items_count), unit="D"),
            "inventory_count": rng.integers(0, 250, items_count),
            "rating": rng.uniform(2.8, 5, items_count).round(2),
            "popularity": popularity,
            "enabled": True,
        }
    )
    user_idx = rng.integers(0, users_count, events_count)
    chosen_items = np.empty(events_count, dtype=int)
    for n, u in enumerate(user_idx):
        preference_boost = np.where(categories == preferred[u], 5.0, 1.0)
        if drift_mode == "category_shift" and n > events_count * 0.7:
            preference_boost = np.where(
                categories == CATEGORIES[(CATEGORIES.index(preferred[u]) + 1) % len(CATEGORIES)],
                8.0,
                1.0,
            )
        probs = popularity * preference_boost
        chosen_items[n] = rng.choice(items_count, p=probs / probs.sum())
    event_types = rng.choice(EVENTS, events_count, p=EVENT_PROBS)
    events = (
        pd.DataFrame(
            {
                "event_id": [f"evt-{seed}-{i}" for i in range(events_count)],
                "user_id": [f"user-{i}" for i in user_idx],
                "item_id": [f"item-{i}" for i in chosen_items],
                "event_type": event_types,
                "timestamp": now
                - pd.to_timedelta(rng.integers(0, 120 * 86400, events_count), unit="s"),
                "session_id": [
                    f"session-{i}" for i in rng.integers(0, max(1, events_count // 5), events_count)
                ],
                "device": rng.choice(
                    ["mobile", "desktop", "tablet"], events_count, p=[0.65, 0.3, 0.05]
                ),
                "source": rng.choice(["homepage", "search", "category", "email"], events_count),
                "position": rng.integers(1, 41, events_count),
            }
        )
        .sort_values("timestamp")
        .reset_index(drop=True)
    )
    validate_frames(users, items, events)
    return users, items, events


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--users", type=int, default=1000)
    parser.add_argument("--items", type=int, default=2000)
    parser.add_argument("--events", type=int, default=100000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--drift-mode", choices=["none", "category_shift"], default="none")
    parser.add_argument("--output", type=Path, default=Path("data/raw"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    frames = generate(args.users, args.items, args.events, args.seed, args.drift_mode)
    for name, frame in zip(("users", "items", "events"), frames, strict=True):
        frame.to_parquet(args.output / f"{name}.parquet", index=False)
    print(
        json.dumps(
            {
                "users": len(frames[0]),
                "items": len(frames[1]),
                "events": len(frames[2]),
                "seed": args.seed,
                "drift_mode": args.drift_mode,
            }
        )
    )


if __name__ == "__main__":
    main()

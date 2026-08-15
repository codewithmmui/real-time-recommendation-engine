from __future__ import annotations

EVENT_WEIGHTS = {
    "impression": 0.1,
    "product_view": 1.0,
    "search_click": 1.5,
    "wishlist": 2.0,
    "remove_from_cart": -1.0,
    "add_to_cart": 3.0,
    "recommendation_click": 3.0,
    "purchase": 5.0,
}
EVENT_TYPES = frozenset(EVENT_WEIGHTS)

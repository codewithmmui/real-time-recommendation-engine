from recommendation.core.types import Candidate, RecommendationContext


def filter_candidates(
    candidates: list[Candidate],
    context: RecommendationContext,
    seen: set[str] | None = None,
    exclude_seen: bool = False,
    min_inventory: int = 1,
) -> list[Candidate]:
    seen = seen or set()
    return [
        c
        for c in candidates
        if int(c.metadata.get("inventory_count", 1)) >= min_inventory
        and bool(c.metadata.get("enabled", True))
        and c.metadata.get("category") not in context.blocked_categories
        and (not exclude_seen or c.item_id not in seen)
    ]

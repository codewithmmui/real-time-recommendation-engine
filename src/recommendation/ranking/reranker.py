from recommendation.core.types import Candidate


def diversify(
    candidates: list[Candidate], k: int, diversity_lambda: float = 0.8, max_per_brand: int = 3
) -> list[Candidate]:
    selected: list[Candidate] = []
    remaining = sorted(candidates, key=lambda c: c.score, reverse=True)
    while remaining and len(selected) < k:

        def objective(c: Candidate) -> float:
            duplicate_category = max(
                (
                    1.0 if c.metadata.get("category") == s.metadata.get("category") else 0.0
                    for s in selected
                ),
                default=0.0,
            )
            return diversity_lambda * c.score - (1 - diversity_lambda) * duplicate_category

        feasible = [
            c
            for c in remaining
            if sum(s.metadata.get("brand") == c.metadata.get("brand") for s in selected)
            < max_per_brand
        ]
        if not feasible:
            break
        chosen = max(feasible, key=objective)
        selected.append(chosen)
        remaining.remove(chosen)
    return selected

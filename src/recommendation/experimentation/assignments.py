import hashlib


def assign_variant(experiment: str, user_id: str, allocations: dict[str, int] | None = None) -> str:
    allocations = allocations or {"control": 50, "ranker_v2": 50}
    if sum(allocations.values()) != 100:
        raise ValueError("allocations must sum to 100")
    bucket = int(hashlib.sha256(f"{experiment}:{user_id}".encode()).hexdigest()[:8], 16) % 100
    cumulative = 0
    for variant, weight in allocations.items():
        cumulative += weight
        if bucket < cumulative:
            return variant
    raise RuntimeError("unreachable allocation")

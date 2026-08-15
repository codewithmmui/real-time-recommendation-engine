from recommendation.core.types import Candidate


def merge_candidates(candidate_lists: list[list[Candidate]]) -> list[Candidate]:
    merged: dict[str, Candidate] = {}
    for candidates in candidate_lists:
        for candidate in candidates:
            if candidate.item_id not in merged:
                merged[candidate.item_id] = candidate
            else:
                existing = merged[candidate.item_id]
                existing.sources.update(candidate.sources)
                existing.retrieval_scores.update(candidate.retrieval_scores)
                existing.score = max(existing.score, candidate.score)
    return list(merged.values())

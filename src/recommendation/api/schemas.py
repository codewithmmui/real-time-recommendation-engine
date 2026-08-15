from pydantic import BaseModel


class RecommendationItem(BaseModel):
    item_id: str
    score: float
    rank: int
    sources: list[str]


class RecommendationResponse(BaseModel):
    user_id: str
    recommendations: list[RecommendationItem]
    model_version: str
    experiment: dict[str, str]
    request_id: str
    latency_ms: float

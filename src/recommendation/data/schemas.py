from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from recommendation.core.constants import EVENT_TYPES


class Event(BaseModel):
    model_config = ConfigDict(extra="forbid")
    event_id: str = Field(min_length=1, max_length=128)
    user_id: str = Field(min_length=1, max_length=128)
    item_id: str = Field(min_length=1, max_length=128)
    event_type: str
    timestamp: datetime
    session_id: str = Field(min_length=1, max_length=128)
    device: str = "unknown"
    source: str = "unknown"
    position: int | None = Field(default=None, ge=1)
    request_id: str | None = None

    @field_validator("event_type")
    @classmethod
    def valid_event_type(cls, value: str) -> str:
        if value not in EVENT_TYPES:
            raise ValueError(f"unsupported event_type: {value}")
        return value

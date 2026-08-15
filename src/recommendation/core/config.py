from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    environment: str = "local"
    redis_url: str = "redis://localhost:6379/0"
    kafka_bootstrap_servers: str = "localhost:9092"
    database_url: str = "sqlite:///events.db"
    model_dir: Path = Path("artifacts")
    recommendation_cache_ttl: int = 60
    event_dedup_ttl: int = 604800
    model_version: str = "demo-v1"


settings = Settings()

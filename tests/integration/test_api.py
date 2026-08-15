from fastapi.testclient import TestClient

from recommendation.api.main import app


def test_health_and_missing_data() -> None:
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        assert client.get("/recommendations/user-1").status_code in {200, 503}

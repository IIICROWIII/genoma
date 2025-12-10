from fastapi.testclient import TestClient
from app.main import app


def test_home_page():
    # Use context manager so startup/shutdown events run
    with TestClient(app) as client:
        response = client.get("/")
        assert response.status_code == 200
        assert "Genoma" in response.text


def test_search_returns_trials():
    # Startup event will run here too and init_db() will be called
    with TestClient(app) as client:
        response = client.get(
            "/search",
            params={"q": "Cystic Fibrosis", "search_type": "gene"},
        )
        assert response.status_code == 200
        # External clinical trials title should appear
        assert "External clinical trials" in response.text


import sys
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from api import app

client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "AI Marketing Intelligence API is running"


def test_invalid_url():
    response = client.post(
        "/analyze",
        json={"url": "not-a-valid-url"}
    )
    assert response.status_code == 422


def test_missing_url():
    response = client.post("/analyze", json={})
    assert response.status_code == 422


@patch("api.fetch_page")
def test_unreachable_website(mock_fetch):
    mock_fetch.return_value = {"error": "Website unavailable"}

    response = client.post(
        "/analyze",
        json={"url": "https://example.com"}
    )

    assert response.status_code == 502
    assert "Unable to access website" in response.json()["detail"]


@patch("api.generate_recommendations")
@patch("api.calculate_seo_score")
@patch("api.analyze_seo")
@patch("api.fetch_page")
def test_successful_analysis(
    mock_fetch,
    mock_analyze,
    mock_score,
    mock_recommendations
):
    mock_fetch.return_value = {"url": "https://example.com"}
    mock_analyze.return_value = {"title": {"status": "PASS"}}
    mock_score.return_value = {"score": 90}
    mock_recommendations.return_value = ["Improve image alt text"]

    response = client.post(
        "/analyze",
        json={"url": "https://example.com"}
    )

    assert response.status_code == 200
    assert response.json()["website"] == "https://example.com/"
    assert response.json()["seo_score"] == {"score": 90}
    assert "audit_results" in response.json()
    assert "ai_recommendations" in response.json()

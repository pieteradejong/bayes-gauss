"""Integration tests for the FastAPI app: health, prediction and text entropy."""

from fastapi.testclient import TestClient

from backend.src.main import app

client = TestClient(app)

HTTP_OK = 200
HTTP_BAD_REQUEST = 400


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == HTTP_OK
    assert response.json() == {"status": "ok"}


def test_model_health() -> None:
    response = client.get("/health/model")
    assert response.status_code == HTTP_OK
    assert response.json() == {"model": "ready"}


def test_predict_returns_a_grid_with_uncertainty() -> None:
    points = [
        {"x": 0.0, "y": 0.0, "value": 1.0},
        {"x": 1.0, "y": 1.0, "value": 2.0},
        {"x": 2.0, "y": 0.5, "value": 0.5},
    ]
    response = client.post("/predict", json={"points": points})
    assert response.status_code == HTTP_OK
    body = response.json()
    assert len(body["predictions"]) == len(body["uncertainty"]) > 0
    assert len(body["x_grid"]) > 0
    assert len(body["y_grid"]) > 0


def test_predict_without_points_does_not_fail() -> None:
    response = client.post("/predict", json={"points": []})
    assert response.status_code == HTTP_OK


def test_text_entropy() -> None:
    response = client.post("/text/entropy", json={"text": "aabb"})
    assert response.status_code == HTTP_OK
    body = response.json()
    assert body["entropy"] == 1.0
    assert body["character_frequency"] == {"a": 2, "b": 2}
    assert body["unique_characters"] == len(set("aabb"))


def test_text_entropy_rejects_blank_text() -> None:
    response = client.post("/text/entropy", json={"text": "   "})
    assert response.status_code == HTTP_BAD_REQUEST

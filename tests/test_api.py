import pytest
from fastapi.testclient import TestClient
from app.main import create_app


@pytest.fixture
def client(tmp_path, monkeypatch):
    test_db = tmp_path / "test_ideas.db"
    monkeypatch.setenv("DATABASE_PATH", str(test_db))
    monkeypatch.setenv("DB_PATH", str(test_db))

    app = create_app()
    with TestClient(app) as test_client:
        yield test_client


def test_get_ideas(client):
    response = client.get("/api/ideas")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_idea(client):
    response = client.post(
        "/api/ideas",
        json={
            "title": "Build an app",
            "category": "Technology",
        },
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Build an app"


def test_empty_title(client):
    response = client.post(
        "/api/ideas",
        json={
            "title": "   ",
            "category": "Technology",
        },
    )

    assert response.status_code == 400


def test_missing_category(client):
    response = client.post(
        "/api/ideas",
        json={
            "title": "New idea",
        },
    )

    assert response.status_code in (400, 422)


def test_persistence(client):
    response = client.post(
        "/api/ideas",
        json={
            "title": "Saved idea",
            "category": "Education",
        },
    )

    assert response.status_code == 201

    idea_id = response.json()["id"]

    response = client.get("/api/ideas")

    assert any(
        idea["id"] == idea_id
        for idea in response.json()
    )

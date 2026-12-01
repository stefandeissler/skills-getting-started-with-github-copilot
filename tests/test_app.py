import pytest
from fastapi.testclient import TestClient

from src import app as app_module


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(app_module, "activities", {
        "Chess Club": {
            "description": "Play chess",
            "schedule": "Fridays",
            "max_participants": 12,
            "participants": ["student+chess@example.com", "other@example.com"],
        },
    })
    with TestClient(app_module.app) as test_client:
        yield test_client


def test_unregister_removes_only_selected_participant(client):
    response = client.delete(
        "/activities/Chess%20Club/participants",
        params={"email": "student+chess@example.com"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Unregistered student+chess@example.com from Chess Club",
    }
    activity = client.get("/activities").json()["Chess Club"]
    assert activity["participants"] == ["other@example.com"]
    assert activity["max_participants"] - len(activity["participants"]) == 11


@pytest.mark.parametrize(("activity", "email", "detail"), [
    ("Missing Club", "student+chess@example.com", "Activity not found"),
    ("Chess Club", "missing@example.com", "Student is not signed up for this activity"),
])
def test_unregister_rejects_missing_registration(client, activity, email, detail):
    before = client.get("/activities").json()

    response = client.delete(
        f"/activities/{activity}/participants",
        params={"email": email},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == detail
    assert client.get("/activities").json() == before


def test_unregister_last_participant_leaves_empty_list(client):
    for email in ["student+chess@example.com", "other@example.com"]:
        response = client.delete(
            "/activities/Chess%20Club/participants",
            params={"email": email},
        )
        assert response.status_code == 200

    assert client.get("/activities").json()["Chess Club"]["participants"] == []

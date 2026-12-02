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


def test_root_redirects_to_homepage(client):
    # Arrange
    endpoint = "/"

    # Act
    response = client.get(endpoint, follow_redirects=False)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_activity_details(client):
    # Arrange
    expected = {
        "Chess Club": {
            "description": "Play chess",
            "schedule": "Fridays",
            "max_participants": 12,
            "participants": ["student+chess@example.com", "other@example.com"],
        },
    }

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == expected


def test_signup_adds_participant_and_preserves_existing_participants(client):
    # Arrange
    email = "new+chess@example.com"
    expected = client.get("/activities").json()
    expected["Chess Club"]["participants"].append(email)

    # Act
    response = client.post(
        "/activities/Chess%20Club/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Signed up {email} for Chess Club",
    }
    assert client.get("/activities").json() == expected


@pytest.mark.parametrize(("activity", "email", "status_code", "detail"), [
    (
        "Chess Club",
        "student+chess@example.com",
        400,
        "Student is already signed up for this activity",
    ),
    ("Missing Club", "new@example.com", 404, "Activity not found"),
])
def test_signup_rejects_invalid_registration(
    client, activity, email, status_code, detail,
):
    # Arrange
    before = client.get("/activities").json()

    # Act
    response = client.post(
        f"/activities/{activity}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == status_code
    assert response.json() == {"detail": detail}
    assert client.get("/activities").json() == before


@pytest.mark.parametrize(("method", "endpoint"), [
    ("POST", "/activities/Chess%20Club/signup"),
    ("DELETE", "/activities/Chess%20Club/participants"),
])
def test_registration_requires_email(client, method, endpoint):
    # Arrange
    before = client.get("/activities").json()

    # Act
    response = client.request(method, endpoint)

    # Assert
    assert response.status_code == 422
    assert any(
        error["loc"] == ["query", "email"] and error["type"] == "missing"
        for error in response.json()["detail"]
    )
    assert client.get("/activities").json() == before


def test_unregister_removes_only_selected_participant(client):
    # Arrange
    email = "student+chess@example.com"

    # Act
    response = client.delete(
        "/activities/Chess%20Club/participants",
        params={"email": email},
    )

    # Assert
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
    # Arrange
    before = client.get("/activities").json()

    # Act
    response = client.delete(
        f"/activities/{activity}/participants",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == detail
    assert client.get("/activities").json() == before


def test_unregister_last_participant_leaves_empty_list(client):
    # Arrange
    emails = ["student+chess@example.com", "other@example.com"]

    # Act
    responses = [
        client.delete(
            "/activities/Chess%20Club/participants",
            params={"email": email},
        )
        for email in emails
    ]

    # Assert
    assert all(response.status_code == 200 for response in responses)
    assert client.get("/activities").json()["Chess Club"]["participants"] == []

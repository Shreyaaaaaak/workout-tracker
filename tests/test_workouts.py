import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def get_token():
    """Helper to login and get token"""
    client.post("/auth/signup", json={
        "username": "workoutuser",
        "email": "workout@test.com",
        "password": "Test1234!"
    })
    response = client.post("/auth/login", json={
        "email": "workout@test.com",
        "password": "Test1234!"
    })
    return response.json()["access_token"]


def auth_headers():
    return {"Authorization": f"Bearer {get_token()}"}


def test_create_workout():
    response = client.post("/workouts/", json={
        "title": "Test Workout",
        "notes": "pytest created this",
        "scheduled_at": "2026-07-01T08:00:00",
        "exercises": [
            {"exercise_id": 1, "sets": 3, "reps": 10, "weight_kg": 50}
        ]
    }, headers=auth_headers())
    assert response.status_code == 200
    assert response.json()["title"] == "Test Workout"
    assert len(response.json()["workout_exercises"]) == 1


def test_list_workouts():
    response = client.get("/workouts/", headers=auth_headers())
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_single_workout():
    # create one first
    create = client.post("/workouts/", json={
        "title": "Single Test",
        "exercises": [
            {"exercise_id": 2, "sets": 3, "reps": 12, "weight_kg": None}
        ]
    }, headers=auth_headers())
    workout_id = create.json()["id"]

    response = client.get(f"/workouts/{workout_id}", headers=auth_headers())
    assert response.status_code == 200
    assert response.json()["id"] == workout_id


def test_update_workout():
    create = client.post("/workouts/", json={
        "title": "To Update",
        "exercises": [
            {"exercise_id": 1, "sets": 3, "reps": 10, "weight_kg": 40}
        ]
    }, headers=auth_headers())
    workout_id = create.json()["id"]

    response = client.put(f"/workouts/{workout_id}", json={
        "title": "Updated Title",
        "notes": "Updated notes"
    }, headers=auth_headers())
    assert response.status_code == 200
    assert response.json()["title"] == "Updated Title"
    assert response.json()["notes"] == "Updated notes"


def test_delete_workout():
    create = client.post("/workouts/", json={
        "title": "To Delete",
        "exercises": [
            {"exercise_id": 1, "sets": 2, "reps": 8, "weight_kg": 30}
        ]
    }, headers=auth_headers())
    workout_id = create.json()["id"]

    response = client.delete(f"/workouts/{workout_id}", headers=auth_headers())
    assert response.status_code == 200
    assert "deleted" in response.json()["message"]

    # confirm it's gone
    get = client.get(f"/workouts/{workout_id}", headers=auth_headers())
    assert get.status_code == 404


def test_get_workout_not_found():
    response = client.get("/workouts/99999", headers=auth_headers())
    assert response.status_code == 404


def test_reports_summary():
    response = client.get("/reports/summary", headers=auth_headers())
    assert response.status_code == 200
    assert "total_workouts" in response.json()
    assert "total_volume_kg" in response.json()


def test_reports_weekly():
    response = client.get("/reports/weekly", headers=auth_headers())
    assert response.status_code == 200
    assert "workouts" in response.json()


def test_most_used_exercises():
    response = client.get("/reports/exercises/most-used", headers=auth_headers())
    assert response.status_code == 200
    assert "most_used_exercises" in response.json()
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "Workout Tracker API is running"
    assert response.json()["version"] == "1.0.0"

def test_signup():
    response = client.post("/auth/signup", json={
        "username": "testuser",
        "email": "testuser@test.com",
        "password": "Test1234!"
    })
    # 200 if new user, 400 if already exists — both are valid
    assert response.status_code in [200, 400]


def test_signup_duplicate_email():
    # first signup
    client.post("/auth/signup", json={
        "username": "dupuser",
        "email": "dup@test.com",
        "password": "Test1234!"
    })
    # second signup with same email
    response = client.post("/auth/signup", json={
        "username": "dupuser2",
        "email": "dup@test.com",
        "password": "Test1234!"
    })
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"]


def test_login_success():
    # ensure user exists first
    client.post("/auth/signup", json={
        "username": "loginuser",
        "email": "login@test.com",
        "password": "Test1234!"
    })
    response = client.post("/auth/login", json={
        "email": "login@test.com",
        "password": "Test1234!"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_wrong_password():
    response = client.post("/auth/login", json={
        "email": "login@test.com",
        "password": "WrongPassword!"
    })
    assert response.status_code == 401


def test_login_wrong_email():
    response = client.post("/auth/login", json={
        "email": "nobody@test.com",
        "password": "Test1234!"
    })
    assert response.status_code == 401


def test_get_me_without_token():
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_get_me_with_token():
    # login first
    login = client.post("/auth/login", json={
        "email": "login@test.com",
        "password": "Test1234!"
    })
    token = login.json()["access_token"]

    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["email"] == "login@test.com"
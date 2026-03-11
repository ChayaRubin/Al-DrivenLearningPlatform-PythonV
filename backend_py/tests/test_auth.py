"""Auth API (register / login) tests."""

import pytest
from fastapi.testclient import TestClient


def test_register_creates_user_and_returns_token(client: TestClient) -> None:
    response = client.post(
        "/auth/register",
        json={"name": "Alice", "phone": "+15551234567"},
    )
    assert response.status_code == 201
    data = response.json()
    assert "data" in data
    assert data["data"]["user"]["name"] == "Alice"
    assert data["data"]["user"]["phone"] == "+15551234567"
    assert data["data"]["user"]["role"] == "USER"
    assert "id" in data["data"]["user"]
    assert "createdAt" in data["data"]["user"]
    assert "token" in data["data"]
    assert isinstance(data["data"]["token"], str)
    assert len(data["data"]["token"]) > 0


def test_register_rejects_duplicate_phone(client: TestClient) -> None:
    client.post("/auth/register", json={"name": "Bob", "phone": "+15559876543"})
    response = client.post(
        "/auth/register",
        json={"name": "Other", "phone": "+15559876543"},
    )
    assert response.status_code == 400
    assert response.json()["detail"]["error"] == "Phone already registered"
    assert response.json()["detail"]["code"] == "VALIDATION_ERROR"


def test_login_success_returns_user_and_token(client: TestClient) -> None:
    client.post("/auth/register", json={"name": "Carol", "phone": "+15551112222"})
    response = client.post(
        "/auth/login",
        json={"name": "Carol", "phone": "+15551112222"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert data["data"]["user"]["name"] == "Carol"
    assert "token" in data["data"]


def test_login_invalid_credentials_returns_unauthorized(client: TestClient) -> None:
    response = client.post(
        "/auth/login",
        json={"name": "Nobody", "phone": "+15550000000"},
    )
    assert response.status_code == 200  # endpoint returns 200 with ErrorResponse body
    data = response.json()
    assert data.get("error") == "Invalid name or phone"
    assert data.get("code") == "UNAUTHORIZED"

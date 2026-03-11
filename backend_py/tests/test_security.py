"""Unit tests for core.security (JWT and helpers)."""

import pytest

from app.core.security import create_access_token, decode_access_token


def test_create_access_token_returns_jwt() -> None:
    token = create_access_token({"userId": "user-1", "role": "USER"})
    assert isinstance(token, str)
    assert len(token) > 0
    # JWT has 3 base64 parts
    parts = token.split(".")
    assert len(parts) == 3


def test_decode_access_token_returns_payload() -> None:
    payload = {"userId": "user-42", "role": "ADMIN"}
    token = create_access_token(payload)
    decoded = decode_access_token(token)
    assert decoded["userId"] == "user-42"
    assert decoded["role"] == "ADMIN"
    assert "exp" in decoded


def test_decode_access_token_invalid_raises() -> None:
    with pytest.raises(ValueError, match="Invalid or expired token"):
        decode_access_token("invalid.jwt.token")


def test_decode_access_token_empty_raises() -> None:
    with pytest.raises(ValueError, match="Invalid or expired token"):
        decode_access_token("")

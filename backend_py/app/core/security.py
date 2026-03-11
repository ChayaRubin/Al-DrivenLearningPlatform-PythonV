from datetime import datetime, timedelta, timezone
from typing import Any, Dict

from jose import jwt, JWTError

from app.core.config import get_settings


settings = get_settings()


def _get_expires_delta() -> timedelta:
    value = settings.jwt_expires_in
    # Mirror Node's ability to use strings like '7d'
    if isinstance(value, str) and value.endswith("d") and value[:-1].isdigit():
        days = int(value[:-1])
        return timedelta(days=days)
    # Fallback: treat as seconds if it's an int-like string
    if isinstance(value, str) and value.isdigit():
        return timedelta(seconds=int(value))
    # Default to 7 days if misconfigured
    return timedelta(days=7)


def create_access_token(data: Dict[str, Any]) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + _get_expires_delta()
    to_encode["exp"] = expire
    encoded_jwt = jwt.encode(
        to_encode,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    return encoded_jwt


def decode_access_token(token: str) -> Dict[str, Any]:
    try:
        return jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
    except JWTError as exc:
        raise ValueError("Invalid or expired token") from exc


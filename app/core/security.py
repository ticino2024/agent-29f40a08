"""Security helpers for authentication and authorization."""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import get_settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify that a plaintext password matches the stored hash."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a plaintext password."""
    return pwd_context.hash(password)


def create_access_token(
    subject: str,
    expires_delta: timedelta | None = None,
    extra: Dict[str, Any] | None = None,
) -> str:
    """Create a signed JWT containing the provided subject and optional claims."""
    settings = get_settings()
    to_encode: Dict[str, Any] = {"sub": subject, "exp": _expiry(expires_delta)}
    if extra:
        to_encode.update(extra)
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


def decode_token(token: str) -> Dict[str, Any]:
    """Decode and validate a JWT, raising JWTError on issues."""
    settings = get_settings()
    try:
        return jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    except JWTError as exc:  # pragma: no cover - surface original error to caller
        raise exc


def _expiry(delta: timedelta | None) -> datetime:
    settings = get_settings()
    expire_delta = delta or timedelta(minutes=settings.access_token_expire_minutes)
    return datetime.now(timezone.utc) + expire_delta

import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from ..core.config import settings
from ..models.user import RefreshSession


def create_refresh_session(user_id: str) -> tuple[RefreshSession, str]:
    now = datetime.now(timezone.utc)
    session_id = str(uuid4())
    secret = secrets.token_urlsafe(48)
    absolute_expires_at = now + timedelta(days=settings.refresh_token_absolute_days)
    expires_at = min(
        now + timedelta(days=settings.refresh_token_rolling_days),
        absolute_expires_at,
    )
    session = RefreshSession(
        id=session_id,
        user_id=user_id,
        token_hash=hash_refresh_secret(secret),
        expires_at=expires_at,
        absolute_expires_at=absolute_expires_at,
    )
    return session, f"{session_id}.{secret}"


def hash_refresh_secret(secret: str) -> str:
    return hashlib.sha256(secret.encode("utf-8")).hexdigest()


def parse_refresh_token(token: str) -> tuple[str, str] | None:
    session_id, separator, secret = token.partition(".")
    if not separator or not session_id or not secret:
        return None
    return session_id, secret


def refresh_secret_matches(session: RefreshSession, secret: str) -> bool:
    return hmac.compare_digest(session.token_hash, hash_refresh_secret(secret))


def as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def refresh_session_is_active(session: RefreshSession, now: datetime) -> bool:
    return (
        session.revoked_at is None
        and as_utc(session.expires_at) > now
        and as_utc(session.absolute_expires_at) > now
    )


def rotate_refresh_session(session: RefreshSession, now: datetime) -> str:
    secret = secrets.token_urlsafe(48)
    session.token_hash = hash_refresh_secret(secret)
    session.expires_at = min(
        now + timedelta(days=settings.refresh_token_rolling_days),
        as_utc(session.absolute_expires_at),
    )
    return f"{session.id}.{secret}"

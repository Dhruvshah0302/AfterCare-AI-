import hashlib
import secrets
from datetime import datetime, timedelta, timezone

LINK_LIFETIME = timedelta(days=30)
VOICE_SESSION_LIFETIME = timedelta(minutes=15)


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)

def new_token() -> str:
    return secrets.token_urlsafe(32)

def hash_token(token:str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


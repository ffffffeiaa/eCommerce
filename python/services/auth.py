from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import time
from typing import Any

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from config import get_settings
from models.schemas import AuthUser
from services.database import (
    fetch_account_by_user_id,
    fetch_account_by_username,
    touch_account_login,
)

security = HTTPBearer(auto_error=False)


def authenticate_user(username: str, password: str) -> dict[str, Any]:
    account = fetch_account_by_username(username.strip())
    if not account or not account["is_active"]:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    if not verify_password(password, account["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    touch_account_login(account["user_id"])
    return account


def create_access_token(user_id: str) -> str:
    settings = get_settings()
    payload = {
        "sub": user_id,
        "exp": int(time.time()) + settings.auth_token_ttl_seconds,
        "iat": int(time.time()),
    }
    payload_bytes = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    payload_part = _b64encode(payload_bytes)
    signature = _sign(payload_part)
    return f"{payload_part}.{signature}"


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
) -> AuthUser:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Missing bearer token")

    user_id = _read_token(credentials.credentials)
    account = fetch_account_by_user_id(user_id)
    if not account or not account["is_active"]:
        raise HTTPException(status_code=401, detail="User is no longer active")
    return account_to_auth_user(account)


def account_to_auth_user(account: dict[str, Any]) -> AuthUser:
    return AuthUser(
        user_id=account["user_id"],
        username=account["username"],
        display_name=account["display_name"],
        city=account.get("city"),
        segments=account.get("segments", []),
        preferred_categories=account.get("preferred_categories", []),
    )


def hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or os.urandom(16)
    iterations = 260000
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return f"pbkdf2_sha256${iterations}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        algorithm, iterations_raw, salt_hex, digest_hex = stored_hash.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        iterations = int(iterations_raw)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(digest_hex)
    except (ValueError, TypeError):
        return False

    actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return hmac.compare_digest(actual, expected)


def _read_token(token: str) -> str:
    try:
        payload_part, signature = token.split(".", 1)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail="Invalid token") from exc

    if not hmac.compare_digest(_sign(payload_part), signature):
        raise HTTPException(status_code=401, detail="Invalid token signature")

    try:
        payload = json.loads(_b64decode(payload_part))
    except (ValueError, json.JSONDecodeError) as exc:
        raise HTTPException(status_code=401, detail="Invalid token payload") from exc

    if int(payload.get("exp", 0)) < int(time.time()):
        raise HTTPException(status_code=401, detail="Token expired")

    user_id = payload.get("sub")
    if not isinstance(user_id, str) or not user_id:
        raise HTTPException(status_code=401, detail="Invalid token subject")
    return user_id


def _sign(payload_part: str) -> str:
    secret = _token_secret()
    digest = hmac.new(secret, payload_part.encode("ascii"), hashlib.sha256).digest()
    return _b64encode(digest)


def _token_secret() -> bytes:
    settings = get_settings()
    seed = settings.llm_api_key or settings.database_url or "local-dev-secret"
    return hashlib.sha256(seed.encode("utf-8")).digest()


def _b64encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")


def _b64decode(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(value + padding)

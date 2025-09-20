from __future__ import annotations

import base64
import hashlib
import os
import time
from pathlib import Path
from typing import Any

import jwt  # PyJWT
import yaml

ROOT = Path(__file__).resolve().parents[3]
USERS_PATH = ROOT / "src" / "operator_ops" / "webui" / "users.yaml"
ALG = "HS256"


def _ensure_users():
    USERS_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not USERS_PATH.exists():
        USERS_PATH.write_text("users: []\n", encoding="utf-8")


def _pbkdf2(password: str, salt_b64: str, iters: int = 200_000) -> str:
    salt = base64.b64decode(salt_b64.encode("utf-8"))
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iters)
    return base64.b64encode(dk).decode("utf-8")


def load_users() -> dict[str, Any]:
    _ensure_users()
    return yaml.safe_load(USERS_PATH.read_text(encoding="utf-8")) or {"users": []}


def save_users(data: dict[str, Any]) -> None:
    USERS_PATH.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def create_user(username: str, password: str, role: str = "viewer") -> None:
    data = load_users()
    salt_b64 = base64.b64encode(os.urandom(16)).decode("utf-8")
    pwd_hash = _pbkdf2(password, salt_b64)
    # upsert
    users = [u for u in data.get("users", []) if u.get("username") != username]
    users.append(
        {"username": username, "role": role, "salt": salt_b64, "pwd": pwd_hash, "iters": 200_000}
    )
    data["users"] = users
    save_users(data)


def verify_password(username: str, password: str) -> dict[str, Any] | None:
    data = load_users()
    for u in data.get("users", []):
        if u.get("username") == username:
            salt_b64 = u.get("salt")
            if not salt_b64:
                return None
            return u if _pbkdf2(password, salt_b64) == u.get("pwd") else None
    return None


def _secret() -> str:
    s = os.getenv("WEBUI_JWT_SECRET", "")
    if not s:
        # explicit empty means JWT auth disabled
        return ""
    return s


def issue_jwt(username: str, role: str, ttl_hours: int = 8) -> str:
    secret = _secret()
    if not secret:
        raise RuntimeError("WEBUI_JWT_SECRET not set")
    now = int(time.time())
    payload = {"sub": username, "role": role, "iat": now, "exp": now + ttl_hours * 3600}
    return jwt.encode(payload, secret, algorithm=ALG)


def decode_jwt(token: str) -> dict[str, Any] | None:
    secret = _secret()
    if not secret:
        return None
    try:
        return jwt.decode(token, secret, algorithms=[ALG])
    except Exception:
        return None

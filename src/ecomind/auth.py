"""Two accounts: the AI Manager and the Employee (prototype login, no user database).

Passwords come ONLY from ECOMIND_MANAGER_PASSWORD / ECOMIND_EMPLOYEE_PASSWORD (.env or
environment). No password is stored in the code or the repository: an account whose
password is not set cannot sign in.
"""
from __future__ import annotations

import hmac
import os

from .llm import load_dotenv

ACCOUNTS = {
    "manager": {"role": "AI Manager", "env": "ECOMIND_MANAGER_PASSWORD"},
    "employee": {"role": "Employee", "env": "ECOMIND_EMPLOYEE_PASSWORD"},
}


def _password(user: str) -> str | None:
    load_dotenv()
    return os.getenv(ACCOUNTS[user]["env"], "").strip() or None


def accounts_without_password() -> list[str]:
    """Usernames that cannot sign in yet (password not set in .env)."""
    return [u for u in ACCOUNTS if _password(u) is None]


def login(username: str, password: str) -> str | None:
    """Return the role for valid credentials, else None (constant-time comparison)."""
    user = (username or "").strip().lower()
    if user not in ACCOUNTS:
        return None
    expected = _password(user)
    if expected is None or not password:
        return None
    return ACCOUNTS[user]["role"] if hmac.compare_digest(password.encode(), expected.encode()) else None

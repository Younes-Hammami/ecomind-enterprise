"""Two accounts: the AI Manager and the Employee (prototype login, no user database).

Passwords come from ECOMIND_MANAGER_PASSWORD / ECOMIND_EMPLOYEE_PASSWORD (.env or environment).
If one is not set, its documented demo password applies, so the prototype still runs
from a fresh clone. Set real passwords in .env before showing the app to anyone else.
"""
from __future__ import annotations

import hmac
import os

from .llm import load_dotenv

ACCOUNTS = {
    "manager": {"role": "AI Manager", "env": "ECOMIND_MANAGER_PASSWORD", "demo": "manager-demo"},
    "employee": {"role": "Employee", "env": "ECOMIND_EMPLOYEE_PASSWORD", "demo": "employee-demo"},
}


def _password(user: str) -> tuple[str, bool]:
    """(expected password, is_demo)."""
    load_dotenv()
    a = ACCOUNTS[user]
    pw = os.getenv(a["env"], "").strip()
    return (pw, False) if pw else (a["demo"], True)


def demo_accounts() -> list[str]:
    """Usernames still on their demo password."""
    return [u for u in ACCOUNTS if _password(u)[1]]


def login(username: str, password: str) -> str | None:
    """Return the role for valid credentials, else None (constant-time comparison)."""
    user = (username or "").strip().lower()
    if user not in ACCOUNTS:
        return None
    expected, _ = _password(user)
    return ACCOUNTS[user]["role"] if hmac.compare_digest(password.encode(), expected.encode()) else None

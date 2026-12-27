import hmac
import os

from fastapi import Header, HTTPException


def _require(env_name: str, role: str, provided: str) -> str:
    expected = os.getenv(env_name, "")
    if not expected:
        # Fail closed: a missing key never means "open access".
        raise HTTPException(status_code=503, detail="auth not configured")
    if not provided or not hmac.compare_digest(provided, expected):
        raise HTTPException(status_code=403, detail="forbidden")
    return role


def require_employee(x_api_key: str = Header(default="")) -> str:
    return _require("API_KEY_EMPLOYEE", "employee", x_api_key)


def require_reviewer(x_api_key: str = Header(default="")) -> str:
    return _require("API_KEY_REVIEWER", "reviewer", x_api_key)

import pytest
from fastapi import HTTPException

from api.middleware.auth import require_employee, require_reviewer


def test_missing_key_config_fails_closed(monkeypatch):
    monkeypatch.delenv("API_KEY_EMPLOYEE", raising=False)
    with pytest.raises(HTTPException) as err:
        require_employee("")
    assert err.value.status_code == 503


def test_wrong_key_is_forbidden(monkeypatch):
    monkeypatch.setenv("API_KEY_EMPLOYEE", "right")
    with pytest.raises(HTTPException) as err:
        require_employee("wrong")
    assert err.value.status_code == 403


def test_right_key_passes(monkeypatch):
    monkeypatch.setenv("API_KEY_EMPLOYEE", "right")
    assert require_employee("right") == "employee"


def test_reviewer_key_is_separate(monkeypatch):
    monkeypatch.setenv("API_KEY_EMPLOYEE", "employee-key")
    monkeypatch.setenv("API_KEY_REVIEWER", "reviewer-key")
    with pytest.raises(HTTPException):
        require_reviewer("employee-key")
    assert require_reviewer("reviewer-key") == "reviewer"

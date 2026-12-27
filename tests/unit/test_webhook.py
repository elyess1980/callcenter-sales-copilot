import os

from tools.definitions.idempotency_tool import check_and_mark
from tools.definitions.webhook_tool import build_ticket, sign, sign_body, verify_body


def test_sign_changes_with_body():
    assert sign({"a": 1}, "secret") != sign({"a": 2}, "secret")


def test_build_ticket_is_a_draft():
    ticket = build_ticket({"to": "x"}, "secret")
    assert ticket["status"] == "draft"
    assert ticket["signature"]


def test_verify_body_accepts_valid_signature():
    body = b'{"ticket": 12}'
    signature = sign_body(body, "secret")
    assert verify_body(body, "secret", signature) is True


def test_verify_body_rejects_other_secret():
    body = b'{"ticket": 12}'
    signature = sign_body(body, "secret")
    assert verify_body(body, "other", signature) is False


def test_idempotency_marks_first_call_only(tmp_path):
    os.environ["DB_PATH"] = str(tmp_path / "test.db")
    import importlib

    import tools.definitions.idempotency_tool as idem

    importlib.reload(idem)
    assert idem.check_and_mark("key-1") is True
    assert idem.check_and_mark("key-1") is False

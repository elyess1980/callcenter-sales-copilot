import hashlib
import hmac
import json


def sign(payload: dict, secret: str) -> str:
    body = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hmac.new(secret.encode(), body.encode(), hashlib.sha256).hexdigest()


def sign_body(body: bytes, secret: str) -> str:
    return hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


def verify_body(body: bytes, secret: str, signature: str) -> bool:
    if not secret or not signature:
        return False
    return hmac.compare_digest(sign_body(body, secret), signature)


def build_ticket(payload: dict, secret: str) -> dict:
    return {"payload": payload, "signature": sign(payload, secret), "status": "draft"}

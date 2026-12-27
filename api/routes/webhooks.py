import json
import os

from fastapi import APIRouter, Header, HTTPException, Request

from orchestration.logging_setup import get_logger
from tools.definitions.idempotency_tool import check_and_mark
from tools.definitions.webhook_tool import verify_body

router = APIRouter()


@router.post("/webhook")
async def webhook(
    request: Request,
    x_signature: str = Header(default=""),
    x_idempotency_key: str = Header(default=""),
):
    log = get_logger("webhook")
    secret = os.getenv("WEBHOOK_SECRET", "")
    if not secret:
        raise HTTPException(status_code=503, detail="webhook secret not configured")

    body = await request.body()
    if not verify_body(body, secret, x_signature):
        log.warning("bad_signature")
        raise HTTPException(status_code=401, detail="invalid signature")

    if not x_idempotency_key:
        raise HTTPException(status_code=400, detail="Idempotency-Key header required")
    if not check_and_mark(x_idempotency_key):
        log.info("duplicate_webhook")
        return {"status": "duplicate", "applied": False}

    try:
        payload = json.loads(body or b"{}")
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="invalid json") from None

    log.info("webhook_applied", keys=len(payload) if isinstance(payload, dict) else 0)
    return {"status": "accepted", "applied": True}

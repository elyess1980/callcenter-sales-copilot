import os

from orchestration.logging_setup import get_logger, hash_id
from tools.definitions.webhook_tool import build_ticket


def approval_gate_node(state: dict) -> dict:
    """Interrupt point. The graph stops here until a reviewer answers."""
    state["approval_required"] = True
    return state


def execute_action_node(state: dict) -> dict:
    log = get_logger("approval")
    action = state.get("pending_action") or {}
    state["approval_decided"] = True

    if not state.get("approved"):
        # Re-checked in code, never trusted from the model or the client.
        state["executed"] = False
        state["answer"] = "This action needs human approval. Nothing was sent."
        log.info("action_refused", user_hash=hash_id(state.get("user_id")), action=action.get("type"))
        return state

    secret = os.getenv("WEBHOOK_SECRET", "")
    if not secret:
        state["executed"] = False
        state["answer"] = "Action approved, but WEBHOOK_SECRET is missing. Nothing was sent."
        log.error("action_blocked_no_secret")
        return state

    ticket = build_ticket(
        {
            "type": action.get("type"),
            "draft": action.get("draft"),
            "user_id": state.get("user_id"),
            "thread_id": state.get("thread_id"),
            "reviewer": state.get("reviewer", "unknown"),
        },
        secret,
    )
    state["executed"] = True
    state["answer"] = (
        "Draft approved and signed for delivery. "
        f"Ticket status: {ticket['status']}. Signature: {ticket['signature'][:16]}..."
    )
    log.info("action_signed", action=action.get("type"), reviewer=state.get("reviewer"))
    return state

from orchestration.logging_setup import get_logger
from orchestration.runtime import get_router
from prompts.library.specialists_prompts import FOLLOWUP_PROMPT


def followup_node(state: dict) -> dict:
    log = get_logger("followup_agent")
    draft = ""
    try:
        draft = get_router().chat(
            [
                {"role": "system", "content": FOLLOWUP_PROMPT},
                {"role": "user", "content": state["redacted_query"]},
            ]
        ).strip()
    except Exception as exc:  # noqa: BLE001 - a failed draft must not break the graph
        log.warning("draft_failed", reason=type(exc).__name__)
    if not draft:
        draft = "Draft unavailable (model error). No action was taken."
    state["pending_action"] = {"type": "send_email", "draft": draft, "status": "draft"}
    state["specialist_results"] = state.get("specialist_results", []) + [
        {"agent": "followup", "result": "draft ready, approval required"}
    ]
    return state

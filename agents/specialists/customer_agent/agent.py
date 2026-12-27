import re

from agents.tool_loop import ToolError, call_tool
from orchestration.logging_setup import get_logger

CUSTOMER_ID = re.compile(r"\bC-\d+\b", re.IGNORECASE)


def _customer_id(state: dict) -> str | None:
    """The record id comes from the query. The actor identity still comes from auth."""
    match = CUSTOMER_ID.search(state.get("redacted_query", ""))
    if match:
        return match.group(0).upper()
    user_id = state.get("user_id", "")
    return user_id.upper() if CUSTOMER_ID.fullmatch(user_id) else None


def customer_node(state: dict) -> dict:
    log = get_logger("customer_agent")
    customer_id = _customer_id(state)
    if not customer_id:
        result = {"error": "no customer id in the query"}
    else:
        try:
            result = call_tool("customer", "customer_lookup", customer_id)
        except ToolError as exc:
            result = {"error": str(exc)}
            log.warning("tool_error", reason=str(exc))
    state["specialist_results"] = state.get("specialist_results", []) + [
        {"agent": "customer", "result": result}
    ]
    return state

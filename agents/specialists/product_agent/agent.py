from agents.tool_loop import ToolError, call_tool
from orchestration.logging_setup import get_logger


def product_node(state: dict) -> dict:
    log = get_logger("product_agent")
    try:
        result = call_tool("product", "rag_search", state["redacted_query"])
    except ToolError as exc:
        result = f"tool error: {exc}"
        log.warning("tool_error", reason=str(exc))
    state["specialist_results"] = state.get("specialist_results", []) + [
        {"agent": "product", "result": result}
    ]
    return state

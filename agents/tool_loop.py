from tools.registry import get_tool

MAX_CALLS = 2

ALLOWED_TOOLS = {
    "product": {"rag_search"},
    "customer": {"customer_lookup"},
    "followup": set(),
}


class ToolError(Exception):
    """Typed tool failure. The message never contains a secret or raw PII."""


def call_tool(agent: str, name: str, *args, calls: dict | None = None, **kwargs):
    allowed = ALLOWED_TOOLS.get(agent, set())
    if name not in allowed:
        raise ToolError(f"tool not allowed for {agent}: {name}")
    if calls is not None:
        used = calls.get(agent, 0)
        if used >= MAX_CALLS:
            raise ToolError(f"tool budget reached for {agent}")
        calls[agent] = used + 1
    tool = get_tool(name)
    try:
        return tool(*args, **kwargs)
    except Exception as exc:  # noqa: BLE001 - converted to a typed error
        raise ToolError(f"{name} failed: {type(exc).__name__}") from exc

from typing import TypedDict


class AgentState(TypedDict, total=False):
    thread_id: str
    user_id: str
    query: str
    redacted_query: str
    pii_map: dict
    intent: str
    next_agent: str
    specialist_results: list
    answer: str
    error: str | None
    approved: bool
    reviewer: str
    approval_required: bool
    approval_decided: bool
    executed: bool
    pending_action: dict | None
    iterations: int

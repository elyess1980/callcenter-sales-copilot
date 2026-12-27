import uuid

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph

from agents.approval import approval_gate_node, execute_action_node
from agents.orchestrator.agent import supervisor_node
from agents.specialists.customer_agent.agent import customer_node
from agents.specialists.followup_agent.agent import followup_node
from agents.specialists.product_agent.agent import product_node
from governance.guardrails.safety import input_guard, redact_pii, tidy_answer
from orchestration.cache import CACHE, cache_key
from orchestration.logging_setup import get_logger, hash_id
from orchestration.runtime import get_router
from orchestration.state import AgentState
from prompts.library.answer_prompts import ANSWER_PROMPT
from tools.bootstrap import register_defaults

register_defaults()

PENDING_NOTE = "Draft ready. A reviewer must approve it before anything is sent."


def answer_node(state: AgentState) -> AgentState:
    results = state.get("specialist_results", [])
    context = "\n".join(str(r) for r in results)
    try:
        text = get_router().chat(
            [
                {"role": "system", "content": ANSWER_PROMPT},
                {"role": "user", "content": f"Query: {state['redacted_query']}\nResults: {context}"},
            ],
            temperature=0.1,
        )
    except Exception as exc:  # noqa: BLE001 - degrade without leaking details
        get_logger("answer").error("answer_failed", reason=type(exc).__name__)
        text = "Service temporarily unavailable."
    state["answer"] = tidy_answer(text)
    return state


def route(state: AgentState) -> str:
    next_agent = state.get("next_agent", "FINISH")
    if next_agent in {"product", "customer", "followup"}:
        return next_agent
    return "answer"


def build_graph(checkpointer=None):
    graph = StateGraph(AgentState)
    graph.add_node("supervisor", supervisor_node)
    graph.add_node("product", product_node)
    graph.add_node("customer", customer_node)
    graph.add_node("followup", followup_node)
    graph.add_node("approval_gate", approval_gate_node)
    graph.add_node("execute_action", execute_action_node)
    graph.add_node("answer", answer_node)

    graph.set_entry_point("supervisor")
    graph.add_conditional_edges(
        "supervisor",
        route,
        {"product": "product", "customer": "customer", "followup": "followup", "answer": "answer"},
    )
    graph.add_edge("product", "supervisor")
    graph.add_edge("customer", "supervisor")
    graph.add_edge("followup", "approval_gate")
    graph.add_edge("approval_gate", "execute_action")
    graph.add_edge("execute_action", END)
    graph.add_edge("answer", END)

    return graph.compile(
        checkpointer=checkpointer or MemorySaver(),
        interrupt_before=["approval_gate"],
    )


_GRAPH = None


def get_graph():
    global _GRAPH
    if _GRAPH is None:
        _GRAPH = build_graph()
    return _GRAPH


def _config(thread_id: str) -> dict:
    return {"configurable": {"thread_id": thread_id}}


def _shape(out: dict, thread_id: str) -> dict:
    pending = out.get("pending_action")
    decided = bool(out.get("approval_decided"))
    if out.get("error"):
        status = "error"
    elif pending and not decided:
        status = "pending_approval"
    else:
        status = "completed"

    answer = tidy_answer(out.get("answer") or "")
    if status == "pending_approval":
        draft = tidy_answer((pending or {}).get("draft") or "")
        answer = f"{PENDING_NOTE}\n\n{draft}" if draft else PENDING_NOTE

    return {
        "answer": answer,
        "pending_action": pending if status == "pending_approval" else None,
        "status": status,
        "thread_id": thread_id,
    }


def run_query(user_id: str, query: str, thread_id: str | None = None) -> dict:
    log = get_logger("graph")
    thread_id = thread_id or f"{hash_id(user_id)}-{uuid.uuid4().hex[:12]}"
    try:
        clean = input_guard(query)
    except ValueError as exc:
        return {
            "answer": "I cannot process that request.",
            "pending_action": None,
            "status": "blocked",
            "error": str(exc),
            "thread_id": thread_id,
        }

    redacted, pii = redact_pii(clean)
    key = cache_key(user_id, redacted)
    cached = CACHE.get(key)
    if cached is not None:
        log.info("cache_hit", user_hash=hash_id(user_id))
        return cached

    state: AgentState = {
        "thread_id": thread_id,
        "user_id": user_id,
        "query": clean,
        "redacted_query": redacted,
        "pii_map": pii,
        "specialist_results": [],
        "iterations": 0,
        "approved": False,
        "executed": False,
    }
    try:
        out = get_graph().invoke(state, _config(thread_id))
    except Exception as exc:  # noqa: BLE001 - keep the API alive, do not leak details
        log.error("graph_failed", reason=type(exc).__name__)
        return {
            "answer": "Service temporarily unavailable.",
            "pending_action": None,
            "status": "error",
            "error": type(exc).__name__,
            "thread_id": thread_id,
        }

    result = _shape(out, thread_id)
    if result["status"] == "completed":
        CACHE.set(key, result)
    log.info("query_done", status=result["status"], user_hash=hash_id(user_id))
    return result


def approve_action(thread_id: str, approved: bool, reviewer: str = "reviewer") -> dict:
    """Apply a human decision and resume the graph. Approval is re-checked in code."""
    log = get_logger("graph")
    graph = get_graph()
    config = _config(thread_id)
    snapshot = graph.get_state(config)
    if not snapshot or not snapshot.values:
        return {"answer": "", "pending_action": None, "status": "not_found", "thread_id": thread_id}
    if not snapshot.values.get("pending_action"):
        return {
            "answer": "No pending action for this thread.",
            "pending_action": None,
            "status": "no_pending_action",
            "thread_id": thread_id,
        }

    graph.update_state(config, {"approved": bool(approved), "reviewer": reviewer})
    out = graph.invoke(None, config)
    log.info("approval_recorded", approved=bool(approved), reviewer=reviewer)
    return _shape(out, thread_id)

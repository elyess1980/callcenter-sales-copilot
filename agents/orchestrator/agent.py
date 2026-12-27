from orchestration.logging_setup import get_logger
from orchestration.runtime import get_router
from prompts.library.supervisor_prompt import ROUTE_SCHEMA, SUPERVISOR_PROMPT

ALLOWED = {"product", "customer", "followup", "FINISH"}
MAX_ITERATIONS = 6


def supervisor_node(state: dict) -> dict:
    log = get_logger("supervisor")
    state["iterations"] = state.get("iterations", 0) + 1
    if state["iterations"] > MAX_ITERATIONS:
        state["next_agent"] = "FINISH"
        log.warning("iteration_limit")
        return state

    messages = [
        {"role": "system", "content": SUPERVISOR_PROMPT},
        {
            "role": "user",
            "content": (
                f"Query: {state['redacted_query']}\n"
                f"Already collected: {[r.get('agent') for r in state.get('specialist_results', [])]}"
            ),
        },
    ]
    decision = {}
    try:
        decision = get_router().structured(messages, schema=ROUTE_SCHEMA)
    except Exception as exc:  # noqa: BLE001 - router already retried and fell back
        log.error("routing_failed", reason=type(exc).__name__)

    next_agent = decision.get("next_agent")
    if next_agent not in ALLOWED:
        next_agent = "FINISH"
    state["intent"] = str(decision.get("intent", "unknown"))[:64]
    state["next_agent"] = next_agent
    log.info("routed", next_agent=next_agent, iterations=state["iterations"])
    return state

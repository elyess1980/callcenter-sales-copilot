from agents.specialists.customer_agent.agent import _customer_id


def test_customer_id_from_query():
    state = {"redacted_query": "Show customer C-1 history", "user_id": "rep-1"}
    assert _customer_id(state) == "C-1"


def test_actor_id_is_not_used_as_customer_id():
    state = {"redacted_query": "Show the customer history", "user_id": "rep-1"}
    assert _customer_id(state) is None


def test_customer_id_can_come_from_authenticated_id():
    state = {"redacted_query": "show my history", "user_id": "c-42"}
    assert _customer_id(state) == "C-42"

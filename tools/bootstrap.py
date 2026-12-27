from tools.registry import register
from tools.definitions.rag_tool import rag_search, load_default
load_default()
from tools.definitions.sql_tool import customer_lookup
from tools.definitions.webhook_tool import build_ticket


def register_defaults():
    register("rag_search", rag_search)
    register("customer_lookup", customer_lookup)
    register("build_ticket", build_ticket)
# MCP servers

Not built in v1. The audit in `docs/phase0_audit.md` labels MCP as SKIP.

Reason: this copilot calls its own tools in the same process (registry + allow-list).
An MCP server is useful when another app must reuse these tools. Nothing needs it now.

Trigger to build one: a second app (for example the CRM) must call `rag_search` or
`customer_lookup` directly.

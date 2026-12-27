class FakeRouter:
    """Deterministic router for tests. `routes` is the scripted list of next_agent values."""

    def __init__(self, routes=None, answer="ok answer"):
        self.routes = list(routes or ["FINISH"])
        self.answer = answer
        self.last_usage = {}
        self.calls = []

    def _next(self):
        return self.routes.pop(0) if self.routes else "FINISH"

    def chat(self, messages, model=None, response_format=None, temperature=0.2):
        self.calls.append("chat")
        return self.answer

    def structured(self, messages, schema=None, model=None):
        self.calls.append("structured")
        return {"intent": "test", "next_agent": self._next(), "reason": "fake"}

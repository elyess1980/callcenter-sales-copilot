import os

os.environ.setdefault("GROQ_API_KEY", "fake")
os.environ.setdefault("WEBHOOK_SECRET", "test-secret")

from orchestration.cache import CACHE
from orchestration.graph import run_query
from orchestration.runtime import set_router
from tests.fakes import FakeRouter


def test_pending_answer_contains_the_draft():
    CACHE.clear()
    set_router(FakeRouter(routes=["followup", "FINISH"], answer="Dear Alice, thank you for your call."))
    out = run_query("rep-1", "draft a follow-up email for C-1")
    assert out["status"] == "pending_approval"
    assert "Dear Alice" in out["answer"]
    assert "approve" in out["answer"].lower()

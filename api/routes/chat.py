from fastapi import APIRouter, Depends

from api.middleware.auth import require_employee, require_reviewer
from api.schemas.request_models import ApproveRequest, ApproveResponse, ChatRequest, ChatResponse
from orchestration.graph import approve_action, run_query

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest, _role: str = Depends(require_employee)):
    out = run_query(req.user_id, req.query, thread_id=req.thread_id)
    return ChatResponse(
        answer=out.get("answer", ""),
        pending_action=out.get("pending_action"),
        status=out.get("status", "completed"),
        thread_id=out.get("thread_id", ""),
    )


@router.post("/approve", response_model=ApproveResponse)
def approve(req: ApproveRequest, reviewer: str = Depends(require_reviewer)):
    out = approve_action(req.thread_id, req.approved, reviewer=reviewer)
    return ApproveResponse(
        answer=out.get("answer", ""),
        pending_action=out.get("pending_action"),
        status=out.get("status", "error"),
        thread_id=out.get("thread_id", req.thread_id),
    )

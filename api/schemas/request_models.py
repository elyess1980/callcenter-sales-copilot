from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ChatRequest(StrictModel):
    user_id: str = Field(min_length=1, max_length=64)
    query: str = Field(min_length=1, max_length=2000)
    thread_id: str | None = Field(default=None, max_length=128)


class ChatResponse(StrictModel):
    answer: str
    pending_action: dict | None = None
    status: str = "completed"
    thread_id: str = ""


class ApproveRequest(StrictModel):
    thread_id: str = Field(min_length=1, max_length=128)
    approved: bool


class ApproveResponse(StrictModel):
    answer: str
    pending_action: dict | None = None
    status: str
    thread_id: str

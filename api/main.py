import os

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from api.middleware.correlation import CorrelationIdMiddleware
from api.routes.chat import router as chat_router
from api.routes.webhooks import router as webhook_router
from orchestration.logging_setup import configure_logging, get_logger

configure_logging()
log = get_logger("api")

app = FastAPI(
    title="CallCenter Sales Copilot",
    docs_url=None if os.getenv("APP_ENV") == "production" else "/docs",
    redoc_url=None,
)
app.add_middleware(CorrelationIdMiddleware)
app.include_router(chat_router)
app.include_router(webhook_router)


@app.on_event("startup")
def on_startup() -> None:
    log.info(
        "startup",
        app_env=os.getenv("APP_ENV", "development"),
        db_ok=os.path.exists(os.getenv("DB_PATH", "database/copilot.db")),
        employee_key_configured=bool(os.getenv("API_KEY_EMPLOYEE")),
        webhook_secret_configured=bool(os.getenv("WEBHOOK_SECRET")),
        graph_cache_ready=True,
    )


@app.get("/health")
def health():
    return {
        "status": "ok",
        "auth_configured": bool(os.getenv("API_KEY_EMPLOYEE")),
        "webhook_configured": bool(os.getenv("WEBHOOK_SECRET")),
    }


@app.exception_handler(Exception)
async def unhandled_error(request: Request, exc: Exception):
    log.error("unhandled_error", reason=type(exc).__name__)
    return JSONResponse(status_code=500, content={"detail": "internal error"})

from orchestration.router import ModelRouter

_router = ModelRouter()


def get_router() -> ModelRouter:
    return _router


def set_router(router) -> None:
    global _router
    _router = router

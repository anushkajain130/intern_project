# 11/12/2025 AAT, reviewd by APN

from fastapi import FastAPI

from app.db.init_db import init_db


# Attach database initialization to FastAPI startup.
# Ensures tables are present before serving traffic.
# Registers the handler on the given app instance.
def register_startup_event(app: FastAPI) -> None:
    """Attach database initialization to the FastAPI startup lifecycle."""

    @app.on_event("startup")
    def _startup() -> None:
        init_db()


# Placeholder for graceful shutdown logic.
# Extend to close resources like pools or message queues.
# Registers the handler on the given app instance.
def register_shutdown_event(app: FastAPI) -> None:
    """Placeholder for graceful shutdown hooks."""

    @app.on_event("shutdown")
    def _shutdown() -> None:
        return None

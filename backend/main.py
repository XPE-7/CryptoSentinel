import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from api.router import api_router
from config import get_settings
from services.database import sync_events_from_seed, sync_sources_from_registry
from services.events import bind_loop
from services.qdrant import ensure_collections
from services.scheduler import start_scheduler, stop_scheduler

# Without this, our own logger.info() calls (scheduler job outcomes,
# mainly) are silently swallowed — Python's root logger defaults to
# WARNING with no handler, and uvicorn only configures its own loggers.
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s: %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI):
    bind_loop(asyncio.get_running_loop())

    count = sync_sources_from_registry()
    print(f"[startup] synced {count} sources from sources.yaml")

    new_events = sync_events_from_seed()
    print(f"[startup] added {new_events} new seed events from events.yaml")

    ensure_collections()
    print("[startup] Qdrant collections ready")

    start_scheduler()
    print("[startup] scheduler started")

    yield

    stop_scheduler()


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(title="CryptoSentinel API", lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        # No cookie-based auth anywhere in this app, so there's no
        # reason to let credentials cross the CORS boundary.
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def security_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response

    app.include_router(api_router)

    return app


app = create_app()

from fastapi import APIRouter

from api import briefings, calendar, contradictions, health, sources, stream

api_router = APIRouter(prefix="/api")
api_router.include_router(health.router, tags=["health"])
api_router.include_router(briefings.router, tags=["briefings"])
api_router.include_router(calendar.router, tags=["calendar"])
api_router.include_router(contradictions.router, tags=["contradictions"])
api_router.include_router(sources.router, tags=["sources"])
api_router.include_router(stream.router, tags=["stream"])

import asyncio
import json

from fastapi import APIRouter, Request
from sse_starlette.sse import EventSourceResponse

from services.events import subscribe, unsubscribe

router = APIRouter()

# Sent periodically so proxies/load balancers don't time out an
# otherwise-idle connection — the frontend's EventSource ignores it.
KEEPALIVE_SECONDS = 20


@router.get("/stream")
async def stream(request: Request):
    queue = subscribe()

    async def event_generator():
        try:
            while True:
                if await request.is_disconnected():
                    break
                try:
                    event_name, data = await asyncio.wait_for(queue.get(), timeout=KEEPALIVE_SECONDS)
                    yield {"event": event_name, "data": json.dumps(data, default=str)}
                except asyncio.TimeoutError:
                    yield {"event": "keepalive", "data": ""}
        finally:
            unsubscribe(queue)

    return EventSourceResponse(event_generator())

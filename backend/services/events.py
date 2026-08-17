"""
A tiny in-process pub/sub used to bridge the agent pipeline (which can
run on a background thread, via APScheduler or a manual trigger) to the
SSE endpoint (which lives on the FastAPI event loop).

finalizer_node calls `publish()` synchronously — it doesn't know or care
whether anyone is listening. api/stream.py subscribes an asyncio.Queue
per connected client and forwards whatever comes through.
"""

import asyncio

_subscribers: list[asyncio.Queue] = []
_loop: asyncio.AbstractEventLoop | None = None


def bind_loop(loop: asyncio.AbstractEventLoop) -> None:
    """Called once from main.py's lifespan so publish() can reach the event loop from any thread."""
    global _loop
    _loop = loop


def subscribe() -> asyncio.Queue:
    queue: asyncio.Queue = asyncio.Queue()
    _subscribers.append(queue)
    return queue


def unsubscribe(queue: asyncio.Queue) -> None:
    if queue in _subscribers:
        _subscribers.remove(queue)


def publish(event_name: str, data: dict) -> None:
    """
    Safe to call from any thread. If nothing is listening yet (no
    subscribers, or the loop isn't bound — e.g. during a standalone
    script run) this is a silent no-op rather than an error.

    Puts the raw (event_name, data) pair on each subscriber's queue —
    api/stream.py decides how that becomes SSE wire format. Encoding it
    to JSON here would bake in an assumption about the transport.
    """
    if _loop is None or not _subscribers:
        return

    for queue in list(_subscribers):
        _loop.call_soon_threadsafe(queue.put_nowait, (event_name, data))

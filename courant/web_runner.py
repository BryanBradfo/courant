"""Helpers to run the FastAPI app via uvicorn.

Kept separate from web.py so `web.py` stays pure FastAPI / no uvicorn config —
testable with httpx.AsyncClient without spinning a real server.
"""
from __future__ import annotations

import logging
import socket

import uvicorn

from courant.events_bus import EventBus
from courant.service import ReminderService
from courant.web import create_app

logger = logging.getLogger(__name__)


# An SSE stream (/api/stream) never finishes on its own, and uvicorn waits for
# open connections before exiting, so `courant stop` would hang for as long as
# a browser tab stays open. _Server ends the streams itself; this bound is the
# safety net for anything that still lingers.
GRACEFUL_SHUTDOWN_SECONDS = 2


class _Server(uvicorn.Server):
    """uvicorn server that ends the live event streams before shutting down."""

    def __init__(self, config: uvicorn.Config, bus: EventBus | None) -> None:
        super().__init__(config)
        self._bus = bus

    async def shutdown(self, sockets: list[socket.socket] | None = None) -> None:
        if self._bus is not None:
            self._bus.close()
        await super().shutdown(sockets=sockets)


def build_server(
    service: ReminderService,
    host: str = "127.0.0.1",
    port: int = 8765,
    bus: EventBus | None = None,
) -> uvicorn.Server:
    """Configure uvicorn for the app without starting it."""
    app = create_app(service, bus=bus)
    config = uvicorn.Config(
        app=app,
        host=host,
        port=port,
        log_level="info",
        access_log=False,  # very noisy at every HTMX poll
        timeout_graceful_shutdown=GRACEFUL_SHUTDOWN_SECONDS,
    )
    return _Server(config, bus)


def run_server(
    service: ReminderService,
    host: str = "127.0.0.1",
    port: int = 8765,
    bus: EventBus | None = None,
) -> None:
    """Block until uvicorn shuts down (SIGINT/SIGTERM)."""
    server = build_server(service, host=host, port=port, bus=bus)
    logger.info("Web UI listening on http://%s:%d", host, port)
    server.run()

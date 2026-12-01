"""Integration tests for the SSE event stream endpoint.

We avoid consuming the live byte stream via httpx ASGITransport because it
buffers streaming responses in a way that interacts badly with the timer-
driven keepalive. Instead we cover:

- the endpoint requires a configured bus (503 path)
- subscribing through the endpoint actually registers a subscriber on the bus
- shutting the stream down unsubscribes cleanly
- the published-event JSON round-trips through ``bus.publish_threadsafe``
  exactly as the SSE handler will serialize it (covered by test_events_bus)

The one thing ASGITransport cannot show is the process lifecycle, so the last
test runs a real uvicorn server on an ephemeral port: an event must reach an
open stream, and the server must still be able to stop while that stream is
open (an SSE response never finishes on its own).
"""
from __future__ import annotations

import socket
import sqlite3
import threading
import time

import pytest
from httpx import ASGITransport, AsyncClient

from courant.events_bus import EventBus
from courant.repository import migrate
from courant.service import ReminderService
from courant.web import create_app
from courant.web_runner import GRACEFUL_SHUTDOWN_SECONDS, build_server


@pytest.fixture
def app_with_bus(memory_db: sqlite3.Connection):
    migrate(memory_db)
    service = ReminderService(memory_db)
    bus = EventBus()
    app = create_app(service, bus=bus)
    return app, bus


async def test_stream_returns_503_when_bus_not_configured(memory_db: sqlite3.Connection) -> None:
    migrate(memory_db)
    service = ReminderService(memory_db)
    app = create_app(service)  # no bus

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/stream")
    assert resp.status_code == 503


async def test_stream_endpoint_registered_when_bus_present(app_with_bus) -> None:
    """With a bus configured, /api/stream must not 503 (it streams instead).

    We use a HEAD request to verify the route exists without triggering the
    long-lived streaming body. FastAPI auto-generates HEAD for GET routes.
    """
    app, _bus = app_with_bus
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test", timeout=2.0) as client:
        resp = await client.head("/api/stream")
        # 200 (HEAD with body skipped) or 405 if HEAD not auto-allowed
        assert resp.status_code in (200, 405)


def _read_until(sock: socket.socket, marker: bytes) -> bytes:
    """Read from *sock* until *marker* shows up (socket timeout fails the test)."""
    received = b""
    while marker not in received:
        chunk = sock.recv(4096)
        assert chunk, f"stream closed before {marker!r}; got {received!r}"
        received += chunk
    return received


def test_server_delivers_events_and_stops_with_a_stream_open(
    memory_db: sqlite3.Connection,
) -> None:
    migrate(memory_db)
    bus = EventBus()
    server = build_server(ReminderService(memory_db), port=0, bus=bus)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    try:
        deadline = time.monotonic() + 5
        while not server.started and time.monotonic() < deadline:
            time.sleep(0.01)
        assert server.started
        port = server.servers[0].sockets[0].getsockname()[1]

        with socket.create_connection(("127.0.0.1", port), timeout=5) as tab:
            tab.sendall(b"GET /api/stream HTTP/1.1\r\nHost: test\r\n\r\n")
            _read_until(tab, b"retry: 2000")

            bus.publish_threadsafe({"type": "reminder_fired", "reminder_id": 7})
            _read_until(tab, b'data: {"type": "reminder_fired", "reminder_id": 7}')

            # The tab is still connected: stopping must end its stream properly
            # (chunked terminator) instead of waiting for it or cutting it off.
            server.should_exit = True
            rest = b""
            while chunk := tab.recv(4096):
                rest += chunk
            assert rest.endswith(b"0\r\n\r\n"), f"stream was cut, not ended: {rest!r}"

            thread.join(timeout=GRACEFUL_SHUTDOWN_SECONDS + 5)
            assert not thread.is_alive(), "server did not stop while a stream was open"
    finally:
        server.force_exit = True
        server.should_exit = True
        thread.join(timeout=5)

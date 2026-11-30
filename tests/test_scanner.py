"""Unit tests for the async TCP connect scanner."""

import asyncio
import socket
from unittest.mock import patch

import pytest

from port_scanner.models import PortState, ResolvedTarget
from port_scanner.scanner import run_scan


def _get_unused_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


@pytest.mark.asyncio
async def test_scan_open_and_closed_ports():
    async def handle_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        writer.write(b"SSH-2.0-TestBanner\r\n")
        await writer.drain()
        writer.close()
        await writer.wait_closed()

    server = await asyncio.start_server(handle_client, "127.0.0.1", 0)
    open_port = server.sockets[0].getsockname()[1]
    closed_port = _get_unused_port()

    try:
        target = ResolvedTarget(original="127.0.0.1", ip="127.0.0.1")
        summary = await run_scan(
            targets=[target],
            ports=[open_port, closed_port],
            timeout=3.0,
            concurrency=10,
            grab_banners=True,
        )
    finally:
        server.close()
        await server.wait_closed()

    by_port = {r.port: r for r in summary.results}
    assert by_port[open_port].state == PortState.OPEN
    assert "SSH-2.0-TestBanner" in by_port[open_port].banner
    assert by_port[closed_port].state == PortState.CLOSED
    assert summary.open_count == 1
    assert summary.closed_count == 1


@pytest.mark.asyncio
async def test_scan_filtered_port_on_timeout():
    async def hang(*args, **kwargs):
        await asyncio.sleep(5)

    target = ResolvedTarget(original="127.0.0.1", ip="127.0.0.1")
    with patch("port_scanner.scanner.asyncio.open_connection", side_effect=hang):
        summary = await run_scan(
            targets=[target],
            ports=[8080],
            timeout=0.05,
            concurrency=5,
        )

    assert len(summary.results) == 1
    assert summary.results[0].state == PortState.FILTERED
    assert summary.filtered_count == 1


@pytest.mark.asyncio
async def test_scan_invalid_parameters():
    target = ResolvedTarget(original="127.0.0.1", ip="127.0.0.1")
    with pytest.raises(ValueError, match="Concurrency"):
        await run_scan([target], [80], concurrency=0)
    with pytest.raises(ValueError, match="Timeout"):
        await run_scan([target], [80], timeout=0)

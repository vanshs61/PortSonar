"""Unit tests for hybrid banner grabbing."""

import asyncio

import pytest

from port_scanner.banner import grab_banner


@pytest.mark.asyncio
async def test_grab_passive_banner():
    async def handle(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        writer.write(b"220 Welcome to TestFTP\r\n")
        await writer.drain()
        writer.close()
        await writer.wait_closed()

    server = await asyncio.start_server(handle, "127.0.0.1", 0)
    port = server.sockets[0].getsockname()[1]

    try:
        reader, writer = await asyncio.open_connection("127.0.0.1", port)
        banner = await grab_banner(reader, writer, "127.0.0.1", port, timeout=1.0)
        writer.close()
        await writer.wait_closed()
    finally:
        server.close()
        await server.wait_closed()

    assert banner == "220 Welcome to TestFTP"


@pytest.mark.asyncio
async def test_grab_active_http_fallback_banner():
    async def handle(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        # Wait for client probe before responding.
        req = await reader.read(1024)
        if b"HEAD / HTTP" in req:
            writer.write(b"HTTP/1.0 200 OK\r\nServer: TestHTTP\r\n\r\n")
            await writer.drain()
        writer.close()
        await writer.wait_closed()

    server = await asyncio.start_server(handle, "127.0.0.1", 0)
    port = server.sockets[0].getsockname()[1]

    try:
        reader, writer = await asyncio.open_connection("127.0.0.1", port)
        banner = await grab_banner(reader, writer, "127.0.0.1", port, timeout=0.2)
        writer.close()
        await writer.wait_closed()
    finally:
        server.close()
        await server.wait_closed()

    assert "HTTP/1.0 200 OK" in banner
    assert "Server: TestHTTP" in banner

"""Hybrid TCP banner grabbing (passive greeting + HTTP fallback probe)."""

from __future__ import annotations

import asyncio
import logging

logger = logging.getLogger(__name__)

_MAX_BANNER_BYTES = 1024
_MAX_DISPLAY_LEN = 120


def _sanitize_banner(raw: bytes) -> str:
    """Decode raw bytes into a clean, single-line printable string."""
    text = raw.decode("utf-8", errors="replace")
    # Collapse newlines/tabs and strip non-printable control characters.
    cleaned = "".join(ch if (32 <= ord(ch) <= 126) else " " for ch in text)
    normalized = " ".join(cleaned.split())
    if len(normalized) > _MAX_DISPLAY_LEN:
        return normalized[: _MAX_DISPLAY_LEN - 3] + "..."
    return normalized


async def grab_banner(
    reader: asyncio.StreamReader,
    writer: asyncio.StreamWriter,
    host: str,
    port: int,
    timeout: float = 1.5,
) -> str:
    """Attempt to grab a service banner from an already-open TCP connection.

    1. Passive phase: wait briefly for an immediate server greeting (e.g., SSH, FTP, SMTP).
    2. Active fallback: if no greeting arrives, send a lightweight HTTP HEAD probe.
    """
    read_timeout = min(timeout, 1.0)

    # Phase 1: Passive greeting read
    try:
        data = await asyncio.wait_for(reader.read(_MAX_BANNER_BYTES), timeout=read_timeout)
        if data:
            return _sanitize_banner(data)
    except asyncio.TimeoutError:
        logger.debug("No passive banner on %s:%d; trying HTTP probe.", host, port)
    except OSError as exc:
        logger.debug("Passive banner read failed on %s:%d: %s", host, port, exc)
        return ""

    # Phase 2: Lightweight active HTTP HEAD probe
    try:
        probe = f"HEAD / HTTP/1.0\r\nHost: {host}\r\nUser-Agent: Portsonar/0.1\r\n\r\n"
        writer.write(probe.encode("ascii", errors="ignore"))
        await asyncio.wait_for(writer.drain(), timeout=read_timeout)
        data = await asyncio.wait_for(reader.read(_MAX_BANNER_BYTES), timeout=read_timeout)
        if data:
            return _sanitize_banner(data)
    except (asyncio.TimeoutError, OSError) as exc:
        logger.debug("Active probe failed on %s:%d: %s", host, port, exc)

    return ""

"""Asynchronous TCP connect port scanner engine."""

from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import Callable

from port_scanner.banner import grab_banner
from port_scanner.models import PortResult, PortState, ResolvedTarget, ScanSummary
from port_scanner.ports import lookup_service

logger = logging.getLogger(__name__)

ProgressCallback = Callable[[PortResult], None]


async def _close_writer(writer: asyncio.StreamWriter | None) -> None:
    if writer is None:
        return
    try:
        writer.close()
        await writer.wait_closed()
    except OSError:
        pass


async def scan_port(
    target: ResolvedTarget,
    port: int,
    timeout: float,
    semaphore: asyncio.Semaphore,
    grab_banners: bool = False,
) -> PortResult:
    """Scan a single TCP port on a target host and classify its state."""
    async with semaphore:
        start = time.perf_counter()
        writer: asyncio.StreamWriter | None = None
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(target.ip, port),
                timeout=timeout,
            )
            latency_ms = (time.perf_counter() - start) * 1000.0
            service = lookup_service(port)
            banner = ""
            if grab_banners:
                banner = await grab_banner(reader, writer, target.original, port, timeout=timeout)

            logger.debug("OPEN %s (%s):%d [%s] %.1fms", target.original, target.ip, port, service, latency_ms)
            return PortResult(
                host=target.original,
                ip=target.ip,
                port=port,
                state=PortState.OPEN,
                service=service,
                banner=banner,
                latency_ms=latency_ms,
            )
        except ConnectionRefusedError:
            latency_ms = (time.perf_counter() - start) * 1000.0
            logger.debug("CLOSED %s:%d", target.ip, port)
            return PortResult(
                host=target.original,
                ip=target.ip,
                port=port,
                state=PortState.CLOSED,
                service=lookup_service(port),
                latency_ms=latency_ms,
            )
        except (asyncio.TimeoutError, TimeoutError):
            latency_ms = (time.perf_counter() - start) * 1000.0
            logger.debug("FILTERED (timeout) %s:%d", target.ip, port)
            return PortResult(
                host=target.original,
                ip=target.ip,
                port=port,
                state=PortState.FILTERED,
                service=lookup_service(port),
                latency_ms=latency_ms,
            )
        except OSError as exc:
            latency_ms = (time.perf_counter() - start) * 1000.0
            logger.debug("FILTERED (OSError: %s) %s:%d", exc, target.ip, port)
            return PortResult(
                host=target.original,
                ip=target.ip,
                port=port,
                state=PortState.FILTERED,
                service=lookup_service(port),
                latency_ms=latency_ms,
            )
        finally:
            await _close_writer(writer)


async def run_scan(
    targets: list[ResolvedTarget],
    ports: list[int],
    timeout: float = 1.0,
    concurrency: int = 100,
    grab_banners: bool = False,
    on_result: ProgressCallback | None = None,
) -> ScanSummary:
    """Scan all (target, port) pairs concurrently and return a ScanSummary.

    Partial results are preserved if the scan is cancelled (e.g., via Ctrl+C).
    """
    if concurrency < 1:
        raise ValueError("Concurrency (-t/--threads) must be at least 1.")
    if timeout <= 0:
        raise ValueError("Timeout (--timeout) must be greater than 0.")

    semaphore = asyncio.Semaphore(concurrency)
    total_planned = len(targets) * len(ports)
    results: list[PortResult] = []
    interrupted = False

    tasks = [
        asyncio.create_task(
            scan_port(
                target=target,
                port=port,
                timeout=timeout,
                semaphore=semaphore,
                grab_banners=grab_banners,
            )
        )
        for target in targets
        for port in ports
    ]

    start_time = time.perf_counter()
    try:
        for coro in asyncio.as_completed(tasks):
            result = await coro
            results.append(result)
            if on_result is not None:
                on_result(result)
    except (asyncio.CancelledError, KeyboardInterrupt):
        interrupted = True
        for task in tasks:
            if not task.done():
                task.cancel()
        # Drain cancelled tasks cleanly without raising.
        settled = await asyncio.gather(*tasks, return_exceptions=True)
        for item in settled:
            if isinstance(item, PortResult) and item not in results:
                results.append(item)

    duration = time.perf_counter() - start_time
    results.sort(key=lambda r: (r.ip, r.port))

    return ScanSummary(
        targets=targets,
        total_ports_planned=total_planned,
        duration_seconds=duration,
        interrupted=interrupted,
        results=results,
    )

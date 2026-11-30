"""Command-line interface for Portsonar (Async TCP Port Scanner)."""

from __future__ import annotations

import argparse
import asyncio
import logging
import sys
import time

from rich.logging import RichHandler

from port_scanner import __version__
from port_scanner.benchmark import run_benchmark
from port_scanner.display import console, create_progress, print_banner, render_results
from port_scanner.exporter import export_results, validate_output_path
from port_scanner.models import PortResult, ScanSummary
from port_scanner.ports import parse_ports
from port_scanner.scanner import run_scan
from port_scanner.targets import parse_targets


def build_parser() -> argparse.ArgumentParser:
    """Build and return the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="portsonar",
        description="Portsonar — Asynchronous TCP Port Scanner with banner grabbing, CIDR support, and JSON/CSV export.",
        epilog="DISCLAIMER: Only scan hosts and networks you own or have explicit authorization to test.",
    )
    parser.add_argument(
        "target",
        help="Target IP, hostname, comma-separated list, or IPv4 CIDR range (e.g. 127.0.0.1, 192.168.1.0/24).",
    )
    parser.add_argument(
        "-p",
        "--ports",
        default=None,
        help="Port selection: single (80), range (1-1024), or list (22,80,443). Defaults to top 50 common ports.",
    )
    parser.add_argument(
        "--top-ports",
        action="store_true",
        help="Scan the built-in list of top 50 common TCP ports.",
    )
    parser.add_argument(
        "-t",
        "--threads",
        type=int,
        default=100,
        help="Maximum concurrent connection attempts (default: 100).",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=1.0,
        help="Connection timeout per port in seconds (default: 1.0).",
    )
    parser.add_argument(
        "-b",
        "--banner",
        action="store_true",
        help="Attempt banner grabbing on open ports.",
    )
    parser.add_argument(
        "-a",
        "--all",
        action="store_true",
        help="Show closed and filtered ports in addition to open ports.",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="Export results to a .json or .csv file.",
    )
    parser.add_argument(
        "--benchmark",
        action="store_true",
        help="Run sequential vs. concurrent benchmark on the specified target and ports.",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable verbose debug logging.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def _configure_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.WARNING
    logging.basicConfig(
        level=level,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler(console=console, show_path=False, rich_tracebacks=True)],
    )


def main(argv: list[str] | None = None) -> int:
    """CLI entry point returning exit status code."""
    parser = build_parser()
    args = parser.parse_args(argv)
    _configure_logging(args.verbose)

    try:
        if args.threads < 1:
            raise ValueError("Concurrency (-t/--threads) must be at least 1.")
        if args.timeout <= 0:
            raise ValueError("Timeout (--timeout) must be greater than 0.")
        if args.output:
            validate_output_path(args.output)

        ports = parse_ports(args.ports, top_ports=args.top_ports)
        targets = parse_targets(args.target)
    except ValueError as exc:
        console.print(f"[bold red]Input Error:[/bold red] {exc}")
        return 2

    print_banner(
        target_count=len(targets),
        port_count=len(ports),
        concurrency=args.threads,
        timeout=args.timeout,
    )

    if args.benchmark:
        try:
            _, summary = asyncio.run(
                run_benchmark(
                    targets=targets,
                    ports=ports,
                    timeout=args.timeout,
                    concurrency=args.threads,
                )
            )
        except KeyboardInterrupt:
            console.print("\n[yellow]Benchmark interrupted by user.[/yellow]")
            return 130

        render_results(summary, show_all=args.all, show_banners=False)
        if args.output:
            out_path = export_results(summary, args.output)
            console.print(f"[green]Results saved to:[/green] {out_path}")
        return 0

    partial_results: list[PortResult] = []
    start_time = time.perf_counter()
    summary: ScanSummary | None = None

    async def _execute_scan() -> ScanSummary:
        total = len(targets) * len(ports)
        with create_progress() as progress:
            task_id = progress.add_task("Scanning ports...", total=total)

            def _on_result(res: PortResult) -> None:
                partial_results.append(res)
                progress.advance(task_id)

            return await run_scan(
                targets=targets,
                ports=ports,
                timeout=args.timeout,
                concurrency=args.threads,
                grab_banners=args.banner,
                on_result=_on_result,
            )

    try:
        summary = asyncio.run(_execute_scan())
    except KeyboardInterrupt:
        partial_results.sort(key=lambda r: (r.ip, r.port))
        summary = ScanSummary(
            targets=targets,
            total_ports_planned=len(targets) * len(ports),
            duration_seconds=time.perf_counter() - start_time,
            interrupted=True,
            results=partial_results,
        )

    assert summary is not None
    render_results(summary, show_all=args.all, show_banners=args.banner)

    if args.output:
        out_path = export_results(summary, args.output)
        console.print(f"[green]Results saved to:[/green] {out_path}")

    return 130 if summary.interrupted else 0


if __name__ == "__main__":
    sys.exit(main())

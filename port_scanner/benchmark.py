"""Sequential vs. concurrent scan benchmarking."""

from __future__ import annotations

from rich.table import Table

from port_scanner.display import console, create_progress
from port_scanner.models import ResolvedTarget, ScanSummary
from port_scanner.scanner import run_scan


async def run_benchmark(
    targets: list[ResolvedTarget],
    ports: list[int],
    timeout: float,
    concurrency: int,
) -> tuple[ScanSummary, ScanSummary]:
    """Run sequential (concurrency=1) and concurrent scans, then display comparison."""
    total_tasks = len(targets) * len(ports)

    with create_progress() as progress:
        seq_task = progress.add_task("Benchmark [1/2]: Sequential (c=1)", total=total_tasks)
        seq_summary = await run_scan(
            targets=targets,
            ports=ports,
            timeout=timeout,
            concurrency=1,
            grab_banners=False,
            on_result=lambda _: progress.advance(seq_task),
        )

        conc_task = progress.add_task(
            f"Benchmark [2/2]: Concurrent (c={concurrency})", total=total_tasks
        )
        conc_summary = await run_scan(
            targets=targets,
            ports=ports,
            timeout=timeout,
            concurrency=concurrency,
            grab_banners=False,
            on_result=lambda _: progress.advance(conc_task),
        )

    speedup = (
        seq_summary.duration_seconds / conc_summary.duration_seconds
        if conc_summary.duration_seconds > 0
        else 0.0
    )

    table = Table(title="Benchmark: Sequential vs. Concurrent", header_style="bold cyan")
    table.add_column("Mode", style="bold")
    table.add_column("Concurrency", justify="right")
    table.add_column("Ports Scanned", justify="right")
    table.add_column("Open Found", justify="right", style="green")
    table.add_column("Duration", justify="right", style="bold yellow")

    table.add_row(
        "Sequential",
        "1",
        str(seq_summary.scanned_count),
        str(seq_summary.open_count),
        f"{seq_summary.duration_seconds:.3f}s",
    )
    table.add_row(
        "Concurrent",
        str(concurrency),
        str(conc_summary.scanned_count),
        str(conc_summary.open_count),
        f"{conc_summary.duration_seconds:.3f}s",
    )
    console.print(table)
    console.print(f"[bold green]Speedup:[/bold green] {speedup:.2f}x faster with concurrency={concurrency}\n")

    return seq_summary, conc_summary

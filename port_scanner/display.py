"""Rich terminal UI for scan progress, results tables, and summaries."""

from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.progress import (
    BarColumn,
    MofNCompleteColumn,
    Progress,
    SpinnerColumn,
    TextColumn,
    TimeElapsedColumn,
)
from rich.table import Table

from port_scanner.models import PortState, ScanSummary

console = Console()


_ASCII_LOGO = """\
████   ███  ████  █████  ████  ███  █   █  ███  ████  
█   █ █   █ █   █   █   █     █   █ ██  █ █   █ █   █ 
████  █   █ ████    █    ███  █   █ █ █ █ █████ ████  
█     █   █ █  █    █       █ █   █ █  ██ █   █ █  █  
█      ███  █   █   █   ████   ███  █   █ █   █ █   █ """


def print_banner(target_count: int, port_count: int, concurrency: int, timeout: float) -> None:
    """Print a clean startup header with ethical-use reminder."""
    console.print(f"[bold cyan]{_ASCII_LOGO}[/bold cyan]")
    console.print(
        Panel.fit(
            f"[bold cyan]Portsonar[/bold cyan] [dim]— Async TCP Port Scanner[/dim]\n"
            f"Targets: [bold]{target_count}[/bold] | Ports/Host: [bold]{port_count}[/bold] | "
            f"Concurrency: [bold]{concurrency}[/bold] | Timeout: [bold]{timeout}s[/bold]\n"
            f"[dim]Authorized use only: scan only networks you own or have permission to test.[/dim]",
            border_style="cyan",
        )
    )


def create_progress() -> Progress:
    """Create a Rich progress bar for tracking port scans."""
    return Progress(
        SpinnerColumn(),
        TextColumn("[bold blue]{task.description}"),
        BarColumn(),
        MofNCompleteColumn(),
        TimeElapsedColumn(),
        console=console,
        transient=True,
    )


def _state_badge(state: PortState) -> str:
    if state == PortState.OPEN:
        return "[bold green]OPEN[/bold green]"
    if state == PortState.CLOSED:
        return "[red]CLOSED[/red]"
    return "[yellow]FILTERED[/yellow]"


def render_results(summary: ScanSummary, show_all: bool = False, show_banners: bool = False) -> None:
    """Render scan results table and summary statistics."""
    if summary.interrupted:
        console.print("\n[bold yellow]Scan interrupted by user (Ctrl+C) — displaying partial results.[/bold yellow]")

    displayed = (
        summary.results
        if show_all
        else [r for r in summary.results if r.state == PortState.OPEN]
    )

    if displayed:
        table = Table(title="Scan Results", show_lines=False, header_style="bold magenta")
        table.add_column("Host", style="cyan", no_wrap=True)
        table.add_column("IP", style="dim", no_wrap=True)
        table.add_column("Port", justify="right", style="bold")
        table.add_column("State", justify="center")
        table.add_column("Service", style="white")
        table.add_column("Latency", justify="right", style="dim")
        if show_banners:
            table.add_column("Banner", style="green")

        for res in displayed:
            row = [
                res.host,
                res.ip,
                f"{res.port}/tcp",
                _state_badge(res.state),
                res.service,
                f"{res.latency_ms:.1f}ms",
            ]
            if show_banners:
                row.append(res.banner or "-")
            table.add_row(*row)

        console.print(table)
    else:
        msg = "No ports scanned." if summary.scanned_count == 0 else "No open ports found."
        console.print(f"[yellow]{msg}[/yellow]")

    console.print(
        f"\n[bold]Summary:[/bold] Scanned [bold]{summary.scanned_count}[/bold]/{summary.total_ports_planned} "
        f"ports in [bold]{summary.duration_seconds:.2f}s[/bold] — "
        f"[green]{summary.open_count} open[/green], "
        f"[red]{summary.closed_count} closed[/red], "
        f"[yellow]{summary.filtered_count} filtered[/yellow]"
    )

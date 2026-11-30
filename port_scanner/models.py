"""Data models for scan targets, port results, and scan summaries."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class PortState(str, Enum):
    """Possible TCP port states."""

    OPEN = "open"
    CLOSED = "closed"
    FILTERED = "filtered"


@dataclass(frozen=True, slots=True)
class ResolvedTarget:
    """A validated target host with its resolved IPv4 address."""

    original: str
    ip: str


@dataclass(slots=True)
class PortResult:
    """Result of scanning a single TCP port on a target host."""

    host: str
    ip: str
    port: int
    state: PortState
    service: str = "unknown"
    banner: str = ""
    latency_ms: float = 0.0

    def to_dict(self) -> dict[str, object]:
        """Convert the result to a JSON/CSV-serializable dictionary."""
        return {
            "host": self.host,
            "ip": self.ip,
            "port": self.port,
            "state": self.state.value,
            "service": self.service,
            "banner": self.banner,
            "latency_ms": round(self.latency_ms, 2),
        }


@dataclass(slots=True)
class ScanSummary:
    """Aggregated results and timing metadata for a completed or interrupted scan."""

    targets: list[ResolvedTarget]
    total_ports_planned: int
    duration_seconds: float
    interrupted: bool = False
    results: list[PortResult] = field(default_factory=list)

    @property
    def open_count(self) -> int:
        return sum(1 for r in self.results if r.state == PortState.OPEN)

    @property
    def closed_count(self) -> int:
        return sum(1 for r in self.results if r.state == PortState.CLOSED)

    @property
    def filtered_count(self) -> int:
        return sum(1 for r in self.results if r.state == PortState.FILTERED)

    @property
    def scanned_count(self) -> int:
        return len(self.results)

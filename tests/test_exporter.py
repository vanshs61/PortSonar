"""Unit tests for JSON and CSV result exporting."""

import csv
import json
from pathlib import Path

import pytest

from port_scanner.exporter import export_results, validate_output_path
from port_scanner.models import PortResult, PortState, ResolvedTarget, ScanSummary


def _sample_summary() -> ScanSummary:
    target = ResolvedTarget(original="localhost", ip="127.0.0.1")
    return ScanSummary(
        targets=[target],
        total_ports_planned=2,
        duration_seconds=0.123,
        interrupted=False,
        results=[
            PortResult("localhost", "127.0.0.1", 80, PortState.OPEN, "http", "HTTP/1.0 200 OK", 1.5),
            PortResult("localhost", "127.0.0.1", 81, PortState.CLOSED, "unknown", "", 0.8),
        ],
    )


def test_export_json(tmp_path: Path):
    out_file = tmp_path / "out.json"
    written = export_results(_sample_summary(), str(out_file))
    assert written == out_file

    data = json.loads(out_file.read_text(encoding="utf-8"))
    assert data["summary"]["open_count"] == 1
    assert data["summary"]["closed_count"] == 1
    assert len(data["results"]) == 2
    assert data["results"][0]["port"] == 80
    assert data["results"][0]["state"] == "open"


def test_export_csv(tmp_path: Path):
    out_file = tmp_path / "out.csv"
    written = export_results(_sample_summary(), str(out_file))
    assert written == out_file

    with out_file.open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 2
    assert rows[0]["port"] == "80"
    assert rows[0]["service"] == "http"
    assert rows[1]["state"] == "closed"


def test_invalid_output_extension():
    with pytest.raises(ValueError, match="Unsupported output format"):
        validate_output_path("results.txt")

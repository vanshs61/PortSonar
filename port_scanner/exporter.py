"""Export scan results to JSON or CSV files."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from port_scanner.models import ScanSummary

_CSV_FIELDS = ["host", "ip", "port", "state", "service", "banner", "latency_ms"]


def validate_output_path(output_path: str) -> Path:
    """Validate that the output file extension is .json or .csv."""
    path = Path(output_path)
    ext = path.suffix.lower()
    if ext not in {".json", ".csv"}:
        raise ValueError(
            f"Unsupported output format '{ext or '(none)'}'. Use a '.json' or '.csv' file extension."
        )
    return path


def export_results(summary: ScanSummary, output_path: str) -> Path:
    """Write scan summary and port results to JSON or CSV."""
    path = validate_output_path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    ext = path.suffix.lower()

    if ext == ".json":
        payload = {
            "summary": {
                "targets": [t.original for t in summary.targets],
                "total_ports_planned": summary.total_ports_planned,
                "scanned_count": summary.scanned_count,
                "open_count": summary.open_count,
                "closed_count": summary.closed_count,
                "filtered_count": summary.filtered_count,
                "duration_seconds": round(summary.duration_seconds, 3),
                "interrupted": summary.interrupted,
            },
            "results": [r.to_dict() for r in summary.results],
        }
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    else:
        with path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=_CSV_FIELDS)
            writer.writeheader()
            for result in summary.results:
                writer.writerow(result.to_dict())

    return path

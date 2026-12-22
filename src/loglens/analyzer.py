from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import json
import math
import re
from typing import Iterable

CLF_PATTERN = re.compile(
    r'^(?P<ip>\S+) \S+ \S+ \[(?P<ts>[^\]]+)\] "(?P<method>[A-Z]+) (?P<path>\S+) [^"]+" (?P<status>\d{3}) (?P<size>\S+)'
)


@dataclass
class LogEntry:
    method: str
    path: str
    status: int
    latency_ms: float | None = None


def parse_line(line: str) -> LogEntry | None:
    stripped = line.strip()
    if not stripped:
        return None
    if stripped.startswith("{"):
        try:
            obj = json.loads(stripped)
            status = int(obj.get("status", 0))
            path = str(obj.get("path") or obj.get("url") or "/")
            method = str(obj.get("method") or "GET").upper()
            lat = obj.get("latency_ms", obj.get("duration_ms"))
            latency_ms = float(lat) if lat is not None else None
            if status > 0:
                return LogEntry(method=method, path=path, status=status, latency_ms=latency_ms)
        except (ValueError, TypeError):
            return None
        return None

    m = CLF_PATTERN.match(stripped)
    if not m:
        return None
    return LogEntry(
        method=m.group("method"),
        path=m.group("path").split("?", 1)[0],
        status=int(m.group("status")),
        latency_ms=None,
    )


def percentile(sorted_vals: list[float], pct: float) -> float | None:
    if not sorted_vals:
        return None
    idx = max(0, min(len(sorted_vals) - 1, math.ceil((pct / 100.0) * len(sorted_vals)) - 1))
    return round(sorted_vals[idx], 2)


def analyze_lines(lines: Iterable[str], top_n: int = 5) -> dict:
    total = 0
    skipped = 0
    status_buckets: Counter[str] = Counter()
    endpoint_counts: Counter[str] = Counter()
    error_endpoints: Counter[str] = Counter()
    latencies: list[float] = []

    for line in lines:
        if not line.strip():
            continue
        entry = parse_line(line)
        if entry is None:
            skipped += 1
            continue
        total += 1
        bucket = f"{entry.status // 100}xx"
        status_buckets[bucket] += 1
        key = f"{entry.method} {entry.path}"
        endpoint_counts[key] += 1
        if entry.status >= 400:
            error_endpoints[key] += 1
        if entry.latency_ms is not None:
            latencies.append(entry.latency_ms)

    latencies.sort()
    err_total = status_buckets["4xx"] + status_buckets["5xx"]
    err_rate = round((err_total / total) * 100.0, 2) if total else 0.0

    return {
        "total_requests": total,
        "skipped_lines": skipped,
        "error_rate_pct": err_rate,
        "status_buckets": {
            "2xx": status_buckets["2xx"],
            "3xx": status_buckets["3xx"],
            "4xx": status_buckets["4xx"],
            "5xx": status_buckets["5xx"],
        },
        "latency_ms": {
            "p50": percentile(latencies, 50),
            "p95": percentile(latencies, 95),
            "p99": percentile(latencies, 99),
        },
        "top_endpoints": endpoint_counts.most_common(top_n),
        "top_error_endpoints": error_endpoints.most_common(top_n),
    }


def render_markdown(summary: dict) -> str:
    b = summary["status_buckets"]
    lat = summary["latency_ms"]
    lines = [
        "# LogLens Summary",
        "",
        f"- **Total Requests:** {summary['total_requests']} (skipped: {summary['skipped_lines']})",
        f"- **Error Rate (4xx/5xx):** {summary['error_rate_pct']}%",
        f"- **Status Breakdown:** 2xx={b['2xx']} | 3xx={b['3xx']} | 4xx={b['4xx']} | 5xx={b['5xx']}",
    ]
    if lat["p50"] is not None:
        lines.append(
            f"- **Latency (ms):** p50={lat['p50']} | p95={lat['p95']} | p99={lat['p99']}"
        )
    lines.extend(["", "## Top Endpoints", "| Endpoint | Hits |", "| :--- | ---: |"])
    for ep, count in summary["top_endpoints"]:
        lines.append(f"| `{ep}` | {count} |")
    if summary["top_error_endpoints"]:
        lines.extend(["", "## Top Error Endpoints", "| Endpoint | Errors |", "| :--- | ---: |"])
        for ep, count in summary["top_error_endpoints"]:
            lines.append(f"| `{ep}` | {count} |")
    return "\n".join(lines)

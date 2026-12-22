# py-loglens-cli

A lightweight, zero-dependency **Python** CLI that turns raw Nginx/Apache access logs and JSON-lines logs into crisp Markdown or JSON incident summaries.

## Features
- Parses **Combined/Common Nginx & Apache logs** and **JSON-lines (`.jsonl`)** logs automatically.
- Computes total requests, status class breakdown (`2xx`, `3xx`, `4xx`, `5xx`), error rate %, top endpoints, top error routes, and latency percentiles (`p50`, `p95`, `p99`) when latency data is present.
- Supports Markdown table output (`--format markdown`) or machine-readable JSON (`--format json`) for incident tickets and CI alerts.

## Quick Start
```bash
PYTHONPATH=src python -m loglens examples/sample.log
PYTHONPATH=src python -m loglens examples/sample.jsonl --format markdown
PYTHONPATH=src python -m loglens examples/sample.jsonl --format json --top 5
```

## Run Tests
```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

# 1C Tech Log Analyzer

A small, dependency-free **Python CLI** for summarizing **TLOCK**, **TDEADLOCK**, and **TTIMEOUT** events from the 1C:Enterprise technological log.

> **Early prototype (v0.1.0).** Reads the common text event format and produces a triage summary. It does **not** reconstruct lock dependency graphs or determine the root cause of a deadlock.

## Features

- Streams events from individual log files and directories (recursively finds `*.log`).
- Extracts event type, timestamp, duration, session, and context.
- Handles commas and multiline content inside quoted fields.
- Summarizes lock-related events and affected sessions.
- Supports human-readable and JSON output.
- Uses only Python's standard library at runtime.

## Quick start

Python 3.10+ is required. Run from this project directory:

```bash
PYTHONPATH=src python -m techlog_analyzer examples/synthetic.log
PYTHONPATH=src python -m techlog_analyzer examples/synthetic.log --format json
PYTHONPATH=src python -m unittest discover -s tests -v
```

Alternatively, install as a package: `python -m pip install -e .`, then use `techlog-analyzer examples/synthetic.log`.

Expected counts: **5 entries, 4 lock-related events** (2 TLOCK, 1 TDEADLOCK, 1 TTIMEOUT).

## Security

Production technological logs may contain sensitive document data, usernames and infrastructure details. **Never upload production logs to public repositories.** The included example contains synthetic data only. JSON reports can contain paths and context snippets and should be handled as potentially sensitive.

## Limitations

This is an experimental parser for the common text format, not a fully validated parser for every 1C platform version. It does not reconstruct individual lock waits or deadlock dependencies and must not be used by itself for incident root-cause decisions.

## Roadmap

Redaction controls, more log formats, validated event corpus, duration histograms, HTML reporting and lock graph analysis.

## License

MIT. Independent educational project, not affiliated with 1C or any employer.

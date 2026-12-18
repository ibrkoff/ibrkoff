"""Aggregate lock-related events into a concise diagnostic report."""

from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass
from typing import Iterable

from .parser import Event

RELEVANT = {"TLOCK", "TDEADLOCK", "TTIMEOUT"}


@dataclass
class Report:
    total_entries: int
    interesting_entries: int
    event_counts: dict[str, int]
    affected_sessions: dict[str, int]
    top_contexts: list[dict[str, str | int]]
    examples: list[dict[str, str | int]]

    def to_dict(self) -> dict:
        return asdict(self)


def analyze(events: Iterable[Event], *, example_limit: int = 10) -> Report:
    counts: Counter[str] = Counter()
    sessions: Counter[str] = Counter()
    contexts: Counter[str] = Counter()
    examples: list[dict[str, str | int]] = []
    total = 0
    for event in events:
        total += 1
        if event.name not in RELEVANT:
            continue
        counts[event.name] += 1
        session = event.fields.get("SessionID")
        if session:
            sessions[session] += 1
        context = event.fields.get("Context", "").strip()
        if context:
            contexts[context.splitlines()[0][:120]] += 1
        if len(examples) < example_limit:
            examples.append({
                "event": event.name,
                "time": event.time,
                "duration": event.duration,
                "session": session or "",
                "file": event.path,
                "line": event.line,
            })
    return Report(
        total_entries=total,
        interesting_entries=sum(counts.values()),
        event_counts=dict(sorted(counts.items())),
        affected_sessions=dict(sessions.most_common(10)),
        top_contexts=[{"context": name, "count": count} for name, count in contexts.most_common(10)],
        examples=examples,
    )

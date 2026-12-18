"""Parse common text entries from 1C:Enterprise technological log files."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Iterator

ENTRY_START = re.compile(r"^(?P<time>\d{2}:\d{2}(?::\d{2})?\.\d{1,9})-(?P<duration>\d+),(?P<event>[A-Za-z][A-Za-z0-9_]*)(?:,|$)")


@dataclass(frozen=True)
class Event:
    time: str
    duration: int
    name: str
    fields: dict[str, str]
    path: str
    line: int


def _split_csv_quoted(text: str) -> list[str]:
    """Split commas outside single/double quotes; allow doubled escapes."""
    result: list[str] = []
    start = 0
    quote: str | None = None
    i = 0
    while i < len(text):
        ch = text[i]
        if quote is not None:
            if ch == quote:
                if i + 1 < len(text) and text[i + 1] == quote:
                    i += 2
                    continue
                quote = None
        elif ch in ("'", '"'):
            quote = ch
        elif ch == ",":
            result.append(text[start:i])
            start = i + 1
        i += 1
    result.append(text[start:])
    return result


def parse_entry(raw: str, path: str, line: int) -> Event | None:
    header = ENTRY_START.match(raw)
    if not header:
        return None
    fragments = _split_csv_quoted(raw)
    fields: dict[str, str] = {}
    for fragment in fragments[2:]:
        if "=" not in fragment:
            continue
        key, value = fragment.split("=", 1)
        key = key.strip()
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key):
            continue
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1].replace(value[0] * 2, value[0])
        fields[key] = value
    return Event(header.group("time"), int(header.group("duration")),
                 header.group("event").upper(), fields, path, line)


def iter_events(path: Path) -> Iterator[Event]:
    """Stream events from a single log file (including multiline fields)."""
    with path.open("r", encoding="utf-8-sig", errors="replace") as stream:
        buffer: list[str] = []
        start_line = 0
        for number, line in enumerate(stream, start=1):
            if ENTRY_START.match(line):
                if buffer:
                    event = parse_entry("".join(buffer).rstrip("\r\n"), str(path), start_line)
                    if event:
                        yield event
                buffer = [line]
                start_line = number
            elif buffer:
                buffer.append(line)
        if buffer:
            event = parse_entry("".join(buffer).rstrip("\r\n"), str(path), start_line)
            if event:
                yield event


def iter_paths(inputs: list[str]) -> Iterator[Path]:
    """Accept files and directories; recurse through *.log files."""
    seen: set[Path] = set()
    for raw in inputs:
        source = Path(raw)
        if not source.exists():
            raise FileNotFoundError(f"Not found: {source}")
        paths = sorted(source.rglob("*.log")) if source.is_dir() else [source]
        for path in paths:
            if path.is_file() and (resolved := path.resolve()) not in seen:
                seen.add(resolved)
                yield path

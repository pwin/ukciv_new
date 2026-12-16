"""Fetching each series' files against their pins (see fetch.py)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from . import fetch
from .sources import FileSpec, Series, VersionSpec


@dataclass(frozen=True)
class FetchedFile:
    spec: FileSpec
    path: Path
    pin: dict


def fetch_series(series: Series) -> dict[VersionSpec, list[FetchedFile]]:
    """Every file of every version of `series`, downloaded if need be and checked against its pin."""
    pins = fetch.load_pins(series.id)
    out: dict[VersionSpec, list[FetchedFile]] = {}
    try:
        for v in series.versions():
            files = []
            for f in v.files:
                path, pin = fetch.ensure(series.id, series.file_key(v, f), f.url, pins)
                files.append(FetchedFile(f, path, pin))
            out[v] = files
    finally:
        fetch.save_pins(pins)
    return out

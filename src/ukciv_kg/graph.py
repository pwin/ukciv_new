"""Open the graph and query it with the project's prefixes."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import semops_system as so

from . import config


class GraphNotBuilt(RuntimeError):
    """There is no store to query yet."""


def prefix_block() -> str:
    return "".join(f"PREFIX {p}: <{iri}>\n" for p, iri in config.PREFIXES.items())


def open_store(path: Path | None = None):
    """The persistent HOLOS store the build writes and the tests read."""
    path = path or config.STORE_DIR
    if not path.exists():
        raise GraphNotBuilt(f"no store at {path}: the graph has not been built yet")
    return so.holos.Store(str(path))


def select(store, query: str) -> list[dict[str, Any]]:
    """Run a SELECT with the project's prefixes; each row is a dict of plain Python values."""
    rows = store.query(prefix_block() + query)
    return [row.to_dict() for row in rows]


def ask(store, query: str) -> bool:
    return bool(store.query(prefix_block() + query))

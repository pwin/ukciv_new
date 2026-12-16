"""The site's pipeline at the pinned version (vendor/ukciv), imported for its constants and parsers.

The graph's source modules reuse what the site's modules know: URLs, sheet names, header cells, code tables
and the small xlsx reader. Fetching and provenance are the graph's own (`fetch.py`), because the graph keeps
every file it uses under `data/raw` with a pin, and the site's fetcher writes under its own tree.

Importing `pipeline.sources` imports all 26 of the site's source modules (its registry discovers them).
They hold only constants and definitions at module level. Bytecode writing is switched off for the import,
so nothing is written into the vendored tree.
"""

from __future__ import annotations

import importlib
import sys
from types import ModuleType

from . import config

SITE_ROOT = config.VENDOR_DIR / "ukciv"


def module(name: str) -> ModuleType:
    """The site's module `pipeline.<name>`, for example `module("sources.ons_gdp")`."""
    root = str(SITE_ROOT)
    if root not in sys.path:
        sys.path.append(root)
    previous = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        return importlib.import_module(f"pipeline.{name}")
    finally:
        sys.dont_write_bytecode = previous


def xlsx_records(path, header_cell: str, sheet: str | None = None):
    """Rows of an xlsx sheet as {header: text}, using the site's reader."""
    return module("sources._resource_util").xlsx_records(path, header_cell, sheet)


def xlsx_rows(path, sheet: str | None = None):
    """Rows of an xlsx sheet as {column letter: text}, using the site's reader."""
    return module("sources._resource_util").xlsx_rows(path, sheet)

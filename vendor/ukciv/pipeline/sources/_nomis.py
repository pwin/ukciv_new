"""Nomis API CSV downloads (pinned periods) for the UK sources."""

from __future__ import annotations

import csv
import urllib.parse
from pathlib import Path

API = "https://www.nomisweb.co.uk/api/v01/dataset"
UK = "2092957697"
# Local authorities (April 2023 = December 2024 boundaries), regions (England's 9 + the three nations) and countries
# (UK, GB, England, Wales, Scotland, NI), all within the UK.
LAD = f"{UK}TYPE424"
REGION = f"{UK}TYPE480"
COUNTRY = f"{UK}TYPE499"
ROW_LIMIT = 25000  # rows per anonymous call


def nomis_url(dataset: str, select: str, **params) -> str:
    q = {k: v for k, v in params.items() if v is not None}
    q["select"] = select
    return f"{API}/{dataset}.data.csv?{urllib.parse.urlencode(q, safe=',')}"


def fetch_csv(source, url: str, rel: str, header: str, force: bool = False) -> Path:
    """Download one Nomis CSV; reject an error page or a result that hit the row limit."""
    path = source.download(url, rel, force=force)
    text = path.read_text(encoding="utf-8-sig")
    if not text.startswith(header):
        source.discard(rel)
        raise RuntimeError(f"{rel}: not the expected Nomis CSV (got {text[:80]!r})")
    if len(text.strip().splitlines()) - 1 >= ROW_LIMIT:
        source.discard(rel)
        raise RuntimeError(f"{rel}: hit the Nomis row limit; page the request")
    return path


def read_csv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def number(v: str | None) -> float | None:
    """A Nomis OBS_VALUE as a float; None for blanks (suppressed or unavailable)."""
    try:
        return float(v) if v not in (None, "") else None
    except ValueError:
        return None

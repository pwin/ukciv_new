"""Helpers for the ONS Open Geography Portal (ArcGIS Online feature services). Not a source itself.

Every request goes through Source.download(), so each page is cached and pinned (URL, sha256, date) in the
source's manifest. Feature services cap a query at `maxRecordCount` rows (1,000 or 2,000), so tables are fetched
in pages ordered by a key field, which keeps the pages stable between runs.
"""

from __future__ import annotations

import json
import urllib.parse
from pathlib import Path

BASE = "https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services"


def query_url(service: str, *, fields: str = "*", geometry: bool = False, order_by: str | None = None,
              offset: int = 0, count: int | None = None, where: str = "1=1") -> str:
    params = {"where": where, "outFields": fields, "f": "geojson" if geometry else "json"}
    if geometry:
        params["outSR"] = "4326"
    else:
        params["returnGeometry"] = "false"
    if order_by:
        params["orderByFields"] = order_by
    if offset:
        params["resultOffset"] = str(offset)
    if count:
        params["resultRecordCount"] = str(count)
    return f"{BASE}/{service}/FeatureServer/0/query?{urllib.parse.urlencode(params)}"


def fetch_table(source, service: str, rel_prefix: str, *, fields: str, order_by: str, page: int = 1000,
                force: bool = False) -> list[str]:
    """Download a whole attribute table in pages; returns the cached files' rel paths (in order)."""
    paths, offset = [], 0
    while True:
        rel = f"{rel_prefix}_{offset:06d}.json"
        url = query_url(service, fields=fields, order_by=order_by, offset=offset, count=page)
        path = source.download(url, rel, force=force)
        doc = json.loads(Path(path).read_text())
        if "error" in doc:
            source.discard(rel)
            raise RuntimeError(f"{service}: {doc['error']}")
        paths.append(rel)
        n = len(doc.get("features", []))
        if n < page and not doc.get("exceededTransferLimit"):
            return paths
        offset += n


def table_rows(raw_dir: Path, rels: list[str]) -> list[dict]:
    rows = []
    for rel in rels:
        rows += [f["attributes"] for f in json.loads((raw_dir / rel).read_text())["features"]]
    return rows


def thin_ring(ring: list[tuple[float, float]], min_deg: float) -> list[tuple[float, float]]:
    """Drop vertices closer than `min_deg` (in degrees, longitude scaled by cos(lat)) to the last kept one.

    ONS generalised boundaries (BGC, 20 m) carry far more detail than an 8 km hex can show; thinning to ~100 m
    makes point-in-polygon lookups several times faster without moving any sample point across a border.
    """
    if len(ring) < 8:
        return ring
    out = [ring[0]]
    for p in ring[1:-1]:
        q = out[-1]
        dx = (p[0] - q[0]) * 0.6  # cos(53°): close enough across the UK
        dy = p[1] - q[1]
        if dx * dx + dy * dy >= min_deg * min_deg:
            out.append(p)
    out.append(ring[-1])
    return out if len(out) >= 4 else ring

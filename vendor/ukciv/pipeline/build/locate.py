"""Placing points on the map (UK helper, no build()): lon/lat → map km, hex, region, city and local authority.

Used by resources.py, infrastructure.py and wonders.py. A point on water (a coastal power station, a port, a
heritage site on an island too small for a hex) takes its region and city from the nearest UK land hex within
two rings; an offshore point (a wind farm, an oil field) keeps its own hex and gets no region or city.
"""

from __future__ import annotations

import json
import math

from ..core.geo import MapProjection
from ..core.hexgrid import HexGrid
from ..core.paths import WEB_DATA
from ..core.store import load_interim

LAND_RINGS = 2


class Locator:
    def __init__(self, world: dict | None = None):
        world = world or load_interim("_world")
        self.proj = MapProjection(**world["projection"])
        self.grid = HexGrid(**world["grid"])
        self.owner = world["owner"]
        self.county = world["county"]
        self.geoids = world["counties"]
        regions = load_interim("ons_boundaries")["regions"]
        by_code = {r["code"]: r["abbr"] for r in regions}
        self.abbr = [by_code[code] for code in world["states"]]
        self.city_of: dict[int, str] = {}
        cities = json.loads((WEB_DATA / "cities.json").read_text())
        for c in cities:  # biggest first, so a shared hex goes to the bigger city
            for cell in c["footprint"]:
                self.city_of.setdefault(cell, c["id"])

    def nearest_land(self, cell: int, x: float, y: float, rings: int = LAND_RINGS) -> int | None:
        """`cell` if it is UK land, else the UK land hex nearest (x, y) within `rings` rings."""
        grid, owner = self.grid, self.owner
        if owner[cell] >= 0:
            return cell
        seen, frontier, best = {cell}, [cell], None
        for _ in range(rings):
            ring = list(dict.fromkeys(n for c in frontier for n in grid.neighbours(c) if n not in seen))
            seen.update(ring)
            for m in ring:
                if owner[m] >= 0:
                    d = math.dist(grid.center(*grid.col_row(m)), (x, y))
                    if best is None or d < best[0]:
                        best = (d, m)
            frontier = ring
        return best[1] if best else None

    def place(self, lon: float, lat: float, offshore: bool = False, snap: bool = False) -> dict | None:
        """{x, y, cell, state, cbsa, county} for a point, or None off the grid (or, unless offshore, more than two
        rings from UK land). With `snap`, `cell` is the land hex (sites drawn on land); x/y stay the true position."""
        if lon is None or lat is None:
            return None
        x, y = self.proj(lon, lat)
        cell = self.grid.cell_at(x, y)
        if cell < 0:
            return None
        land = None if offshore else self.nearest_land(cell, x, y)
        if land is None and not offshore:
            return None
        ci = self.county[land] if land is not None else -1
        return {"x": round(x, 1), "y": round(y, 1), "cell": land if snap and land is not None else cell,
                "state": self.abbr[self.owner[land]] if land is not None else None,
                "cbsa": self.city_of.get(land) if land is not None else None,
                "county": self.geoids[ci] if ci is not None and ci >= 0 else None}

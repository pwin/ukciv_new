"""Elexon's balancing mechanism units (BMUs), and which of them meter each power station on the map.

Elexon runs Great Britain's balancing and settlement. Every generator above about 50 MW that is connected to the
transmission network, and many smaller ones, is registered as one or more BM units, and tells the grid each half
hour what it will generate (its physical notification). The map's live layer reads those notifications through a
Cloudflare Pages Function (edge/live.json.js), so this source only needs the reference list of units, to check the
hand-made crosswalk in _bmu_sites.py: every unit named there must exist, with a fuel type that fits the station.

Northern Ireland is not in Elexon's market (it trades in the all-island market run by SEMO), so its stations have no
units. Most solar farms, small hydro and smaller wind farms are embedded in local networks without a BM unit.
"""

from __future__ import annotations

import json

from ..core.source import Source, SourceInfo
from ._bmu_sites import ALSO, UNITS

SNAPSHOT = "2026-12-14"
URL = "https://data.elexon.co.uk/bmrs/api/v1/reference/bmunits/all"
FILE = f"bmunits-{SNAPSHOT}.json"
# The unit list is a snapshot, so its credit names the snapshot's year (the live feed names each reading's year).
CREDIT = f"Contains BMRS data © Elexon Limited copyright and database right {SNAPSHOT[:4]}"
LICENCE_URL = "https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-bmrs-data/"


def cap(v) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def reference(rows: list[dict]) -> dict[str, dict]:
    """Elexon id → the fields the crosswalk check needs."""
    return {r["elexonBmUnit"]: {"name": r.get("bmUnitName"), "fuel": r.get("fuelType"),
                                "mw": cap(r.get("generationCapacity")), "party": r.get("leadPartyName"),
                                "gsp": r.get("gspGroupName")}
            for r in rows if r.get("elexonBmUnit")}


class ElexonUnits(Source):
    info = SourceInfo(
        id="elexon_units",
        title="Elexon BMRS: balancing mechanism units and live generation",
        publisher="Elexon",
        homepage="https://bmrs.elexon.co.uk/",
        license=f"BMRS open data licence. {CREDIT}",
        license_url=LICENCE_URL,
        description="Great Britain's electricity generation as it happens: the national mix by fuel every five "
        "minutes (FUELINST), and each balancing mechanism unit's physical notification, the output it has told "
        "the grid it will generate this half hour. The map matches units to its power stations by hand and reads "
        "the live figures through its own server, refreshed every five minutes. Northern Ireland is not covered, "
        "and stations embedded in local networks, most solar farms among them, have no live figure.",
        used_for=["Live output on power stations", "Energy advisor: GB electricity now"],
    )

    def fetch(self, force=False):
        self.download(URL, FILE, force=force)

    def process(self):
        rows = json.loads((self.raw_dir / FILE).read_text())
        units = reference(rows)
        mapped = sorted({u for us in UNITS.values() for u in us})
        print(f"    {len(units):,} BM units; the crosswalk names {len(mapped)} of them for {len(UNITS)} DUKES/REPD rows")
        return {"vintage": f"Elexon BM units, {SNAPSHOT}", "_files": [FILE], "units": units,
                "crosswalk": UNITS, "also": ALSO, "credit": CREDIT, "licence_url": LICENCE_URL}

"""Renewable Energy Planning Database (REPD), DESNZ: renewable and storage sites of 150 kW or more.

The quarterly CSV lists every project through planning; the map keeps operational sites only. Coordinates are
British National Grid (Northern Ireland's sites too), converted to WGS84 here.
"""

from __future__ import annotations

import csv

from ..core.geo import bng_to_wgs84
from ..core.source import Source, SourceInfo

RELEASE = "October 2026 (Q3 2026)"
URL = "https://assets.publishing.service.gov.uk/media/6af42ff0a4004bdbe54e54a5/REPD_Publication_Q3_2026.csv"
FILE = "REPD_Publication_Q3_2026.csv"


def _num(v: str) -> float | None:
    try:
        return float(v.replace(",", ""))
    except (AttributeError, ValueError):
        return None


class Repd(Source):
    info = SourceInfo(
        id="repd",
        title=f"Renewable Energy Planning Database, {RELEASE}",
        publisher="Department for Energy Security and Net Zero (DESNZ)",
        homepage="https://www.gov.uk/government/publications/renewable-energy-planning-database-quarterly-extract",
        license="Open Government Licence v3.0. Contains public sector information licensed under the Open "
        "Government Licence v3.0",
        description="Every UK renewable electricity and storage project of 150 kW or more through the planning "
        "system, with its technology, capacity, status and location. The map uses the operational sites: onshore "
        "and offshore wind, solar, battery storage, biomass and pumped storage. Small rooftop and farm schemes "
        "below 150 kW are not in the database.",
        used_for=["Wind, solar, battery, biomass and pumped-storage resources"],
    )

    def fetch(self, force=False):
        self.download(URL, FILE, force=force)

    def process(self):
        sites, skipped = [], 0
        with open(self.raw_dir / FILE, encoding="latin-1", newline="") as f:
            for r in csv.DictReader(f):
                if r["Development Status (short)"].strip() != "Operational":
                    continue
                e, n, mw = _num(r["X-coordinate"]), _num(r["Y-coordinate"]), _num(r["Installed Capacity (MWelec)"])
                if e is None or n is None:
                    skipped += 1
                    continue
                lon, lat = bng_to_wgs84(e, n)
                sites.append({
                    "id": r["Ref ID"].strip(), "name": " ".join(r["Site Name"].split()),
                    "tech": r["Technology Type"].strip(), "mw": mw, "operator": " ".join(r["Operator (or Applicant)"].split()) or None,
                    "country": r["Country"].strip() or None, "lon": round(lon, 5), "lat": round(lat, 5),
                })
        print(f"    {len(sites):,} operational sites ({skipped} without coordinates skipped)")
        return {"vintage": f"REPD {RELEASE}", "_files": [FILE], "sites": sites}

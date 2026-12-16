"""Power stations in the United Kingdom (DUKES table 5.11), DESNZ: the major power producers' stations.

The map takes nuclear, gas and hydro stations from it (REPD, the renewables database, only covers projects since
about 1990, so it misses most of Scotland's older hydro schemes). Coordinates are British National Grid,
converted to WGS84 here.
"""

from __future__ import annotations

from ._resource_util import xlsx_records
from ..core.geo import bng_to_wgs84
from ..core.source import Source, SourceInfo

RELEASE = "May 2026"
URL = "https://assets.publishing.service.gov.uk/media/6a6a365b0ddb7e4831c629f3/DUKES_5.11.xlsx"
FILE = "DUKES_5.11_May2026.xlsx"
SHEET = "5.11 Full list"


def _num(v: str) -> float | None:
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


class Dukes(Source):
    info = SourceInfo(
        id="dukes",
        title=f"Power stations in the United Kingdom, {RELEASE} (DUKES 5.11)",
        publisher="Department for Energy Security and Net Zero (DESNZ), Digest of UK Energy Statistics",
        homepage="https://www.gov.uk/government/statistics/electricity-chapter-5-digest-of-united-kingdom-energy-statistics-dukes",
        license="Open Government Licence v3.0. Contains public sector information licensed under the Open "
        "Government Licence v3.0",
        description="The major power producers' stations with their technology, fuel, installed capacity, year "
        "commissioned and location. The map uses the nuclear stations, the large gas-fired stations and the "
        "large hydro schemes.",
        used_for=["Nuclear, gas and hydro power stations"],
    )

    def fetch(self, force=False):
        path = self.download(URL, FILE, force=force, expect_binary=True)
        if path.read_bytes()[:2] != b"PK":
            self.discard(FILE)
            raise RuntimeError(f"{FILE}: not an xlsx file (the server may have sent an error page)")

    def process(self):
        stations, skipped = [], 0
        for r in xlsx_records(self.raw_dir / FILE, "Site Name", SHEET):
            e, n = _num(r.get("X-Coordinate")), _num(r.get("Y-Coordinate"))
            if not r.get("Site Name"):
                continue
            if e is None or n is None:
                skipped += 1
                continue
            lon, lat = bng_to_wgs84(e, n)
            year = _num(r.get("Year Commissioned"))
            stations.append({
                "name": " ".join(r["Site Name"].split()), "company": " ".join(r.get("Company Name [note 30]", "").split()) or None,
                "technology": r.get("Technology"), "type": r.get("Type"), "fuel": r.get("Primary Fuel"),
                "mw": _num(r.get("InstalledCapacity (MW)")), "year": int(year) if year else None,
                "country": r.get("Country") or None, "bng": [e, n], "lon": round(lon, 5), "lat": round(lat, 5),
            })
        print(f"    {len(stations):,} stations ({skipped} without coordinates skipped)")
        return {"vintage": f"DUKES 5.11, {RELEASE}", "_files": [FILE], "stations": stations}

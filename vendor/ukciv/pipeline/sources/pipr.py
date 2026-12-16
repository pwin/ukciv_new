"""Private rents: ONS Price Index of Private Rents (PIPR), monthly price statistics.

Table 1 has one row per area per month (an Excel date serial): the index and the average monthly private rent
("Rental price", £), for the UK, its nations, England's regions, and local authorities in England and Wales. Scotland
is published by its 18 Broad Rental Market Areas (BRMAs), groups of postcodes that mostly follow council borders.
A Scottish council's rent is the mean of its BRMAs' rents weighted by its residents in each: each 2011 data zone's
mid-2021 population is placed in the BRMA holding its population-weighted centroid. Most councils lie (almost)
wholly in one BRMA; East Renfrewshire is split between Greater Glasgow and Renfrewshire/Inverclyde (Barrhead and
Neilston). Each council's main BRMA must be the one `_area_codes.SCOTTISH_BRMA` gives it, as a check.
Northern Ireland is published by Broad Rental Market Area, which has no GSS code and doesn't match its 11 councils,
so NI has its national figure only. PIPR's rents are the stock of current tenancies, not new lets, so they sit
below advertised asking rents. We keep the latest month for every area.
"""

from __future__ import annotations

import csv
import datetime
import json

from ._area_codes import SCOTTISH_BRMA, lad_code
from ._resource_util import xlsx_records
from .ttwa import SC_LOOKUP_URL, SC_POP_URL
from ..core.geo import Shape, geojson_rings
from ..core.source import Source, SourceInfo

RELEASE = "18november2026"
URL = ("https://www.ons.gov.uk/file?uri=/economy/inflationandpriceindices/datasets/"
       f"priceindexofprivaterentsukmonthlypricestatistics/{RELEASE}/priceindexofprivaterentsukmonthlypricestatistics10.xlsx")
FILE = f"pipr_{RELEASE}.xlsx"
SHEET = "Table 1"
# Scotland's Broad Rental Market Area boundaries and 2011 data zone population-weighted centroids (Scottish
# Government), with mid-2021 data zone populations and the data zone → council lookup (Public Health Scotland).
BRMA_URL = ("https://maps.data.gov.scot/arcgis/rest/services/BroadRentalMarketAreas/MapServer/0/query?"
            "where=1%3D1&outFields=brmacode%2Cbrmaname&outSR=4326&f=geojson")
BRMA_FILE = "scotland_brma.geojson"
DZ_URL = ("https://maps.data.gov.scot/arcgis/rest/services/DataZones2011/MapServer/0/query?"
          "where=1%3D1&outFields=dzcode&outSR=4326&f=geojson")
DZ_FILE = "dz2011_centroids.geojson"
SC_POP_FILE = "dz2011_population_mid2021.json"
SC_LOOKUP_FILE = "dz2011_codes_and_labels.csv"


def _month(serial: str) -> str:
    """Excel date serial → 'YYYY-MM'."""
    return (datetime.date(1899, 12, 30) + datetime.timedelta(days=int(float(serial)))).strftime("%Y-%m")


class Pipr(Source):
    info = SourceInfo(
        id="pipr",
        title="Price Index of Private Rents, UK: monthly price statistics (18 November 2026)",
        publisher="Office for National Statistics",
        homepage="https://www.ons.gov.uk/economy/inflationandpriceindices/bulletins/privaterentandhousepricesuk/latest",
        license="Open Government Licence v3.0. Source: Office for National Statistics licensed under the Open "
        "Government Licence v3.0. Broad Rental Market Areas and data zone centroids: Open Government Licence; "
        "© Scottish Government, contains Ordnance Survey data © Crown copyright and database right 2015 and 2020. "
        "Data zone populations and lookup: Open Government Licence; © Public Health Scotland",
        description="Average monthly private rent (all current tenancies, not just new lets) for local "
        "authorities in England and Wales, Scotland's rental market areas, England's regions and the four nations. "
        "Scottish councils' rents are their rental market areas' rents weighted by residents. Northern Ireland is "
        "published by rental market area only, so the map has its national figure.",
        used_for=["Rents (city and region panels)"],
    )

    def fetch(self, force=False):
        path = self.download(URL, FILE, force=force, expect_binary=True)
        if path.read_bytes()[:2] != b"PK":
            self.discard(FILE)
            raise RuntimeError(f"{FILE}: not an xlsx file (the server may have sent an error page)")
        path = self.download(BRMA_URL, BRMA_FILE, force=force)
        if '"FeatureCollection"' not in path.read_text()[:300]:
            self.discard(BRMA_FILE)
            raise RuntimeError(f"{BRMA_FILE}: not GeoJSON")
        path = self.download(DZ_URL, DZ_FILE, force=force)
        if '"FeatureCollection"' not in path.read_text()[:300] or len(json.loads(path.read_text())["features"]) < 6976:
            self.discard(DZ_FILE)
            raise RuntimeError(f"{DZ_FILE}: not the 6,976 data zone centroids")
        self.download(SC_POP_URL, SC_POP_FILE, force=force)
        self.download(SC_LOOKUP_URL, SC_LOOKUP_FILE, force=force)

    def scottish_weights(self) -> dict[str, dict[str, float]]:
        """Council → {BRMA: share of the council's residents in it}."""
        brmas = [(f["properties"]["brmacode"], Shape(geojson_rings(f["geometry"])))
                 for f in json.loads((self.raw_dir / BRMA_FILE).read_text())["features"]]
        with open(self.raw_dir / SC_LOOKUP_FILE, encoding="utf-8-sig", newline="") as f:
            council = {r["DataZone"]: r["CA"] for r in csv.DictReader(f)}
        pop = {r["DataZone"]: float(r["AllAges"] or 0)
               for r in json.loads((self.raw_dir / SC_POP_FILE).read_text())["result"]["records"]}
        people: dict[str, dict[str, float]] = {}
        zones = json.loads((self.raw_dir / DZ_FILE).read_text())["features"]
        for f in zones:
            dz = f["properties"]["dzcode"]
            lon, lat = f["geometry"]["coordinates"]
            brma = next((code for code, s in brmas if s.contains(lon, lat)), None)
            if brma is None:
                raise RuntimeError(f"PIPR: data zone {dz}'s centroid is in no Broad Rental Market Area")
            c = people.setdefault(council[dz], {})
            c[brma] = c.get(brma, 0) + pop[dz]
        weights = {}
        for c, by in people.items():
            total = sum(by.values())
            weights[c] = {b: n / total for b, n in sorted(by.items(), key=lambda kv: -kv[1]) if n / total >= 0.005}
        main = {c for b, cs in SCOTTISH_BRMA.items() for c in cs if next(iter(weights.get(c, {})), None) == b}
        if len(main) != len(weights) or len(weights) != 32:
            raise RuntimeError(f"PIPR: council → BRMA weights disagree with SCOTTISH_BRMA: "
                               f"{sorted(set(weights) - main)}")
        print(f"    Scotland: {len(zones):,} data zones; councils under 95% in one BRMA: "
              + ", ".join(f"{c} {max(w.values()):.0%}" for c, w in sorted(weights.items()) if max(w.values()) < 0.95))
        return weights

    def process(self):
        latest: dict[str, tuple[str, int, str]] = {}
        for r in xlsx_records(self.raw_dir / FILE, "Time period", SHEET):
            code, rent = r.get("Area code", ""), r.get("Rental price", "")
            if not code or code.startswith("[") or not rent or rent.startswith("["):
                continue
            month = _month(r["Time period"])
            if code not in latest or month > latest[code][0]:
                latest[code] = (month, round(float(rent)), r.get("Area name", ""))
        areas = {lad_code(code): {"name": name, "month": m, "rent": rent} for code, (m, rent, name) in sorted(latest.items())}
        for brma in SCOTTISH_BRMA:
            if brma not in areas:
                raise RuntimeError(f"PIPR: no rent for Scottish BRMA {brma}")
        for council, w in self.scottish_weights().items():
            parts = [(areas[b], share) for b, share in w.items()]
            areas[council] = {
                "name": parts[0][0]["name"], "month": min(a["month"] for a, _ in parts),
                "rent": round(sum(a["rent"] * share for a, share in parts) / sum(share for _, share in parts)),
                "via": "; ".join(f"{a['name']} {share:.0%}" for a, share in parts) + " (rental market areas, by residents)",
            }
        month = max(a["month"] for a in areas.values())
        print(f"    {len(areas)} areas; latest month {month}; UK £{areas['K02000001']['rent']:,} a month")
        return {"vintage": f"ONS Price Index of Private Rents, {month}",
                "_files": [FILE, BRMA_FILE, DZ_FILE, SC_POP_FILE, SC_LOOKUP_FILE], "month": month, "areas": areas}

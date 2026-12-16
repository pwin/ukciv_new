"""Population: ONS mid-year estimates (mid-2025) for the UK, its nations and regions, and every local authority.

One workbook, three of its tables:

* MYE4: total population mid-2020 … mid-2025 (each year on today's local authority boundaries), for growth;
* MYE2 (persons): population by single year of age, mid-2025, for the median age;
* MYE5: land area (km²), for density.

The UK, regional and local authority figures are ONS's published ones, so region totals equal the sum of their
districts exactly.
"""

from __future__ import annotations

from ._resource_util import xlsx_records
from ..core.source import Source, SourceInfo

YEAR = 2025
URL = ("https://www.ons.gov.uk/file?uri=/peoplepopulationandcommunity/populationandmigration/populationestimates/"
       "datasets/populationestimatesforukenglandandwalesscotlandandnorthernireland/mid2025/mye25tablesuk.xlsx")
FILE = "mye25tablesuk.xlsx"
OLDEST = 90  # MYE2's last age column is "90+"


def median_age(counts: list[float]) -> float | None:
    """Median of a single-year age distribution (ages 0 … 90+), interpolated within the median year of age."""
    total = sum(counts)
    if total <= 0:
        return None
    half, acc = total / 2, 0.0
    for age, n in enumerate(counts):
        if n and acc + n >= half:
            return round(age + (half - acc) / n, 1)
        acc += n
    return float(OLDEST)


def _int(v: str) -> int | None:
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return None


class OnsMye(Source):
    info = SourceInfo(
        id="ons_mye",
        title=f"Population estimates for the UK, England, Wales, Scotland and Northern Ireland: mid-{YEAR}",
        publisher="Office for National Statistics (with National Records of Scotland and NISRA)",
        homepage="https://www.ons.gov.uk/peoplepopulationandcommunity/populationandmigration/populationestimates/"
        "datasets/populationestimatesforukenglandandwalesscotlandandnorthernireland",
        license="Open Government Licence v3.0. Source: Office for National Statistics licensed under the Open "
        "Government Licence v3.0",
        description=f"Usual resident population at 30 June, mid-2020 to mid-{YEAR}, for the UK, its countries, "
        "the English regions and every local authority, on current boundaries; plus population by single year of "
        "age and land area. The latest year is each area's population on the map; 2021 to the latest year gives "
        "its growth.",
        used_for=["Population", "Population growth", "Median age", "Population density"],
    )

    def fetch(self, force=False):
        path = self.download(URL, FILE, force=force, expect_binary=True)
        if path.read_bytes()[:2] != b"PK":
            self.discard(FILE)
            raise RuntimeError(f"{FILE}: not an xlsx file (the server may have sent an error page)")

    def process(self):
        path = self.raw_dir / FILE
        areas: dict[str, dict] = {}
        years: list[int] = []
        for r in xlsx_records(path, "Code", "MYE4"):
            code = r.get("Code")
            if not code:
                continue
            if not years:
                years = sorted(int(k.split("-")[1]) for k in r if k.startswith("Mid-"))
            areas[code] = {
                "name": r["Name"], "geography": r["Geography"],
                "pop": {str(y): _int(r.get(f"Mid-{y}")) for y in years},
            }
        ages = [str(a) for a in range(OLDEST)] + [f"{OLDEST}+"]
        for r in xlsx_records(path, "Code", "MYE2 - Persons"):
            code = r.get("Code")
            if code in areas:
                counts = [float(r.get(a) or 0) for a in ages]
                areas[code]["median_age"] = median_age(counts)
                areas[code]["pop_check"] = _int(r.get("All ages"))
        for r in xlsx_records(path, "Code", "MYE5"):
            code = r.get("Code")
            if code in areas:
                try:
                    areas[code]["area_km2"] = round(float(r["Area (sq km)"]), 2)
                except (KeyError, ValueError):
                    areas[code]["area_km2"] = None
        if YEAR not in years:
            raise RuntimeError(f"{FILE}: expected mid-{YEAR} in MYE4, found {years}")
        bad = [c for c, a in areas.items() if a.get("pop_check") is not None and a["pop_check"] != a["pop"][str(YEAR)]]
        if bad:
            raise RuntimeError(f"MYE2 and MYE4 disagree on mid-{YEAR} population for {bad[:5]}")
        for a in areas.values():
            a.pop("pop_check", None)
        print(f"    {len(areas)} areas, mid-{years[0]} to mid-{years[-1]}; UK mid-{YEAR}: "
              f"{areas['K02000001']['pop'][str(YEAR)]:,}")
        return {
            "vintage": f"ONS mid-year population estimates, mid-{YEAR}",
            "_files": [FILE],
            "year": YEAR,
            "years": years,
            "areas": areas,
        }

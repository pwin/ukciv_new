"""House prices: the UK House Price Index (HM Land Registry, Registers of Scotland, LPS Northern Ireland, ONS).

The average-price file has one row per area per month: the UK, the four nations, England's regions and every local
authority. `Average_Price` is the index's average price: a mix-adjusted geometric mean of completed sales, not a
median, so it sits below a simple mean and is not comparable with the US map's median home value. We keep the
latest month for every area (and the month 12 earlier, for change).

Coverage differs by nation: England and Wales use HM Land Registry price-paid data, Scotland Registers of Scotland
and Northern Ireland LPS (which publishes quarterly, so its local authority figures can lag by a few months).
"""

from __future__ import annotations

import csv

from ._area_codes import lad_code
from ..core.source import Source, SourceInfo

RELEASE = "2026-09"  # the file's name; it carries data up to a month or two earlier
URL = f"https://publicdata.landregistry.gov.uk/market-trend-data/house-price-index-data/Average-prices-{RELEASE}.csv"
FILE = f"average_prices_{RELEASE}.csv"
HEADER = "Date,Region_Name,Area_Code,Average_Price"


class UkHpi(Source):
    info = SourceInfo(
        id="uk_hpi",
        title=f"UK House Price Index: average prices (release {RELEASE})",
        publisher="HM Land Registry, Registers of Scotland, Land & Property Services Northern Ireland and the "
        "Office for National Statistics",
        homepage="https://www.gov.uk/government/collections/uk-house-price-index-reports",
        license="Open Government Licence v3.0. Contains HM Land Registry data © Crown copyright and database right "
        "2026; contains Registers of Scotland and LPS data © Crown copyright",
        description="The UK House Price Index's average price for every local authority, region and nation: a "
        "mix-adjusted average of completed sales (a geometric mean, not a median), the latest month published.",
        used_for=["House prices (city and region panels)"],
    )

    def fetch(self, force=False):
        path = self.download(URL, FILE, force=force)
        if not path.read_text(encoding="utf-8-sig")[:200].startswith(HEADER):
            self.discard(FILE)
            raise RuntimeError(f"{FILE}: not the UK HPI average-price CSV")

    def process(self):
        by_area: dict[str, dict[str, float]] = {}
        names: dict[str, str] = {}
        with open(self.raw_dir / FILE, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                if r["Average_Price"]:
                    code = lad_code(r["Area_Code"])
                    by_area.setdefault(code, {})[r["Date"][:7]] = float(r["Average_Price"])
                    names[code] = r["Region_Name"]
        areas = {}
        for code, months in sorted(by_area.items()):
            last = max(months)
            y, m = int(last[:4]), last[5:]
            prev = months.get(f"{y - 1}{last[4:]}")
            areas[code] = {"name": names[code], "month": last, "price": round(months[last]),
                           "annual_change": round(months[last] / prev - 1, 4) if prev else None}
        latest = max(a["month"] for a in areas.values())
        lagging = sorted(c for c, a in areas.items() if a["month"] != latest)
        print(f"    {len(areas)} areas; latest month {latest}; UK £{areas['K02000001']['price']:,}"
              f"; {len(lagging)} areas end earlier (e.g. {lagging[:3]})")
        return {
            "vintage": f"UK HPI, {latest} (release {RELEASE})",
            "_files": [FILE],
            "month": latest,
            "areas": areas,
        }

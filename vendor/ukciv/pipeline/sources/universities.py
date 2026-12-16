"""University research income: HESA Finance Table 5, with each university's position from Wikidata.

HESA serves its tables only to browsers (a Cloudflare check), so the Table 5 zip is downloaded by hand once and
adopted into the raw cache: fetch() copies it from $HESA_TABLE5, or ~/Downloads/table-5.zip, and stops unless its
sha256 is the pinned one. The zip holds one CSV per academic year; 2024/25 is the latest complete year (the 2025/26
file so far covers only the few providers whose financial year ended by March 2026).

Each provider's figure is its total research grants and contracts income (cost centre 207, source 15), from the rows
covering all its year-end months. The file repeats each total once per year-end month; those rows are skipped.

Positions are set in PLACES below for the 15 universities with the most research income: each is the Wikidata item
with that UK Provider Reference Number (UKPRN, P4971) and its coordinate (P625), read on 9 Dec 2026. (The Wikidata
query service was rate-limiting scripts during an outage, so they are kept here rather than fetched.)
"""

from __future__ import annotations

import csv
import io
import itertools
import os
import zipfile
from collections import defaultdict
from pathlib import Path

from ..core.source import Source, SourceInfo

YEAR = "2024/25"
HESA_PAGE = "https://www.hesa.ac.uk/data-and-analysis/finances/table-5"
HESA_URL = "https://www.hesa.ac.uk/data-and-analysis/finances/table-5.zip"
HESA_FILE = "table-5.zip"
HESA_SHA256 = "f503a92735fcfa60a04ab934d0b7be8a3bd1e827798c4067c900b3f7918ee783"  # downloaded 9 Dec 2026
HESA_DEFAULT = "~/Downloads/table-5.zip"
MEMBER = "table-5-(2024-25).csv"
TOTAL_CC = "207 Total research grants and contracts"
ALL_MONTHS = "All"
TOTAL_SOURCE = "15"
# Income sources (by the code that starts each label) in six groups; 1a-1i are the research councils one by one and
# add up to 1j, so only 1j is counted.
SOURCE_GROUPS = {
    "research_councils": ["1j"],
    "uk_charities": ["2", "3"],
    "uk_government": ["4", "5"],
    "industry": ["6", "10", "13"],
    "eu": ["8", "9", "11"],
    "other": ["7", "12", "14"],
}
GROUP_LABEL = {
    "research_councils": "UK research councils",
    "uk_charities": "UK charities",
    "uk_government": "UK government and the NHS",
    "industry": "industry",
    "eu": "EU bodies",
    "other": "other sources",
}
# Short labels where the usual "University of X" → "X" rule does not give the name people use.
SHORT = {"10007784": "UCL", "10003270": "Imperial", "10003645": "King's College London",
         "10007771": "LSHTM", "10007775": "Queen Mary"}

# UKPRN → (Wikidata item, name, lon, lat): each university's main site, from Wikidata (CC0).
PLACES = {
    "10007774": ("Q34433", "University of Oxford", -1.255, 51.755),
    "10007788": ("Q35794", "University of Cambridge", 0.11316, 52.20536),
    "10007784": ("Q193196", "University College London", -0.13361, 51.52472),
    "10003270": ("Q189022", "Imperial College London", -0.17688, 51.49831),
    "10007790": ("Q160302", "University of Edinburgh", -3.18719, 55.94739),
    "10007786": ("Q459506", "University of Bristol", -2.60444, 51.45639),
    "10007798": ("Q230899", "University of Manchester", -2.23194, 53.46611),
    "10003645": ("Q245247", "King's College London", -0.11611, 51.51194),
    "10007794": ("Q192775", "University of Glasgow", -4.28806, 55.87222),
    "10006840": ("Q223429", "University of Birmingham", -1.93056, 52.45056),
    "10007157": ("Q823917", "University of Sheffield", -1.48881, 53.38072),
    "10007795": ("Q503424", "University of Leeds", -1.55167, 53.80722),
    "10007771": ("Q1126189", "London School of Hygiene and Tropical Medicine", -0.1304, 51.52098),
    "10007775": ("Q195668", "Queen Mary University of London", -0.04037, 51.52407),
    "10007163": ("Q865528", "University of Warwick", -1.56193, 52.38008),
}


def code(label: str) -> str:
    """The code that starts an income source label: '1j Total Research Councils' → '1j'."""
    return label.split(" ", 1)[0]


def value(text: str) -> float:
    """A Table 5 figure in £000s as pounds. Negative figures (adjustments to earlier years) are in brackets: (456)."""
    t = (text or "").strip().replace(",", "")
    if t.startswith("(") and t.endswith(")"):
        return -float(t[1:-1]) * 1000
    return float(t or 0) * 1000


def read_table(zip_path: Path, member: str = MEMBER) -> list[dict]:
    """The rows of one year's CSV inside the zip, as dicts (the CSV has ten title rows before its header)."""
    with zipfile.ZipFile(zip_path) as z, z.open(member) as f:
        text = io.TextIOWrapper(f, encoding="utf-8-sig")
        lines = iter(text)
        for line in lines:
            if line.startswith("UKPRN,"):
                return list(csv.DictReader(itertools.chain([line], lines)))
    raise RuntimeError(f"hesa_research: no header row in {member}")


def parse_research(rows: list[dict]) -> tuple[dict, list[dict]]:
    """National total (the sum of the file's regional totals; it has no UK row) and one row per provider with
    research grants and contracts income (£), by source group."""
    by = defaultdict(dict)
    meta = {}
    for r in rows:
        if r["HESA cost centre"] != TOTAL_CC or r["Year End Month"] != ALL_MONTHS:
            continue
        key = r["UKPRN"] or ("TOTAL", r["Region of HE provider"])
        src = code(r["Source of income"])
        if src in by[key]:
            raise RuntimeError(f"hesa_research: two rows for {r['HE provider']} source {src}")
        by[key][src] = value(r["Value(£000s)"])
        meta[key] = r
    region_total = {k[1]: by.pop(k)[TOTAL_SOURCE] for k in [k for k in by if isinstance(k, tuple)]}
    if not region_total:
        raise RuntimeError("hesa_research: no regional total rows")
    total = sum(region_total.values())
    providers = []
    for ukprn, v in by.items():
        r = meta[ukprn]
        groups = {g: sum(v.get(c, 0.0) for c in codes) for g, codes in SOURCE_GROUPS.items()}
        if abs(sum(groups.values()) - v[TOTAL_SOURCE]) > max(2000, 0.001 * v[TOTAL_SOURCE]):
            raise RuntimeError(f"hesa_research: {r['HE provider']}'s sources add up to {sum(groups.values()):,.0f}, "
                               f"not its total {v[TOTAL_SOURCE]:,.0f}")
        if v[TOTAL_SOURCE] <= 0:
            continue
        providers.append({"ukprn": ukprn, "hesa_name": r["HE provider"], "country": r["Country of HE provider"],
                          "region": r["Region of HE provider"], "year_end": r["Financial year end"],
                          "research_gbp": v[TOTAL_SOURCE], "by_source": {g: x for g, x in groups.items()}})
    for region, t in region_total.items():
        summed = sum(p["research_gbp"] for p in providers if p["region"] == region)
        if abs(summed - t) > max(2000, 0.001 * t):
            raise RuntimeError(f"hesa_research: {region}'s providers add up to £{summed:,.0f}, not its total £{t:,.0f}")
    providers.sort(key=lambda p: (-p["research_gbp"], p["ukprn"]))
    for i, p in enumerate(providers, 1):
        p["rank"] = i
    return {"research_gbp": total, "providers": len(providers), "by_region": region_total}, providers


def short_name(ukprn: str, label: str) -> str:
    if ukprn in SHORT:
        return SHORT[ukprn]
    for pre in ("The University of ", "University of "):
        if label.startswith(pre):
            return label[len(pre):]
    return label[:-len(" University")] if label.endswith(" University") else label


class HesaResearch(Source):
    info = SourceInfo(
        id="hesa_research",
        title="HE research grants and contracts income, 2024/25 (HESA Finance Table 5), placed with Wikidata",
        publisher="HESA (Jisc) and the Office for Students",
        homepage=HESA_PAGE,
        license="CC BY 4.0. Source: HESA / OfS. Positions from Wikidata, CC0",
        description="Each UK higher education provider's income from research grants and contracts in 2024/25, "
        "by source: UK research councils, charities, government and the NHS, industry, the EU and others. HESA "
        "Finance Table 5 is only served to browsers, so the file was downloaded by hand and is pinned by its "
        "checksum. The figures leave out the research block grants the funding bodies pay. Each university's "
        "position is its main site as Wikidata gives it, matched by UK Provider Reference Number.",
        used_for=["Wonders on the map", "Culture advisor"],
    )

    def fetch(self, force=False):
        self.adopt(os.environ.get("HESA_TABLE5", HESA_DEFAULT), HESA_URL, HESA_FILE, HESA_SHA256)

    def process(self):
        national, providers = parse_research(read_table(self.raw_dir / HESA_FILE))
        for p in providers:
            item, name, lon, lat = PLACES.get(p["ukprn"], (None, p["hesa_name"], None, None))
            p.update({"name": name, "short": short_name(p["ukprn"], name), "wikidata": item, "lon": lon, "lat": lat})
        placed = sum(p["lon"] is not None for p in providers)
        print(f"    {len(providers)} providers, £{national['research_gbp'] / 1e9:.2f}bn of research income in {YEAR}; "
              f"{placed} placed")
        return {"vintage": f"HESA Finance Table 5, {YEAR}", "_files": [HESA_FILE], "year": YEAR,
                "groups": GROUP_LABEL, "national": national, "providers": providers}

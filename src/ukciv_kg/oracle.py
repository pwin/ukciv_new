"""Expected answers for the acceptance tests, taken from the site's own published data.

The site's built data (vendor/ukciv/web/data, at the pinned version) is the oracle: the graph must
reproduce the figures the map shows. Each `Spec` names a question, the phase whose graph should answer it,
the SPARQL file in tests/queries that asks it, and how to read the expected answer from the site's data.
`write()` turns the specs into JSON fixtures in tests/fixtures/site; `check()` reports fixtures that no
longer match the vendored data.

Specs marked `pending` have no oracle in the site's data: their expected answers come from a publisher's
file, and are extracted when that source is pinned in the phase named. Once a source is pinned, a spec can
read its file (`_publisher_file`), with the site's xlsx reader but none of the graph's mapping code; those
fixtures then need `ukciv-kg fetch` before `oracle --check`.

A spec's `source` names a file in vendor/ukciv/web/data unless it says otherwise.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from decimal import Decimal

from . import config, fetch, site

SITE_DATA = config.VENDOR_DIR / "ukciv" / "web" / "data"
OUT_DIR = config.FIXTURES_DIR / "site"

NATION_OF_REGION_ABBR = {"NI": "N92000002", "SCO": "S92000003", "WAL": "W92000004"}   # the rest: England
ENGLAND = "E92000001"

# DATA_CONTRACTS.md, "UK build": the districts whose GDP by industry the ONS withholds.
WITHHELD_GDP_DISTRICTS = ["Cornwall", "Isles of Scilly", "North Ayrshire", "Argyll and Bute", "Broxbourne", "Stevenage"]


def _load(name: str) -> Any:
    return json.loads((SITE_DATA / name).read_text(encoding="utf-8"))


def _districts() -> list[dict]:
    doc = _load("counties.json")
    return [dict(zip(doc["columns"], row)) for row in doc["rows"]]


def _by_district(column: str) -> dict:
    return {d["geoid"]: d[column] for d in _districts()}


@dataclass(frozen=True)
class Spec:
    name: str
    question: str
    phase: int
    query: str                                  # file in tests/queries
    source: str                                 # where in the site's data the answer comes from
    extract: Callable[[], Any] | None = None
    keys: tuple[str, ...] = ()                  # result variables that key `expected`; () for one value
    tolerance: float = 0                        # absolute; the site rounds some figures
    note: str = ""
    pending: str = ""                           # why there is no oracle yet, and when there will be


def _publisher_file(series: str, key: str) -> Path:
    path = fetch.raw_path(series, key)
    if not path.exists():
        raise FileNotFoundError(f"{path} is needed for the oracle: run `ukciv-kg fetch {series}`")
    return path


def _itl_rows(release: str, sheet: str) -> list[dict]:
    path = _publisher_file("ons_gdp", f"{release}/v1/regional_gdp_itl_{release}.xlsx")
    return list(site.xlsx_records(path, "ITL code", sheet))


def _region_gdp_per_head_series() -> dict:
    """Table 7 of the latest ITL workbook: GDP per head, pounds, for each ITL1 region and year."""
    return {r["ITL code"]: {y: int(r[y]) for y in r if y.isdigit()}
            for r in _itl_rows("1998to2024", "Table 7") if r.get("ITL") == "ITL1"}


def _gdp_revisions() -> dict:
    """Table 5 of the two ITL workbooks: every GDP figure (£ million) for the UK, Extra-Regio and the ITL1
    regions that differs between them, as the revision in whole pounds, keyed by GSS code (TLZ for
    Extra-Regio)."""
    gss_of_itl = {itl: gss for gss, itl in site.module("sources.ons_boundaries").GSS_ITL1.items()}
    def table(release):
        out = {}
        for r in _itl_rows(release, "Table 5"):
            code = {"UK": "K02000001", "TLZ": "TLZ"}.get(r.get("ITL code")) or (
                gss_of_itl.get(r.get("ITL code")) if r.get("ITL") == "ITL1" else None)
            if code:
                out[code] = {y: Decimal(r[y]) for y in r if y.isdigit()}
        return out
    earlier, later = table("1998to2023"), table("1998to2024")
    out: dict = {}
    for code, years in earlier.items():
        for y, old in years.items():
            change = (later[code][y] - old) * 1_000_000
            if change:
                out.setdefault(code, {})[y] = int(change)
    return out


MYE_FILE = ("ons_mye", "mid-2025/v1/mye25tablesuk.xlsx")


def median_ages(oldest_column: str = "90 and over") -> dict:
    """Median age by district from the ONS's MYE2 (persons), by the site's median_age(), reading the oldest
    age group from `oldest_column`. The workbook's header is "90 and over"; the site's code reads "90+",
    which isn't there, so the site's figures leave out everyone aged 90 and over."""
    mye = site.module("sources.ons_mye")
    districts = set(_by_district("median_age"))
    ages = [str(a) for a in range(mye.OLDEST)] + [oldest_column]
    return {r["Code"]: mye.median_age([float(r.get(a) or 0) for a in ages])
            for r in site.xlsx_records(_publisher_file(*MYE_FILE), "Code", "MYE2 - Persons") if r.get("Code") in districts}


def _uk_gdp() -> int:
    return _load("nation.json")["nation"]["gdp"]


def _extra_regio() -> int:
    return _load("nation.json")["nation"]["gdp_by_industry"]["extra_regio"]


SPECS: list[Spec] = [
    # --- Fixed figures -------------------------------------------------------------------------------
    Spec("fixed_uk_population_mid_2025", "UK population, mid-2025", 1, "uk_population.rq",
         "nation.json nation.population", lambda: _load("nation.json")["nation"]["population"]),
    Spec("fixed_uk_gdp_2024", "UK GDP 2024, current prices, whole pounds", 1, "uk_gdp.rq",
         "nation.json nation.gdp", _uk_gdp,
         note="The ONS publishes £ million; the site and the graph hold whole pounds."),
    Spec("fixed_extra_regio_gdp_2024", "Extra-Regio GDP 2024 as the site shows it (UK less the ITL1 regions), "
         "whole pounds", 1, "extra_regio_site.rq", "nation.json nation.gdp_by_industry.extra_regio", _extra_regio,
         note="The site derives Extra-Regio as UK GDP less the regions' sum. The ONS publishes it as £25,140m, "
              "£1m more, because the regions are rounded; the graph holds the published figure."),
    Spec("fixed_regions_gdp_2024_sum", "Sum of the 12 ITL1 regions' GDP 2024 (= UK less Extra-Regio)", 1,
         "regions_gdp_sum.rq", "states.json gdp, summed", lambda: sum(s["gdp"] for s in _load("states.json"))),
    Spec("fixed_districts_gdp_2024_sum", "Sum of the 361 districts' GDP 2024", 1, "districts_gdp_sum.rq",
         "counties.json gdp, summed", lambda: sum(d["gdp"] for d in _districts()),
         note="Exact, since the graph holds the same ONS figures. It is £1m less than the regions' sum: the "
              "ONS rounds each district to £1m, so the invariant 'districts sum to their region' needs a "
              "tolerance of £0.5m per district."),
    Spec("fixed_district_count", "Number of local authority districts (December 2024)", 1, "count_districts.rq",
         "counties.json rows", lambda: len(_districts())),
    Spec("fixed_region_count", "Number of ITL1 regions and nations", 1, "count_regions.rq",
         "states.json", lambda: len(_load("states.json"))),
    Spec("fixed_ttwa_count", "Number of travel to work areas (2011)", 1, "count_ttwas.rq",
         "cities.json", lambda: len(_load("cities.json"))),
    Spec("fixed_ttwa_metro_count", "Travel to work areas with 100,000 people or more", 2, "count_ttwa_metro.rq",
         "cities.json metro", lambda: sum(1 for c in _load("cities.json") if c["metro"]),
         note="TTWA populations are derived figures (district populations split by small-area shares)."),
    Spec("fixed_resource_items", "Mapped resource items, by type (the site's selection rules)", 2,
         "mapped_resources.rq", "resources.json summary.national",
         lambda: {t: {"count": v["count"], "value": v["value"]} for t, v in _load("resources.json")["summary"]["national"].items()},
         keys=("type", "stat")),

    # --- Economy -------------------------------------------------------------------------------------
    Spec("economy_region_gdp_2024", "GDP by ITL1 region, 2024, whole pounds", 1, "region_gdp_2024.rq",
         "states.json gdp by fips", lambda: {s["fips"]: s["gdp"] for s in _load("states.json")}, keys=("code",)),
    Spec("economy_district_gdp_per_head_2024", "GDP per head by district, 2024", 2, "district_gdp_per_head.rq",
         "counties.json gdp_pc", lambda: _by_district("gdp_pc"), keys=("code",), tolerance=0.5,
         note="GDP 2024 divided by residents in mid-2024; the site rounds to whole pounds."),
    Spec("economy_withheld_gdp_districts", "Districts whose GDP by industry the ONS withholds", 1,
         "withheld_gdp_districts.rq", "DATA_CONTRACTS.md UK build; codes from counties.json",
         lambda: sorted(d["geoid"] for d in _districts() if d["name"] in WITHHELD_GDP_DISTRICTS), keys=("code",)),
    Spec("economy_region_gdp_per_head_series", "GDP per head by ITL1 region, 1998 to 2024, from the latest release",
         1, "region_gdp_per_head_series.rq", "ONS regional GDP, ITL workbook 1998to2024, Table 7",
         _region_gdp_per_head_series, keys=("code", "year"),
         note="The ONS's own figures, in pounds. The site keeps 2024 only."),

    # --- People --------------------------------------------------------------------------------------
    Spec("people_district_population_mid_2025", "Population by district, mid-2025", 1, "district_population.rq",
         "counties.json population", lambda: _by_district("population"), keys=("code",)),
    Spec("people_district_growth_2021_2025", "Population change by district, mid-2021 to mid-2025, as a ratio", 2,
         "district_growth.rq", "counties.json growth", lambda: _by_district("growth"), keys=("code",),
         tolerance=0.00005),
    Spec("people_district_median_age_mid_2025", "Median age by district, mid-2025, by the site's method on every age",
         2, "district_median_age.rq", "ONS MYE2 (persons), with the site's median_age()", median_ages, keys=("code",),
         note="The site's own figures (counties.json median_age) leave out everyone aged 90 and over, because its "
              "code reads the oldest column as '90+' and the workbook calls it '90 and over'. They are 0.1 to 0.8 "
              "years lower; tests/test_oracle.py checks that, and docs/outreach/site-author.md reports it."),

    # --- Prosperity and housing ----------------------------------------------------------------------
    Spec("housing_district_pay_2026", "Median gross annual full-time pay by district of residence, ASHE 2026 provisional",
         1, "district_pay.rq", "counties.json median_income", lambda: _by_district("median_income"), keys=("code",),
         note="Null where none is published (Northern Ireland's councils and suppressed figures): the graph "
              "must hold cube:Undefined there, never 0."),
    Spec("housing_district_house_price_2026_09", "Average house price by district, UK HPI 2026-09", 2,
         "district_house_price.rq", "counties.json home_value", lambda: _by_district("home_value"), keys=("code",)),
    Spec("housing_district_rent_burden", "A year's rent as a share of median full-time pay, by district", 2,
         "district_rent_burden.rq", "counties.json rent_burden", lambda: _by_district("rent_burden"), keys=("code",),
         tolerance=0.0005),
    Spec("housing_house_price_history", "Average house price for each district since 1995", 2,
         "district_house_price_history.rq", "UK HPI average prices file",
         pending="The site keeps the latest month only. Extract from the UK HPI file when uk_hpi is pinned (Phase 2)."),

    # --- Energy and resources ------------------------------------------------------------------------
    Spec("energy_metered_items", "Map items with metered grid units, and how many units each", 2,
         "metered_items.rq", "live_units.json items", lambda: {k: v["units"] for k, v in _load("live_units.json")["items"].items()},
         keys=("item",)),
    Spec("energy_operational_capacity", "Operational capacity by technology and region", 2,
         "operational_capacity.rq", "REPD and DUKES files",
         pending="The site's totals cover only the sites its thresholds keep. Extract from REPD and DUKES (Phase 2)."),
    Spec("energy_repd_pipeline_by_quarter", "REPD projects consented but not built, quarter by quarter", 3,
         "repd_pipeline.rq", "successive REPD quarterly extracts",
         pending="Needs at least two quarterly releases in the graph (Phase 3)."),

    # --- Knowledge -----------------------------------------------------------------------------------
    Spec("knowledge_top_universities", "The ten universities with most research income 2024/25: total and from UK research councils",
         2, "top_universities.rq", "wonders.json research_university metrics",
         lambda: {w["metrics"]["ukprn"]: {"total": w["metrics"]["research_gbp"],
                                           "research_councils": w["metrics"]["by_source"]["research_councils"]}
                  for w in _load("wonders.json")["wonders"] if w["rule"] == "research_university"},
         keys=("ukprn", "source")),

    # --- Land ----------------------------------------------------------------------------------------
    Spec("land_cover_by_district", "Forest, farmland and built-up shares of land by district", 2,
         "district_land_cover.rq", "counties.json forest, farmland, developed",
         lambda: {d["geoid"]: {"forest": d["forest"], "farmland": d["farmland"], "developed": d["developed"]}
                  for d in _districts()},
         keys=("code", "class"), tolerance=0.005),
    Spec("land_national_parks_area", "National parks by area, km²", 2, "national_parks.rq",
         "wonders.json national_park metrics.area_km2",
         lambda: {w["metrics"]["code"]: w["metrics"]["area_km2"] for w in _load("wonders.json")["wonders"] if w["rule"] == "national_park"},
         keys=("code",), tolerance=0.5),

    # --- Commerce ------------------------------------------------------------------------------------
    Spec("commerce_port_tonnage", "Freight tonnage by major port, 2024 and 2025", 2, "port_tonnage.rq",
         "infrastructure.json ports tonnes, tonnes_prev",
         lambda: {p["id"]: {str(p["year"]): p["tonnes"], str(p["year"] - 1): p["tonnes_prev"]}
                  for p in _load("infrastructure.json")["ports"]},
         keys=("port", "year")),
    Spec("commerce_airport_passengers", "Terminal passengers by airport, 2024 and 2025", 2, "airport_passengers.rq",
         "infrastructure.json airports passengers, passengers_prev",
         lambda: {a["icao"]: {str(a["year"]): a["passengers"], str(a["year"] - 1): a["passengers_prev"]}
                  for a in _load("infrastructure.json")["airports"]},
         keys=("icao", "year")),

    # --- Culture -------------------------------------------------------------------------------------
    Spec("culture_world_heritage", "World Heritage Sites: nation and year of inscription", 2, "world_heritage.rq",
         "wonders.json world_heritage metrics",
         lambda: {w["metrics"]["whs_id"]: {"nation": NATION_OF_REGION_ABBR.get(w["state"], ENGLAND),
                                            "inscribed": w["metrics"]["inscribed"]}
                  for w in _load("wonders.json")["wonders"] if w["rule"] == "world_heritage"},
         keys=("whs", "attribute"),
         note="wonders.json has 30 sites; the Almanac's text says 31. Ask the site's author which is right."),

    # --- Explorer and provenance ---------------------------------------------------------------------
    Spec("provenance_ashe_file", "The file the ASHE 2026 figures came from: URL, size and sha256", 1,
         "ashe_provenance.rq", "sources.json ashe files[0]",
         lambda: {k: next(s for s in _load("sources.json") if s["id"] == "ashe")["files"][0][k] for k in ("url", "bytes", "sha256")},
         keys=("attribute",)),
    Spec("provenance_lens_caveats", "The caveat the site shows for each lens, attached to its measure", 2,
         "lens_caveats.rq", "lenses.json notes", lambda: {l["id"]: l["note"] for l in _load("lenses.json")["lenses"]},
         keys=("lens",)),
    Spec("provenance_changes_between_releases", "GDP figures for the UK, Extra-Regio and the ITL1 regions that the "
         "1998 to 2024 release revised from the 1998 to 2023 release, in whole pounds", 1,
         "changes_between_releases.rq", "ONS regional GDP, ITL workbooks 1998to2023 and 1998to2024, Table 5",
         _gdp_revisions, keys=("code", "year"),
         note="ASHE releases add a year each rather than revise, so the restating GDP series shows revisions."),
]


def fixtures() -> dict[str, dict]:
    """Every fixture the specs produce, by file name."""
    out = {}
    for s in SPECS:
        if s.pending:
            continue
        out[f"{s.name}.json"] = {
            "question": s.question,
            "phase": s.phase,
            "query": s.query,
            "source": s.source,
            "keys": list(s.keys),
            "tolerance": s.tolerance,
            "note": s.note,
            "expected": s.extract(),
        }
    return out


def _dump(doc: dict) -> str:
    return json.dumps(doc, indent=1, ensure_ascii=False, sort_keys=True) + "\n"


def write() -> list[Path]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    wanted = fixtures()
    for old in OUT_DIR.glob("*.json"):
        if old.name not in wanted:
            old.unlink()
    written = []
    for name, doc in wanted.items():
        path = OUT_DIR / name
        path.write_text(_dump(doc), encoding="utf-8")
        written.append(path)
    return written


def check() -> list[str]:
    """Fixture files that are missing, extra or different from what the vendored data gives."""
    wanted = fixtures()
    present = {p.name for p in OUT_DIR.glob("*.json")} if OUT_DIR.exists() else set()
    stale = sorted((wanted.keys() - present) | (present - wanted.keys()))
    for name in sorted(wanted.keys() & present):
        if (OUT_DIR / name).read_text(encoding="utf-8") != _dump(wanted[name]):
            stale.append(name)
    return stale

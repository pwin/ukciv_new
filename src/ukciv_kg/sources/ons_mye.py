"""Mid-year population estimates (ONS, with NRS and NISRA): usual resident population at 30 June.

A restating series: each release's table MYE4 gives every year from mid-2011 to the latest on the latest
local authority boundaries, so a new release restates the earlier years. Four cubes from one workbook:

* `population`: MYE4, the total at 30 June of each year
* `population-by-age`: MYE2 (persons), the latest year by single year of age, 0 to 89 and 90 and over. Its
  observations carry `ukv:ageGroup`; the totals carry none
* `land-area`: MYE5's land area in km², on the latest boundaries
* `density`: MYE5's residents per km² of land, for each year, as the ONS publishes them.

The site derives median age from MYE2 and density from MYE5's area; the graph has the ONS's own density, and
derives median age in `derive.py`.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from pathlib import Path

from .. import site
from ..cube import Cube, Measure, instant
from . import FileSpec, Mapped, Series, VersionSpec
from .geography import area

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
OLDEST = "90 and over"   # MYE2's last age column


def age_group(column: str) -> str:
    return "ukx:age-90-and-over" if column == OLDEST else f"ukx:age-{int(column)}"


def km2(text: str) -> Decimal:
    """An area as the workbook stores it, a binary double such as 242493.94560000001, as the shortest decimal
    that reads back as the same double: 242493.9456."""
    return Decimal(repr(float(text)))


class OnsMye(Series):
    id = "ons_mye"
    site_source = "ons_mye"
    title = "Population estimates for the UK, England, Wales, Scotland and Northern Ireland"
    description = ("Usual resident population at 30 June for the UK, its nations, the English regions and every "
                   "local authority, on the latest boundaries, from mid-2011 to the latest year; the latest year by "
                   "single year of age; and land area and population density.")
    publisher = "ons"
    contributors = ("nrs", "nisra")
    landing_page = ("https://www.ons.gov.uk/peoplepopulationandcommunity/populationandmigration/populationestimates/"
                    "datasets/populationestimatesforukenglandandwalesscotlandandnorthernireland")
    attribution = "Source: Office for National Statistics licensed under the Open Government Licence v3.0."
    behaviour = "restating"
    periodicity = "ANNUAL"

    def versions(self) -> list[VersionSpec]:
        mye = site.module("sources.ons_mye")
        return [VersionSpec(f"mid-{mye.YEAR}", "v1", (FileSpec(mye.FILE, mye.URL, XLSX),),
                            release_title=f"Mid-year population estimates, mid-{mye.YEAR}")]

    def map(self, v: VersionSpec, files: dict[str, Path], known_areas: set[str]) -> Mapped:
        aliases = site.module("sources._area_codes")
        ((name, path),) = files.items()
        vi = self.version_iri(v)
        population = Cube(vi, self.iri, "population", "Usual resident population at 30 June",
                          keys=["ukv:area", "ukv:period"], measures=[Measure("ukv:population", "unit:NUM")],
                          sources=[name])
        by_age = Cube(vi, self.iri, "population-by-age", "Usual resident population at 30 June, by single year of age",
                      keys=["ukv:area", "ukv:period", "ukv:ageGroup"], measures=[Measure("ukv:population", "unit:NUM")],
                      sources=[name])
        land = Cube(vi, self.iri, "land-area", "Land area",
                    keys=["ukv:area", "ukv:period"], measures=[Measure("ukv:landArea", "unit:KiloM2", "xsd:decimal")],
                    sources=[name])
        density = Cube(vi, self.iri, "density", "Usual residents per square kilometre of land",
                       keys=["ukv:area", "ukv:period"], measures=[Measure("ukv:populationDensity", "unit:NUM-PER-KiloM2")],
                       sources=[name])
        mapped = Mapped(cubes=[population, by_age, land, density])
        mid = lambda y: instant(date(y, 6, 30))

        def rows(sheet: str):
            seen: set[str] = set()
            for r in site.xlsx_records(path, "Code", sheet):
                code = r.get("Code")
                if not code:
                    continue
                code = aliases.lad_code(code)
                if code not in known_areas:
                    mapped.skipped.add(code)
                    continue
                if code in seen:
                    raise RuntimeError(f"{path.name}: {code} appears twice in {sheet}")
                seen.add(code)
                yield code, r

        years: list[int] = []
        totals: dict[str, int] = {}
        for code, r in rows("MYE4"):
            if not years:
                years = sorted(int(k.split("-")[1]) for k in r if k.startswith("Mid-"))
            for y in years:
                population.add([code, f"mid-{y}"], {"ukv:area": area(code), "ukv:period": mid(y)},
                               {"ukv:population": int(r[f"Mid-{y}"])})
            totals[code] = int(r[f"Mid-{years[-1]}"])
        latest = years[-1]
        if f"mid-{latest}" != v.release:
            raise RuntimeError(f"{path.name}: MYE4 ends at mid-{latest}, not {v.release}")

        for code, r in rows("MYE2 - Persons"):
            ages = [c for c in r if c.isdigit()] + [OLDEST]
            if len(ages) != 91:
                raise RuntimeError(f"{path.name}: MYE2 has {len(ages)} age columns, not 91")
            counts = {c: int(r[c]) for c in ages}
            if sum(counts.values()) != int(r["All ages"]) or int(r["All ages"]) != totals.get(code):
                raise RuntimeError(f"{path.name}: {code}'s ages, its MYE2 total and MYE4 mid-{latest} disagree")
            for c, n in counts.items():
                group = age_group(c)
                by_age.add([code, f"mid-{latest}", group.split("-", 1)[1]],
                           {"ukv:area": area(code), "ukv:period": mid(latest), "ukv:ageGroup": group},
                           {"ukv:population": n})

        for code, r in rows("MYE5"):
            land.add([code, f"mid-{latest}"], {"ukv:area": area(code), "ukv:period": mid(latest)},
                     {"ukv:landArea": km2(r["Area (sq km)"])})
            for y in years:
                density.add([code, f"mid-{y}"], {"ukv:area": area(code), "ukv:period": mid(y)},
                            {"ukv:populationDensity": int(r[f"{y} people per sq. km"])})
        return mapped

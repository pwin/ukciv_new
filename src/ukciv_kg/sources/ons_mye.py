"""Mid-year population estimates (ONS, with NRS and NISRA): usual resident population at 30 June.

A restating series: each release's table MYE4 gives every year from mid-2020 to the latest on the latest
local authority boundaries, so a new release restates the earlier years. Phase 1 maps MYE4 (total population);
the single-year-of-age table (MYE2, for median age) and land area (MYE5, for density) come in Phase 2.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

from .. import site
from ..cube import Cube, Measure, instant
from . import FileSpec, Mapped, Series, VersionSpec
from .geography import area

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


class OnsMye(Series):
    id = "ons_mye"
    site_source = "ons_mye"
    title = "Population estimates for the UK, England, Wales, Scotland and Northern Ireland"
    description = ("Usual resident population at 30 June for the UK, its nations, the English regions and every "
                   "local authority, on the latest boundaries, from mid-2020 to the latest year.")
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
        (path,) = files.values()
        cube = Cube(self.version_iri(v), self.iri, "population", "Usual resident population at 30 June",
                    keys=["ukv:area", "ukv:period"], measures=[Measure("ukv:population", "unit:NUM")])
        mapped = Mapped(cubes=[cube])
        years: list[int] = []
        seen: set[str] = set()
        for r in site.xlsx_records(path, "Code", "MYE4"):
            code = r.get("Code")
            if not code:
                continue
            if not years:
                years = sorted(int(k.split("-")[1]) for k in r if k.startswith("Mid-"))
            code = aliases.lad_code(code)
            if code not in known_areas:
                mapped.skipped.add(code)
                continue
            if code in seen:
                raise RuntimeError(f"{path.name}: {code} appears twice in MYE4")
            seen.add(code)
            for y in years:
                cube.add([code, f"mid-{y}"], {"ukv:area": area(code), "ukv:period": instant(date(y, 6, 30))},
                         {"ukv:population": int(r[f"Mid-{y}"])})
        if f"mid-{years[-1]}" != v.release:
            raise RuntimeError(f"{path.name}: MYE4 ends at mid-{years[-1]}, not {v.release}")
        return mapped

"""Regional GDP (balanced): the UK, Extra-Regio, the ITL1 regions and every local authority, 1998 to the latest
year, with GVA by industry for every local authority.

A restating series: each release gives every year from 1998, and revises earlier years. Phase 1 loads two
releases, 1998 to 2023 and 1998 to 2024, so the graph holds the revisions and the latest graph takes the newer
figure for each area and year.

Each release is several workbooks. GDP at current market prices is Table 5 of the ITL and the local authority
workbooks (£ million, as published; whole pounds here, decision 9), and GDP per head is their Table 7 (in
pounds, using the population estimates available when the release was made). The ONS marks a per-head figure
it suppressed as uncertain "[u]" (Northern Ireland's 2023 figures in the 1998 to 2023 release, whose
population estimates were not yet out); Extra-Regio's is "[z]", not applicable, and is left out. GVA by industry at current basic prices is
Table 3 of one workbook per ITL1 region; the graph has it for the 1998 to 2024 release only, at the level the
site uses: the 18 sections as published (A and B together, D and E together) and the published subtotals A-E
and G-T. The subsections and divisions in the same tables are not loaded yet. The ONS withholds
some industry figures for confidentiality ("[c]"); they are `cube:Undefined` with status withheld.
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
from pathlib import Path

from .. import site
from ..cube import Cube, Measure, year
from . import FileSpec, Mapped, Series, VersionSpec
from .geography import EXTRA_REGIO, UK, area

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
BASE = "https://www.ons.gov.uk/file?uri=/economy/grossdomesticproductgdp/datasets"
FIRST_YEAR = 1998
MARKERS = {"[c]": "ukx:status-withheld"}   # published in place of a figure
PER_HEAD_MARKERS = {"[u]": "ukx:status-suppressed"}
PER_HEAD_SHEET = "Table 7"   # GDP per head at current market prices, pounds


def industry(code: str) -> str:
    return f"ukx:industry-{code}"


def whole_pounds(text: str | None) -> int:
    """A figure published in pounds."""
    if text is None or not text.strip().isdigit():
        raise ValueError(f"not a whole number of pounds: {text!r}")
    return int(text)


def pounds(text: str | None) -> int | None:
    """£ million as published -> whole pounds, exactly; None for a blank or a marker."""
    if text is None or text.strip() == "" or text.strip() in MARKERS:
        return None
    try:
        value = Decimal(text.strip()) * 1_000_000
    except InvalidOperation as exc:
        raise ValueError(f"not a figure: {text!r}") from exc
    if value != value.to_integral_value():
        raise ValueError(f"{text} £m is not a whole number of pounds")
    return int(value)


class OnsGdp(Series):
    id = "ons_gdp"
    site_source = "ons_gdp"
    title = "Regional gross domestic product: ITL regions and local authorities"
    description = ("Gross domestic product at current market prices (balanced regional accounts) for the UK, the "
                   "ITL1 regions and every local authority, from 1998, counted where the work is done. The UK "
                   "total includes Extra-Regio (mostly offshore oil and gas), which belongs to no region. Also GVA "
                   "at current basic prices by industry for every local authority.")
    publisher = "ons"
    landing_page = ("https://www.ons.gov.uk/economy/grossdomesticproductgdp/bulletins/"
                    "regionaleconomicactivitybygrossdomesticproductuk/latest")
    attribution = "Source: Office for National Statistics licensed under the Open Government Licence v3.0."
    behaviour = "restating"
    periodicity = "ANNUAL"

    def versions(self) -> list[VersionSpec]:
        gdp = site.module("sources.ons_gdp")
        previous = gdp.YEAR - 1
        prev_release = f"1998to{previous}"
        out = [VersionSpec(prev_release, "v1", (
            FileSpec(f"regional_gdp_itl_{prev_release}.xlsx", gdp.ITL_URL.replace(f"1998to{gdp.YEAR}", prev_release), XLSX),
            FileSpec(f"regional_gdp_la_{prev_release}.xlsx", gdp.LA_URL.replace(f"1998to{gdp.YEAR}", prev_release), XLSX),
        ), release_title=f"Regional GDP, 1998 to {previous}",
            note="GDP only: GVA by industry for this release is not loaded.")]
        current = f"1998to{gdp.YEAR}"
        files = [FileSpec(gdp.ITL_FILE, gdp.ITL_URL, XLSX), FileSpec(gdp.LA_FILE, gdp.LA_URL, XLSX)]
        files += [FileSpec(gdp.ind_file(itl), gdp.ind_url(itl), XLSX) for itl in gdp.IND_REGIONS]
        out.append(VersionSpec(current, "v1", tuple(files), release_title=f"Regional GDP, 1998 to {gdp.YEAR}"))
        return out

    def map(self, v: VersionSpec, files: dict[str, Path], known_areas: set[str]) -> Mapped:
        gdp_site = site.module("sources.ons_gdp")
        bounds = site.module("sources.ons_boundaries")
        aliases = site.module("sources._area_codes")
        gss_of_itl = {itl: gss for gss, itl in bounds.GSS_ITL1.items()}
        last = int(v.release[-4:])
        years = range(FIRST_YEAR, last + 1)
        vi = self.version_iri(v)
        itl_name, itl_file = next((n, p) for n, p in files.items() if n.startswith("regional_gdp_itl_"))
        la_name, la_file = next((n, p) for n, p in files.items() if n.startswith("regional_gdp_la_"))
        gdp = Cube(vi, self.iri, "gdp", "Gross domestic product at current market prices",
                   keys=["ukv:area", "ukv:period"], measures=[Measure("ukv:gdp", "cur:GBP")],
                   sources=[itl_name, la_name])
        per_head = Cube(vi, self.iri, "gdp-per-head", "Gross domestic product per head at current market prices",
                        keys=["ukv:area", "ukv:period"], measures=[Measure("ukv:gdpPerHead", "cur:GBP")],
                        statuses=sorted(set(PER_HEAD_MARKERS.values())), sources=[itl_name, la_name])
        mapped = Mapped(cubes=[gdp, per_head])

        def itl_rows(sheet: str):
            for r in site.xlsx_records(itl_file, "ITL code", sheet):
                code, level = r.get("ITL code"), r.get("ITL")
                if code == "UK":
                    yield UK, r
                elif code == EXTRA_REGIO:
                    yield EXTRA_REGIO, r
                elif level == "ITL1" and code in gss_of_itl:
                    yield gss_of_itl[code], r
                # ITL2 and ITL3 regions, and UK less Extra-Regio, are not in the reference layer yet

        def la_rows(sheet: str):
            for r in site.xlsx_records(la_file, "LA code", sheet):
                code = r.get("LA code")
                if not code:
                    continue
                code = aliases.lad_code(code)
                if code not in known_areas:
                    mapped.skipped.add(code)
                    continue
                yield code, r

        for rows in (itl_rows, la_rows):
            for code, r in rows(gdp_site.SHEET):
                self._add_years(gdp, code, r, years, "ukv:gdp")
            for code, r in rows(PER_HEAD_SHEET):
                if code != EXTRA_REGIO:   # "[z]": Extra-Regio has no residents
                    self._add_years(per_head, code, r, years, "ukv:gdpPerHead", parse=whole_pounds,
                                    markers=PER_HEAD_MARKERS)

        industry_files = {n: p for n, p in files.items() if n.startswith("gva_by_industry_")}
        if industry_files:
            mapped.cubes += self._gva(vi, industry_files, years, known_areas, mapped)
        return mapped

    def _add_years(self, cube: Cube, code: str, r: dict, years: range, measure: str, extra=None,
                   parse=None, markers=MARKERS) -> None:
        for y in years:
            text = r.get(str(y))
            status = markers.get((text or "").strip())
            value = None if status else (parse or pounds)(text)
            if value is None and status is None:
                raise RuntimeError(f"{cube.kind}: no figure and no marker for {code} {y}: {text!r}")
            keys = {"ukv:area": area(code), "ukv:period": year(y)}
            tokens = [code, str(y)]
            if extra:
                keys.update(extra[0])
                tokens.append(extra[1])
            cube.add(tokens, keys, {measure: value}, status)

    def _gva(self, vi: str, files: dict[str, Path], years: range, known_areas: set[str], mapped: Mapped) -> list[Cube]:
        gdp_site = site.module("sources.ons_gdp")
        aliases = site.module("sources._area_codes")
        total = Cube(vi, self.iri, "gva", "Gross value added at current basic prices",
                     keys=["ukv:area", "ukv:period"], measures=[Measure("ukv:gva", "cur:GBP")],
                     statuses=sorted(set(MARKERS.values())))
        by_industry = Cube(vi, self.iri, "gva-by-industry", "Gross value added at current basic prices, by industry",
                           keys=["ukv:area", "ukv:period", "ukv:industry"], measures=[Measure("ukv:gva", "cur:GBP")],
                           statuses=sorted(set(MARKERS.values())), sources=sorted(files))
        total.sources = sorted(files)
        for name, path in sorted(files.items()):
            for r in site.xlsx_records(path, "LA code", gdp_site.IND_SHEET):
                code, sic = r.get("LA code"), (r.get("SIC07") or "").strip()
                if not code:
                    continue
                code = aliases.lad_code(code)
                if code not in known_areas:
                    mapped.skipped.add(code)
                    continue
                if sic == "Total":
                    self._add_years(total, code, r, years, "ukv:gva")
                    continue
                if sic not in gdp_site.IND_CODES and sic not in gdp_site.IND_GROUPS:
                    continue   # subsections and divisions: not loaded yet
                notation = sic.split(" ")[0]
                self._add_years(by_industry, code, r, years, "ukv:gva",
                                extra=({"ukv:industry": industry(notation)}, notation))
        return [total, by_industry]


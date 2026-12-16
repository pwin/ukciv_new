"""The reference layer: the UK, its nations, the ITL1 regions, the local authority districts (December 2024)
and the travel to work areas (2011), from the ONS Open Geography Portal.

Each area has one IRI, `ukd:area/<GSS code>` (Extra-Regio, which has no GSS code, uses its ITL code), with:

* its types (an area can be several: Wales is a nation and an ITL1 region)
* its names, in English and, where the ONS gives one, Welsh
* its identifiers as `gist:ID`s (GSS and ITL codes), allocated by the ONS
* its place in the hierarchy (`gist:isGeoContainedIn`): district, ITL1 region, nation, UK
* `owl:sameAs` the ONS's own linked-data IRI (decision 2, as recommended).

Boundaries and centroids come in Phase 2, with GeoSPARQL placement.
"""

from __future__ import annotations

import json
from pathlib import Path

from .. import rdf, site
from . import FileSpec, Mapped, Series, VersionSpec, ukd

ONS = ukd("org/ons")
STATISTICS_GEOGRAPHY = "http://statistics.data.gov.uk/id/statistical-geography/"
UK = "K02000001"
ENGLAND = "E92000001"
EXTRA_REGIO = "TLZ"
NATIONS = {"E92000001", "W92000004", "S92000003", "N92000002"}


def area(code: str) -> str:
    return ukd(f"area/{code}")


def _arcgis_rows(path: Path) -> list[dict]:
    doc = json.loads(path.read_text(encoding="utf-8"))
    if "error" in doc or doc.get("exceededTransferLimit"):
        raise RuntimeError(f"{path.name}: an error or a truncated page from ArcGIS")
    return [f["attributes"] for f in doc["features"]]


def describe(g: rdf.Graph, code: str, types: list[str], names: dict[str, str], *, gss: str | None = None,
             itl: str | None = None, within: str | None = None) -> None:
    a = area(code)
    for t in types:
        g.add(a, "rdf:type", t)
    for lang, name in names.items():
        if name:
            g.add(a, "skos:prefLabel", rdf.lit(name, lang=lang))
    for scheme, text, suffix in (("ukv:GssCode", gss, "gss"), ("ukv:ItlCode", itl, "itl")):
        if text:
            ident = f"{a}/{suffix}"
            g.add(a, "gist:isIdentifiedBy", ident)
            g.add(ident, "rdf:type", scheme)
            g.add(ident, "gist:uniqueText", rdf.lit(text))
            g.add(ident, "gist:isAllocatedBy", ONS)
    if gss:
        g.add(a, "owl:sameAs", STATISTICS_GEOGRAPHY + gss)
    if within:
        g.add(a, "gist:isGeoContainedIn", area(within))


class Boundaries(Series):
    id = "ons_boundaries"
    site_source = "ons_boundaries"
    kind = "reference"
    title = "Local authority districts (December 2024), ITL1 regions, nations and the UK"
    description = ("The 361 local authority districts of the UK on their December 2024 boundaries, the ITL1 "
                   "region each belongs to (ONS lookup, January 2025), the nation each belongs to, and the UK.")
    publisher = "ons"
    landing_page = "https://geoportal.statistics.gov.uk/"
    attribution = ("Source: Office for National Statistics licensed under the Open Government Licence v3.0. "
                   "Contains OS data © Crown copyright and database right 2024.")
    behaviour = "vintage"
    periodicity = "ANNUAL"

    def versions(self) -> list[VersionSpec]:
        geo = site.module("sources._ons_geo")
        bounds = site.module("sources.ons_boundaries")
        # The same request as the site's (one page of up to 1,000 rows), so its sha256 can be compared.
        itl = geo.query_url(bounds.LOOKUP_SERVICE, fields="LAD24CD,LAD24NM,ITL125CD,ITL125NM", order_by="LAD24CD",
                            count=1000)
        ctry = geo.query_url("LAD24_CTRY24_UK_LU", fields="LAD24CD,LAD24NM,LAD24NMW,CTRY24CD,CTRY24NM",
                             order_by="LAD24CD", count=1000)
        return [VersionSpec("2024-12", "v1", (
            FileSpec("lad24_itl_lookup.json", itl, "application/json"),
            FileSpec("lad24_ctry24_lookup.json", ctry, "application/json"),
        ), release_title="Local authority districts, December 2024; ITL, January 2025")]

    def map(self, v: VersionSpec, files: dict[str, Path], known_areas: set[str]) -> Mapped:
        bounds = site.module("sources.ons_boundaries")
        # The lookup is keyed at LAU1 level, so a district with two LAU1s (North Ayrshire) comes twice.
        itl_rows = []
        for r in _arcgis_rows(files["lad24_itl_lookup.json"]):
            same = [x for x in itl_rows if x["LAD24CD"] == r["LAD24CD"]]
            if same and same[0]["ITL125CD"] != r["ITL125CD"]:
                raise RuntimeError(f"{r['LAD24CD']} is in two ITL1 regions")
            if not same:
                itl_rows.append(r)
        ctry_rows = {r["LAD24CD"]: r for r in _arcgis_rows(files["lad24_ctry24_lookup.json"])}
        gss_of_itl = {itl: gss for gss, itl in bounds.GSS_ITL1.items()}
        g = rdf.Graph(self.version_iri(v))

        describe(g, UK, ["ukv:Country"], {"en": "United Kingdom"}, gss=UK)
        nations = {r["CTRY24CD"]: r["CTRY24NM"] for r in ctry_rows.values()}
        if set(nations) != NATIONS:
            raise RuntimeError(f"expected the four nations, found {sorted(nations)}")
        regions = {r["ITL125CD"]: r["ITL125NM"] for r in itl_rows}
        if set(regions) != set(gss_of_itl):
            raise RuntimeError(f"expected the 12 ITL1 regions, found {sorted(regions)}")
        for itl, itl_name in sorted(regions.items()):
            gss = gss_of_itl[itl]
            types = ["ukv:Itl1Region"] + (["ukv:Nation"] if gss in NATIONS else [])
            describe(g, gss, types, {"en": bounds.ITL1_NAME[itl]}, gss=gss, itl=itl,
                     within=ENGLAND if gss.startswith("E12") else UK)
            if itl_name != bounds.ITL1_NAME[itl]:
                g.add(area(gss), "skos:altLabel", rdf.lit(itl_name, lang="en"))
        describe(g, ENGLAND, ["ukv:Nation"], {"en": nations[ENGLAND]}, gss=ENGLAND, within=UK)
        describe(g, EXTRA_REGIO, ["ukv:ExtraRegio"], {"en": "Extra-Regio"}, itl=EXTRA_REGIO)

        for r in itl_rows:
            code, region = r["LAD24CD"], gss_of_itl[r["ITL125CD"]]
            c = ctry_rows.get(code)
            if c is None:
                raise RuntimeError(f"{code} {r['LAD24NM']} is not in the LAD to country lookup")
            nation = region if region in NATIONS else ENGLAND
            if c["CTRY24CD"] != nation:
                raise RuntimeError(f"{code}: ITL1 region {r['ITL125CD']} is in {nation}, but the country "
                                   f"lookup says {c['CTRY24CD']}")
            describe(g, code, ["ukv:LocalAuthorityDistrict"],
                     {"en": r["LAD24NM"], "cy": (c.get("LAD24NMW") or "").strip()}, gss=code, within=region)
        if len(itl_rows) != 361 or len(ctry_rows) != 361:
            raise RuntimeError(f"expected 361 districts, found {len(itl_rows)} and {len(ctry_rows)}")
        areas = {UK, EXTRA_REGIO} | NATIONS | set(gss_of_itl.values()) | {r["LAD24CD"] for r in itl_rows}
        return Mapped(graph=g, areas=areas)


class Ttwa(Series):
    id = "ttwa"
    site_source = "ttwa"
    kind = "reference"
    title = "Travel to work areas (2011)"
    description = ("The 228 travel to work areas of the UK (2011): areas where most people both live and work, "
                   "defined from the 2011 census. Some cross the border between England and Wales or Scotland.")
    publisher = "ons"
    landing_page = "https://geoportal.statistics.gov.uk/"
    attribution = "Source: Office for National Statistics licensed under the Open Government Licence v3.0."
    behaviour = "vintage"
    periodicity = "IRREG"
    SERVICE = "TTWA_2011_UK_NC_V4_664276d1d7604d4ea60a49debcdfcf64"

    def versions(self) -> list[VersionSpec]:
        geo = site.module("sources._ons_geo")
        url = geo.query_url(self.SERVICE, fields="TTWA11CD,TTWA11NM", order_by="TTWA11CD", count=1000)
        return [VersionSpec("2011", "v1", (FileSpec("ttwa11_names_codes.json", url, "application/json"),),
                            release_title="Travel to work areas, 2011")]

    def map(self, v: VersionSpec, files: dict[str, Path], known_areas: set[str]) -> Mapped:
        rows = _arcgis_rows(files["ttwa11_names_codes.json"])
        g = rdf.Graph(self.version_iri(v))
        for r in rows:
            describe(g, r["TTWA11CD"], ["ukv:TravelToWorkArea"], {"en": r["TTWA11NM"]}, gss=r["TTWA11CD"],
                     within=UK)
        if len(rows) != 228:
            raise RuntimeError(f"expected 228 travel to work areas, found {len(rows)}")
        return Mapped(graph=g, areas={r["TTWA11CD"] for r in rows})


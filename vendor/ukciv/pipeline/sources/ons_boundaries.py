"""Local authority districts (December 2024) and the ITL1 region each belongs to, from the ONS Open Geography
Portal.

The map's "states" are the 12 ITL1 regions (9 English regions, Wales, Scotland, Northern Ireland) and its
"counties" are the 361 local authority districts. A region is the union of its districts in ONS's official
LAD → ITL lookup, so region borders are exactly district borders.
"""

from __future__ import annotations

import json

from ..core.geo import geojson_rings
from ..core.source import Source, SourceInfo
from ._ons_geo import fetch_table, query_url, table_rows, thin_ring

LAD_SERVICE = "Local_Authority_Districts_December_2024_Boundaries_UK_BGC"
LOOKUP_SERVICE = "ITL125_ITL225_ITL325_LAU125_LAD24_UK_LU"
LAD_FILE = "lad_dec2024_uk_bgc.geojson"
THIN_DEG = 0.001  # ~110 m: see _ons_geo.thin_ring

# The usual names of the ITL1 regions (ONS's ITL names add "(England)") and short labels (the map's "abbr").
# ITL codes stay the ids.
ITL1_NAME = {
    "TLC": "North East", "TLD": "North West", "TLE": "Yorkshire and The Humber", "TLF": "East Midlands",
    "TLG": "West Midlands", "TLH": "East of England", "TLI": "London", "TLJ": "South East", "TLK": "South West",
    "TLL": "Wales", "TLM": "Scotland", "TLN": "Northern Ireland",
}
ITL1_ABBR = {
    "TLC": "NE", "TLD": "NW", "TLE": "YH", "TLF": "EM", "TLG": "WM", "TLH": "EE",
    "TLI": "LDN", "TLJ": "SE", "TLK": "SW", "TLL": "WAL", "TLM": "SCO", "TLN": "NI",
}
# The same 12 areas under their GSS codes (English regions and the three other nations), which population and
# census tables use. ITL1 regions are exactly these areas.
GSS_ITL1 = {
    "E12000001": "TLC", "E12000002": "TLD", "E12000003": "TLE", "E12000004": "TLF", "E12000005": "TLG",
    "E12000006": "TLH", "E12000007": "TLI", "E12000008": "TLJ", "E12000009": "TLK",
    "W92000004": "TLL", "S92000003": "TLM", "N92000002": "TLN",
}
UK_GSS = "K02000001"


class OnsBoundaries(Source):
    info = SourceInfo(
        id="ons_boundaries",
        title="Local Authority Districts (December 2024) boundaries, and LAD to ITL lookup",
        publisher="Office for National Statistics (Open Geography Portal)",
        homepage="https://geoportal.statistics.gov.uk/",
        license="Open Government Licence v3.0. Contains OS data © Crown copyright and database right 2024; "
        "contains National Statistics data © Crown copyright and database right 2024",
        description="The 361 local authority districts of the UK (generalised, clipped to the coastline) and the "
        "official lookup from each district to its International Territorial Level (ITL, January 2025) regions. "
        "The map's 12 regions are the ITL1 regions: the nine English regions, Wales, Scotland and Northern Ireland.",
        used_for=["Land vs. water", "Region borders", "Local authority lookup for every hex"],
    )

    def fetch(self, force=False):
        self.download(query_url(LAD_SERVICE, fields="LAD24CD,LAD24NM,LONG,LAT", geometry=True), LAD_FILE, force=force)
        fetch_table(self, LOOKUP_SERVICE, "lad24_itl_lookup", fields="LAD24CD,LAD24NM,ITL125CD,ITL125NM",
                    order_by="LAD24CD", force=force)

    def process(self):
        lookup_files = sorted(p.name for p in self.raw_dir.glob("lad24_itl_lookup_*.json"))
        itl = {r["LAD24CD"]: r for r in table_rows(self.raw_dir, lookup_files)}
        lads = []
        for f in json.loads((self.raw_dir / LAD_FILE).read_text())["features"]:
            p = f["properties"]
            code = p["LAD24CD"]
            if code not in itl:
                raise RuntimeError(f"{code} {p['LAD24NM']} is not in the LAD → ITL lookup")
            rings = [thin_ring(r, THIN_DEG) for r in geojson_rings(f["geometry"])]
            lads.append({
                "code": code, "name": p["LAD24NM"], "itl1": itl[code]["ITL125CD"],
                "lon": p["LONG"], "lat": p["LAT"], "rings": rings,
            })
        regions = {}
        for r in itl.values():
            regions[r["ITL125CD"]] = r["ITL125NM"]
        missing = sorted(set(itl) - {l["code"] for l in lads})
        if missing:
            raise RuntimeError(f"lookup districts without a boundary: {missing}")
        print(f"    {len(lads)} districts, {sum(len(r) for l in lads for r in l['rings']):,} vertices after thinning; "
              f"{len(regions)} ITL1 regions")
        return {
            "vintage": "LAD December 2024 (BGC); ITL January 2025",
            "_files": [LAD_FILE, *lookup_files],
            "regions": [{"code": c, "abbr": ITL1_ABBR.get(c, c), "name": ITL1_NAME.get(c, regions[c]), "itl_name": regions[c]}
                        for c in sorted(regions)],
            "lads": sorted(lads, key=lambda l: l["code"]),
        }

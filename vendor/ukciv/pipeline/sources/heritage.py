"""Wonders for the UK: World Heritage Sites (Wikidata) and national parks (ONS boundaries).

* `world_heritage`: one point per UK World Heritage Site from a Wikidata SPARQL query (CC0). The query drops component
  parts (ids like 430ter-012), the delisted Liverpool site and the four sites in overseas territories, and keeps one
  item per site (the one for the inscribed site rather than a monument inside it). UNESCO's own data needs written
  permission to reuse, so names, inscription years and categories come from WHS below, checked against UNESCO's UK
  page: the query's site ids must equal WHS's keys, or processing stops.
* `national_parks`: the 15 national parks of Great Britain (ONS, December 2022 boundaries, generalised, version 4),
  with their boundaries, so the builder can shade the hexes they cover.
"""

from __future__ import annotations

import json
import urllib.parse

from ._ons_geo import query_url, thin_ring
from ..core.geo import geojson_rings, load_geojson
from ..core.source import Source, SourceInfo

# --- World Heritage Sites -------------------------------------------------------------------------------------------

WHS_QUERY = """SELECT ?whs ?item ?label ?lon ?lat ?via WHERE {
  { SELECT ?whs (MIN(?key) AS ?pick) WHERE {
      ?i wdt:P757 ?raw .
      ?i wdt:P17 wd:Q145 .
      FILTER(!CONTAINS(?raw, "-"))
      FILTER NOT EXISTS { ?i p:P1435 ?d . ?d ps:P1435 wd:Q9259 ; pq:P582 ?end . }
      OPTIONAL { ?i wdt:P131* ?bot . hint:Prior hint:gearing "forward" . ?bot wdt:P31 wd:Q46395 . }
      FILTER(!BOUND(?bot))
      ?i wikibase:sitelinks ?n .
      OPTIONAL { ?i rdfs:label ?l . FILTER(LANG(?l) = "en") }
      OPTIONAL { ?i wdt:P625 ?c .
        FILTER(geof:longitude(?c) > -9 && geof:longitude(?c) < 2 && geof:latitude(?c) > 49 && geof:latitude(?c) < 61) }
      OPTIONAL { ?i wdt:P527 ?p . ?p wdt:P17 wd:Q145 . ?p wdt:P625 ?pc .
        FILTER(geof:longitude(?pc) > -9 && geof:longitude(?pc) < 2 && geof:latitude(?pc) > 49 && geof:latitude(?pc) < 61) }
      BIND(REPLACE(?raw, "[a-z]+$", "") AS ?whs)
      BIND(CONCAT(SUBSTR(STR(10000 + ?n), 2), "|", STR(?i), "|",
                  IF(BOUND(?c), "own", IF(BOUND(?pc), "part", "none")), "|",
                  COALESCE(STR(?c), STR(?pc), ""), "|", COALESCE(?l, "")) AS ?key)
    } GROUP BY ?whs }
  BIND(STRAFTER(?pick, "|") AS ?r1)
  BIND(IRI(STRBEFORE(?r1, "|")) AS ?item)
  BIND(STRAFTER(?r1, "|") AS ?r2)
  BIND(STRBEFORE(?r2, "|") AS ?via)
  BIND(STRAFTER(?r2, "|") AS ?r3)
  BIND(STRBEFORE(?r3, "|") AS ?wkt)
  BIND(STRAFTER(?r3, "|") AS ?label)
  BIND(REPLACE(?wkt, "^Point\\\\(([-0-9.]+) ([-0-9.]+)\\\\)$", "$1") AS ?lon)
  BIND(REPLACE(?wkt, "^Point\\\\(([-0-9.]+) ([-0-9.]+)\\\\)$", "$2") AS ?lat)
}
ORDER BY xsd:integer(?whs)
"""
WHS_URL = "https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query": WHS_QUERY, "format": "json"})
WHS_FILE = "wikidata_uk_world_heritage_sites.json"

# UNESCO id → (name, short label, years inscribed and extended, category, transnational). The UK's 31 sites (UNESCO
# lists 35 for the UK; the other four are in overseas territories).
WHS = {
    "369": ("Giant's Causeway and Causeway Coast", "Giant's Causeway", [1986], "natural", False),
    "370": ("Durham Castle and Cathedral", "Durham", [1986], "cultural", False),
    "371": ("Ironbridge Gorge", "Ironbridge Gorge", [1986], "cultural", False),
    "372": ("Studley Royal Park including the Ruins of Fountains Abbey", "Fountains Abbey", [1986], "cultural", False),
    "373": ("Stonehenge, Avebury and Associated Sites", "Stonehenge", [1986], "cultural", False),
    "374": ("Castles and Town Walls of King Edward in Gwynedd", "Gwynedd castles", [1986], "cultural", False),
    "387": ("St Kilda", "St Kilda", [1986, 2004, 2005], "mixed", False),
    "422": ("The English Lake District", "Lake District", [2017], "cultural", False),
    "425": ("Blenheim Palace", "Blenheim", [1987], "cultural", False),
    "426": ("Palace of Westminster and Westminster Abbey including Saint Margaret's Church", "Westminster", [1987],
            "cultural", False),
    "428": ("City of Bath", "Bath", [1987], "cultural", False),
    "429": ("New Lanark", "New Lanark", [2001], "cultural", False),
    "430": ("Frontiers of the Roman Empire", "Hadrian's Wall", [1987, 2005, 2008], "cultural", True),
    "488": ("Tower of London", "Tower of London", [1988], "cultural", False),
    "496": ("Canterbury Cathedral, St Augustine's Abbey, and St Martin's Church", "Canterbury", [1988], "cultural",
            False),
    "514": ("Heart of Neolithic Orkney", "Neolithic Orkney", [1999], "cultural", False),
    "728": ("Old and New Towns of Edinburgh", "Edinburgh", [1995], "cultural", False),
    "795": ("Maritime Greenwich", "Greenwich", [1997], "cultural", False),
    "984": ("Blaenavon Industrial Landscape", "Blaenavon", [2000], "cultural", False),
    "1028": ("Saltaire", "Saltaire", [2001], "cultural", False),
    "1029": ("Dorset and East Devon Coast", "Jurassic Coast", [2001], "natural", False),
    "1030": ("Derwent Valley Mills", "Derwent Valley Mills", [2001], "cultural", False),
    "1084": ("Royal Botanic Gardens, Kew", "Kew Gardens", [2003], "cultural", False),
    "1215": ("Cornwall and West Devon Mining Landscape", "Cornish mining", [2006], "cultural", False),
    "1303": ("Pontcysyllte Aqueduct and Canal", "Pontcysyllte", [2009], "cultural", False),
    "1468": ("Moravian Church Settlements", "Gracehill", [2015, 2024], "cultural", True),
    "1485": ("The Forth Bridge", "Forth Bridge", [2015], "cultural", False),
    "1594": ("Jodrell Bank Observatory", "Jodrell Bank", [2019], "cultural", False),
    "1613": ("The Great Spa Towns of Europe", "Great Spa Towns", [2021], "cultural", True),
    "1633": ("The Slate Landscape of Northwest Wales", "Welsh slate", [2021], "cultural", False),
    "1722": ("The Flow Country", "Flow Country", [2024], "natural", False),
}
# Where the UK's part of a site in several countries joined later than the site itself.
UK_PART = {"1468": "Gracehill, County Antrim, joined the site in 2024.",
           "430": "The UK's parts are Hadrian's Wall (1987) and the Antonine Wall (2008).",
           "1613": "Bath is the UK's town among the eleven."}


class WorldHeritage(Source):
    info = SourceInfo(
        id="world_heritage",
        title="UK World Heritage Sites: positions from Wikidata",
        publisher="Wikidata",
        homepage="https://www.wikidata.org/wiki/Property:P757",
        license="CC0 1.0 (public domain)",
        description="One point for each of the UK's 31 World Heritage Sites (UNESCO lists 35 for the UK; four are "
        "in overseas territories), from Wikidata's World Heritage Site ids and coordinates. Names, inscription "
        "years and categories are set in this project's code and checked against UNESCO's list for the UK; UNESCO's "
        "own data is not reused. For a site in several countries the point is in the UK part.",
        used_for=["Wonders on the map", "Culture advisor"],
    )

    def fetch(self, force=False):
        self.download(WHS_URL, WHS_FILE, force=force, headers={"Accept": "application/sparql-results+json"})

    def process(self):
        rows = json.loads((self.raw_dir / WHS_FILE).read_text())["results"]["bindings"]
        got = {}
        for r in rows:
            v = {k: x["value"] for k, x in r.items()}
            if not v.get("lon") or not v.get("lat"):
                raise RuntimeError(f"world_heritage: site {v['whs']} has no UK coordinate")
            got[v["whs"]] = {"item": v["item"].rsplit("/", 1)[-1], "label": v.get("label"), "via": v.get("via"),
                             "lon": round(float(v["lon"]), 5), "lat": round(float(v["lat"]), 5)}
        if set(got) != set(WHS):
            raise RuntimeError(f"world_heritage: Wikidata sites {sorted(set(got) - set(WHS))} not in WHS, "
                               f"{sorted(set(WHS) - set(got))} missing; check UNESCO's UK list and update WHS")
        sites = []
        for whs_id, (name, short, years, category, multi) in WHS.items():
            sites.append({"id": whs_id, "name": name, "short": short, "inscribed": years[0], "extended": years[1:],
                          "category": category, "transnational": multi, "uk_part": UK_PART.get(whs_id),
                          **got[whs_id]})
        print(f"    {len(sites)} UK World Heritage Sites")
        return {"vintage": "Wikidata, World Heritage Sites in the UK (list current to the 2026 session)",
                "_files": [WHS_FILE], "sites": sites}


# --- national parks -------------------------------------------------------------------------------------------------

NP_SERVICE = "National_Parks_December_2022_Boundaries_GB_BGC_V4"
NP_FILE = "national_parks_dec2022_gb_bgc_v4.geojson"
THIN_DEG = 0.002  # ~200 m: plenty for 8 km hexes


class NationalParks(Source):
    info = SourceInfo(
        id="national_parks",
        title="National Parks (December 2022) Boundaries GB BGC (V4)",
        publisher="Office for National Statistics",
        homepage="https://geoportal.statistics.gov.uk/",
        license="Open Government Licence v3.0. Source: Office for National Statistics licensed under the Open "
                "Government Licence v.3.0. Contains OS data © Crown copyright and database right 2026",
        description="Boundaries of the 15 national parks in Great Britain (10 in England, including the Broads, "
        "3 in Wales and 2 in Scotland), generalised to 20 m. Northern Ireland has no national parks.",
        used_for=["Wonders on the map", "Protected land on the map", "Culture advisor"],
    )

    def fetch(self, force=False):
        self.download(query_url(NP_SERVICE, fields="NPARK22CD,NPARK22NM,LONG,LAT", geometry=True,
                                order_by="NPARK22CD"), NP_FILE, force=force)

    def process(self):
        parks = []
        for f in load_geojson(self.raw_dir / NP_FILE):
            p = f["properties"]
            rings = [[(round(x, 5), round(y, 5)) for x, y in thin_ring(r, THIN_DEG)] for r in geojson_rings(f["geometry"])]
            parks.append({"code": p["NPARK22CD"], "name": p["NPARK22NM"].strip(), "lon": p["LONG"], "lat": p["LAT"],
                          "rings": rings})
        if len(parks) != 15:
            raise RuntimeError(f"national_parks: expected 15 parks, found {len(parks)}")
        print(f"    {len(parks)} national parks")
        return {"vintage": "ONS National Parks, December 2022 boundaries (V4)", "_files": [NP_FILE], "parks": parks}

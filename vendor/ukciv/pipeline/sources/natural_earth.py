from ..core.geo import bbox_intersects, geojson_lines, geojson_rings, load_geojson
from ..core.source import Source, SourceInfo

# Pinned to a release tag so the content (and sha256) cannot change under the same URL.
TAG = "v5.1.2"
BASE = f"https://raw.githubusercontent.com/nvkelso/natural-earth-vector/{TAG}/geojson"
BBOX = (-13.0, 48.4, 6.0, 62.6)  # lon/lat window around the UK and the map margin (same as the DEM window)
UK = "GBR"


class NaturalEarth(Source):
    info = SourceInfo(
        id="natural_earth",
        title="Natural Earth 1:10m (countries, lakes, rivers, with the Europe supplements)",
        publisher="Natural Earth",
        homepage="https://www.naturalearthdata.com/",
        license="Public domain",
        description="Neighbouring land (Ireland, France, Norway, the Isle of Man and the Channel Islands; shown "
        "fogged, because the Crown Dependencies are outside UK statistics), large lakes and lochs, and major rivers. "
        f"1:10m line work plus Natural Earth's more detailed Europe supplements, pinned to release {TAG}.",
        used_for=["Foreign land (Ireland, France, Norway, Isle of Man, Channel Islands)", "Lakes", "Rivers"],
    )

    FILES = ["ne_10m_admin_0_countries", "ne_10m_lakes", "ne_10m_lakes_europe",
             "ne_10m_rivers_lake_centerlines", "ne_10m_rivers_europe"]

    def _path(self, name):
        return f"{TAG}/{name}.geojson"

    def fetch(self, force=False):
        for name in self.FILES:
            self.download(f"{BASE}/{name}.geojson", self._path(name), force=force)

    def _features(self, name):
        return load_geojson(self.raw_dir / self._path(name))

    def process(self):
        # Every non-UK country with land in the window, keeping only its rings there, so foreign coasts inside
        # the map are land rather than sea. The UK itself comes from the ONS district boundaries.
        countries = []
        for f in self._features("ne_10m_admin_0_countries"):
            if f["properties"].get("ADM0_A3") == UK:
                continue
            rings = [r for r in geojson_rings(f["geometry"]) if bbox_intersects(r, BBOX)]
            if rings:
                countries.append({"name": f["properties"]["ADMIN"], "rings": rings})
        lakes, seen = [], set()
        for name in ("ne_10m_lakes", "ne_10m_lakes_europe"):
            for f in self._features(name):
                if not f["geometry"]:
                    continue
                rings = geojson_rings(f["geometry"])
                key = (f["properties"].get("name"), round(rings[0][0][0], 2) if rings else None)
                if rings and bbox_intersects(rings[0], BBOX) and key not in seen:
                    seen.add(key)
                    lakes.append({"name": f["properties"].get("name"), "rings": rings})
        rivers = []
        for name in ("ne_10m_rivers_lake_centerlines", "ne_10m_rivers_europe"):
            for f in self._features(name):
                p = f["properties"]
                if not f["geometry"]:
                    continue
                for line in geojson_lines(f["geometry"]):
                    if bbox_intersects(line, BBOX):
                        rivers.append({"name": p.get("name"), "rank": int(p.get("scalerank") or 10),
                                       "featurecla": p.get("featurecla"), "line": line})
        print(f"    {len(countries)} neighbouring countries, {len(lakes)} lakes, {len(rivers)} river lines in the window")
        return {
            "vintage": f"Natural Earth {TAG} (1:10m and Europe supplements)",
            "_files": [self._path(n) for n in self.FILES],
            "countries": countries,
            "lakes": lakes,
            "rivers": rivers,
        }


class NaturalEarthRoads(Source):
    """Natural Earth 1:10m roads and railroads (tile improvements). A separate source from the 1:50m set so the
    map's land and water (which the `world` builder reads) do not depend on these two ~45 MB files."""

    info = SourceInfo(
        id="natural_earth_roads",
        title="Natural Earth 1:10m roads and railways",
        publisher="Natural Earth",
        homepage="https://www.naturalearthdata.com/",
        license="Public domain",
        description="Motorways, major A roads and main railways in the UK, as 1:10m line work. Shown as map art "
        "(roads and rail between hex centres), not as statistics: the alignment dates from Natural Earth's older "
        "releases, carries no traffic data, and the rail layer holds only the main lines. Files are pinned to the "
        f"natural-earth-vector release {TAG}.",
        used_for=["Motorways and major roads on the map", "Railways on the map"],
    )

    FILES = ["ne_10m_roads", "ne_10m_railroads"]

    def _path(self, name):
        return f"{TAG}/{name}.geojson"

    def fetch(self, force=False):
        for name in self.FILES:
            self.download(f"{BASE}/{name}.geojson", self._path(name), force=force)

    def process(self):
        roads, rail, types = [], [], {}
        for f in load_geojson(self.raw_dir / self._path("ne_10m_roads")):
            p = f["properties"]
            # European roads carry no country field: keep those in the map window (Ireland's too) and let the
            # builder clip to UK land. `local` holds the national road number (M6, A1(M), A9).
            if p.get("continent") != "Europe" or p.get("featurecla") == "Ferry" or "Ferry" in str(p.get("type")):
                continue
            lines = [ln for ln in geojson_lines(f["geometry"]) if bbox_intersects(ln, BBOX)]
            if not lines:
                continue
            types[p.get("type")] = types.get(p.get("type"), 0) + 1
            roads.append({
                "type": p.get("type") or None,            # Major Highway, Secondary Highway, ...
                "name": (str(p.get("local")).strip() or None) if p.get("local") not in (None, "") else None,
                "expressway": 1 if p.get("expressway") == 1 else 0,
                "scalerank": p.get("scalerank"),
                "lines": [[(round(x, 4), round(y, 4)) for x, y in ln] for ln in lines],
            })
        for f in load_geojson(self.raw_dir / self._path("ne_10m_railroads")):
            p = f["properties"]
            # No country field: the bbox keeps Irish and French lines too; the builder clips to UK land.
            lines = [ln for ln in geojson_lines(f["geometry"]) if bbox_intersects(ln, BBOX)]
            if lines:
                rail.append({"scalerank": p.get("scalerank"), "category": p.get("category"),
                             "lines": [[(round(x, 4), round(y, 4)) for x, y in ln] for ln in lines]})
        print(f"    {len(roads)} road features ({types}), {len(rail)} rail features in the map window")
        return {
            "vintage": f"Natural Earth {TAG} (1:10m)",
            "_files": [self._path(n) for n in self.FILES],
            "roads": roads,
            "rail": rail,
        }

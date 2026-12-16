"""Land cover: MODIS MCD12Q1 annual land cover (IGBP classes, 500 m), as served by NASA GIBS.

One classified PNG of the UK window (a WMS GetMap request; each pixel is one class colour) plus GIBS's colour
map, which says which colour is which class. ESA WorldCover (10 m) was the first choice, but its WMS was down and
its tiles are about a gigabyte of GeoTIFFs; at the map's 8 km hexes MODIS's 500 m pixels give several hundred
samples per hex, which is plenty for a hex's dominant cover and its shares.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET

from ..core.png import decode
from ..core.source import Source, SourceInfo

YEAR = 2024
LAYER = "MODIS_Combined_L3_IGBP_Land_Cover_Type_Annual"
LAT, LON = (49.7, 61.0), (-9.0, 2.2)  # the UK's land (Scilly to Unst, Northern Ireland to Lowestoft)
STEP = 0.004  # degrees per pixel: ~445 m north-south, ~250 m east-west at 55°N (MODIS pixels are ~463 m)
WIDTH, HEIGHT = round((LON[1] - LON[0]) / STEP), round((LAT[1] - LAT[0]) / STEP)
URL = (
    "https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.3.0"
    f"&LAYERS={LAYER}&STYLES=&CRS=EPSG:4326&BBOX={LAT[0]},{LON[0]},{LAT[1]},{LON[1]}"
    f"&WIDTH={WIDTH}&HEIGHT={HEIGHT}&FORMAT=image/png&TIME={YEAR}-01-01"
)
COLORMAP_URL = "https://gibs.earthdata.nasa.gov/colormaps/v1.3/MODIS_IGBP_Land_Cover_Type.xml"
FILE = f"mcd12q1_igbp_{YEAR}_uk_{STEP}deg.png"
COLORMAP_FILE = "MODIS_IGBP_Land_Cover_Type.xml"

# IGBP class names (MCD12Q1 LC_Type1), for the Almanac and the world builder's rules.
IGBP = {
    1: "Evergreen needleleaf forest", 2: "Evergreen broadleaf forest", 3: "Deciduous needleleaf forest",
    4: "Deciduous broadleaf forest", 5: "Mixed forest", 6: "Closed shrubland", 7: "Open shrubland",
    8: "Woody savanna", 9: "Savanna", 10: "Grassland", 11: "Permanent wetland", 12: "Cropland",
    13: "Urban and built-up", 14: "Cropland/natural vegetation mosaic", 15: "Permanent snow and ice", 16: "Barren",
    17: "Water",
}


class Landcover(Source):
    info = SourceInfo(
        id="landcover",
        title=f"MODIS land cover type (MCD12Q1, IGBP classes), {YEAR}",
        publisher="NASA LP DAAC (MCD12Q1 v6.1), served by NASA Global Imagery Browse Services (GIBS)",
        homepage="https://lpdaac.usgs.gov/products/mcd12q1v061/",
        license="NASA open data: no restrictions on use; cite Friedl, M. & Sulla-Menashe, D., MCD12Q1 v061, "
        "NASA EOSDIS LP DAAC, doi:10.5067/MODIS/MCD12Q1.061",
        description=f"Annual land cover from the MODIS satellites at 500 m, {YEAR}, in the 17 IGBP classes "
        "(forest types, shrubland, savanna, grassland, wetland, cropland, built-up, snow, barren, water). Sampled "
        "on a 0.8 km lattice inside each hex to give its dominant cover and land-cover shares. A global "
        "classification: it calls much of lowland Britain's hedged pasture \"savanna\" (grass with scattered "
        "trees) and lumps rough grazing and moorland into \"grassland\".",
        used_for=["Land cover (forest, farmland, moorland, built-up)", "Land-cover shares per hex and region"],
    )

    def fetch(self, force=False):
        self.download(URL, FILE, force=force, expect_binary=True)
        self.download(COLORMAP_URL, COLORMAP_FILE, force=force)

    def process(self):
        legend = {}
        root = ET.parse(self.raw_dir / COLORMAP_FILE).getroot()
        for e in root.iter("ColorMapEntry"):
            if e.get("nodata") == "true" or not e.get("sourceValue"):
                continue
            rgb = tuple(int(v) for v in e.get("rgb").split(","))
            value = int(e.get("sourceValue").split(",")[-1])  # "0,17" (water) → 17
            if value in IGBP:
                legend[rgb] = value
        img = decode(self.raw_dir / FILE)
        if (img["width"], img["height"]) != (WIDTH, HEIGHT):
            raise RuntimeError(f"{FILE}: {img['width']}×{img['height']}, expected {WIDTH}×{HEIGHT}")
        ch = img["channels"]
        if ch < 3:
            raise RuntimeError(f"{FILE}: expected an RGB(A) image, got {ch} channel(s)")
        # One character per pixel: chr(48 + class), "0" (48) = no data / unknown colour.
        rows, unknown = [], 0
        lut: dict[bytes, str] = {}
        for row in img["rows"]:
            out = []
            for i in range(0, len(row), ch):
                px = row[i:i + 3]
                c = lut.get(px)
                if c is None:
                    if ch == 4 and row[i + 3] == 0:
                        c = "0"  # transparent: no data
                    else:
                        c = chr(48 + legend.get(tuple(px), 0))
                    lut[px] = c
                out.append(c)
            line = "".join(out)
            unknown += line.count("0")
            rows.append(line)
        n = WIDTH * HEIGHT
        print(f"    {WIDTH}×{HEIGHT} pixels, {len(lut)} distinct colours, {unknown / n:.1%} no data or unmatched")
        return {
            "vintage": f"MODIS MCD12Q1 v6.1, {YEAR} (IGBP), via NASA GIBS",
            "_files": [FILE, COLORMAP_FILE],
            "lon0": LON[0], "lat0": LAT[1], "step": STEP,  # pixel (c, r) centre: lon0 + (c + .5)·step, lat0 − (r + .5)·step
            "cols": WIDTH, "rows": rows,
            "classes": {str(k): v for k, v in IGBP.items()},
            "encoding": "chr(48 + IGBP class); '0' = no data",
        }

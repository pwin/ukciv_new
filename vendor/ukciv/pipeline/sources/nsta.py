"""North Sea oil and gas: the North Sea Transition Authority's offshore fields and their 2025 production.

* `nsta_fields`: two queries to the NSTA's open data services (ArcGIS FeatureServer):
  - "Offshore hydrocarbon fields (WGS84)": one polygon per field, with type, status, operator and first production
    date. Only the attributes and each polygon's centroid are fetched.
  - "UKCS hydrocarbon field production reports (PPRS points)": monthly production returns. The query sums 2025's
    months per field on the server: oil, condensate, associated gas and dry gas, each by mass (tonnes), so the four add
    up without an oil-equivalent conversion.
  Production is reported for parts of some fields ("CLAIR-RIDGE [Part of CLAIR]", "LEMAN [SHELL][pt. of LEMAN]");
  `field_key` folds them into the field. Where the polygon layer splits a field the returns treat as one (Ravenspurn
  North and South), the field sits at the mean of its parts' centroids. Onshore fields are left out.

Not OGL: the NSTA User Agreement allows non-commercial use only, and requires its attribution statement
(ATTRIBUTION below) wherever the data is used.
"""

from __future__ import annotations

import json
import re
import string
import urllib.parse
from collections import defaultdict

from ..core.source import Source, SourceInfo

YEAR = 2025
ATTRIBUTION = "Contains information provided by the North Sea Transition Authority and/or other third parties."
_ARCGIS = "https://services-eu1.arcgis.com/OZMfUznmLTnWccBc/arcgis/rest/services"
FIELDS_SERVICE = f"{_ARCGIS}/Offshore_hydrocarbon_fields_(WGS84)/FeatureServer/0/query"
PPRS_SERVICE = f"{_ARCGIS}/UKCS_hydrocarbon_field_production_reports_PPRS_points_(WGS84)/FeatureServer/0/query"
FIELDS_FILE = "nsta_offshore_fields.json"
PPRS_FILE = f"nsta_pprs_{YEAR}_by_field.json"
MASS = {"oil_t": "OILPRODMAS", "cond_t": "GCONDMASS", "agas_t": "AGASPRODMA", "dgas_t": "DGASPRODMA"}

# The operators of producing fields as their companies write them; anything else is title-cased.
OPERATOR_NAME = {
    "ANASURIA OPERATING COMPANY LIMITED": "Anasuria Operating Company", "APACHE CORPORATION": "Apache",
    "BP EXPLORATION": "BP", "BRIDGE PETROLEUM GROUP": "Bridge Petroleum", "CENTRICA STORAGE HOLDINGS": "Centrica Storage",
    "CNOOC INTERNATIONAL": "CNOOC International", "CNR INTERNATIONAL": "CNR International",
    "CONOCOPHILLIPS": "ConocoPhillips", "DANA PETROLEUM LIMITED": "Dana Petroleum", "ENQUEST PLC": "EnQuest",
    "EQUINOR ASA": "Equinor", "HARBOUR ENERGY PLC": "Harbour Energy", "INEOS INDUSTRIES": "INEOS",
    "NEO NEXT+ ENERGY": "NEO NEXT+ Energy", "PERENCO OIL & GAS": "Perenco", "SHELL PLC": "Shell",
    "TAQA EUROPA B.V.": "TAQA",
}
FIELD_TYPE = {"OIL": "Oil field", "GAS": "Gas field", "COND": "Gas condensate field"}

_PART = re.compile(r"\[\s*(?:part|pt\.?)\s*of\s*([^\]]+?)\s*\]", re.I)
_TAG = re.compile(r"\s*[\[(][^\])]*[\])]")


def field_key(pprs_name: str) -> str:
    """The field a production return belongs to: 'CLAIR-RIDGE [Part of CLAIR]' -> 'CLAIR', 'DONAN [MAERSK]' -> 'DONAN'."""
    m = _PART.search(pprs_name)
    return (m.group(1) if m else _TAG.sub("", pprs_name)).strip().upper()


def operator_name(raw: str | None) -> str | None:
    raw = (raw or "").strip()
    return OPERATOR_NAME.get(raw, string.capwords(raw)) if raw else None


def field_name(key: str) -> str:
    """'PENGUIN EAST' -> 'Penguin East', 'MARNOCK-SKUA' -> 'Marnock-Skua', 'COLUMBA B/D' -> 'Columba B/D'."""
    return re.sub(r"[A-Za-z]+", lambda m: m.group().capitalize(), key)


def _query(service: str, params: dict) -> str:
    return service + "?" + urllib.parse.urlencode({**params, "f": "json"})


FIELDS_URL = _query(FIELDS_SERVICE, {
    "where": "1=1", "outFields": "FIELDNAME,NAME_SHORT,FIELDTYPE,STATUS,CURR_OPER,PROD_DATE",
    "returnGeometry": "false", "returnCentroid": "true", "outSR": "4326", "orderByFields": "FIELDNAME"})
PPRS_URL = _query(PPRS_SERVICE, {
    "where": f"PERIODYR='{YEAR}'", "groupByFieldsForStatistics": "FIELDNAME,LOCATION",
    "outStatistics": json.dumps([{"statisticType": "sum", "onStatisticField": f, "outStatisticFieldName": o}
                                 for o, f in MASS.items()]
                                + [{"statisticType": "count", "onStatisticField": "OBJECTID",
                                    "outStatisticFieldName": "returns"}], separators=(",", ":")),
    "orderByFields": "FIELDNAME"})


def _features(doc: dict, what: str) -> list[dict]:
    if "error" in doc:
        raise RuntimeError(f"nsta_fields: {what}: {doc['error']}")
    if doc.get("exceededTransferLimit"):
        raise RuntimeError(f"nsta_fields: {what}: more rows than one page")
    return doc.get("features", [])


def join_fields(field_doc: dict, pprs_doc: dict) -> dict:
    polys = {}
    for f in _features(field_doc, "fields"):
        a, c = f["attributes"], f.get("centroid") or {}
        polys[a["FIELDNAME"].strip().upper()] = {**a, "lon": c.get("x"), "lat": c.get("y")}
    prod: dict[str, dict] = defaultdict(lambda: {k: 0.0 for k in MASS} | {"returns": 0})
    onshore = 0.0
    for f in _features(pprs_doc, "production"):
        a = f["attributes"]
        mass = sum(a.get(k) or 0 for k in MASS)
        if a.get("LOCATION") != "Offshore":
            onshore += mass
            continue
        p = prod[field_key(a["FIELDNAME"])]
        for k in MASS:
            p[k] += a.get(k) or 0
        p["returns"] += a.get("returns") or 0

    fields = []
    for key, p in prod.items():
        total = sum(p[k] for k in MASS)
        if total <= 0:
            continue
        parts = [polys[key]] if key in polys else [v for k, v in polys.items()
                                                    if k.startswith(key + " ") or k.startswith(key + "(")]
        parts = [q for q in parts if q["lon"] is not None]
        main = parts[0] if parts else {}
        since = sorted(int(m.group()) for q in parts if (m := re.match(r"\d{4}", (q.get("PROD_DATE") or "").strip())))
        statuses = sorted({q["STATUS"] for q in parts if q.get("STATUS")})
        fields.append({
            "key": key, "name": field_name(key), "type": main.get("FIELDTYPE"),
            "status": "PRODUCING" if "PRODUCING" in statuses else (statuses[0] if statuses else None),
            "operator": operator_name(next((q["CURR_OPER"] for q in parts if q.get("CURR_OPER")), None)),
            "since": since[0] if since else None,
            "oil_t": round(p["oil_t"] + p["cond_t"]), "gas_t": round(p["agas_t"] + p["dgas_t"]), "total_t": round(total),
            "lon": round(sum(q["lon"] for q in parts) / len(parts), 5) if parts else None,
            "lat": round(sum(q["lat"] for q in parts) / len(parts), 5) if parts else None,
            "parts": len(parts),
        })
    fields.sort(key=lambda f: -f["total_t"])
    for i, f in enumerate(fields, 1):
        f["rank"] = i
    return {"fields": fields, "offshore_t": sum(f["total_t"] for f in fields), "onshore_t": round(onshore),
            "polygons": len(polys)}


class NstaFields(Source):
    info = SourceInfo(
        id="nsta_fields",
        title=f"Offshore oil and gas fields and their {YEAR} production (PPRS)",
        publisher="North Sea Transition Authority",
        homepage="https://opendata-nstauthority.hub.arcgis.com/",
        license=f"NSTA User Agreement: free to use non-commercially, with the attribution statement \"{ATTRIBUTION}\" "
        "(not OGL)",
        description=f"Each offshore oil and gas field's centre, type, status and operator, and its {YEAR} production "
        "of oil, condensate and gas by mass, summed from the operators' monthly Petroleum Production Reporting "
        f"System returns. {ATTRIBUTION}",
        used_for=["Oil and gas fields on the map", "Energy & Resources advisor"],
    )

    def fetch(self, force=False):
        self.download(FIELDS_URL, FIELDS_FILE, force=force)
        self.download(PPRS_URL, PPRS_FILE, force=force)

    def process(self):
        out = join_fields(json.loads((self.raw_dir / FIELDS_FILE).read_text()),
                          json.loads((self.raw_dir / PPRS_FILE).read_text()))
        unplaced = [f["name"] for f in out["fields"] if f["lon"] is None]
        print(f"    {out['polygons']} field polygons; {len(out['fields'])} offshore fields produced "
              f"{out['offshore_t'] / 1e6:.1f} Mt of oil and gas in {YEAR} (onshore {out['onshore_t'] / 1e6:.2f} Mt, "
              f"left out); no position: {', '.join(unplaced) or 'none'}")
        return {"vintage": f"NSTA field production (PPRS) {YEAR}", "year": YEAR, "attribution": ATTRIBUTION,
                "_files": [FIELDS_FILE, PPRS_FILE], **out}

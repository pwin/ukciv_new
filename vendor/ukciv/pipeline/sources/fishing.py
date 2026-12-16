"""Fish landed at UK ports: the Marine Management Organisation's UK Sea Fisheries Statistics 2025.

* `mmo_landings`: Section 2 (Landings), Table 2.13, "Landings into UK ports by UK vessels", by port, 2021 to 2025: the
  quantity (thousand tonnes) and value (£ million) of all species, and of demersal fish, pelagic fish and shellfish.
  The table lists 50 ports plus "Others"; the two Isle of Man ports (footnote "(a)") are dropped. Columns are found
  from the table's own headings (measure row, year row, species-group row), so a column added later moves nothing.

Positions are hand-placed at each port's town (Wikidata coordinates, CC0) in PORT_PLACES; a port without one is kept
with no position, and the resources builder fails if such a port passes its threshold.

The series are official statistics but no longer accredited: the designation was suspended on 3 December 2024 and
cancelled on 27 October 2026 while the MMO improves its methods (MMO notice of 27 October 2026).
"""

from __future__ import annotations

import re

from ._resource_util import num, ods_rows
from ..core.source import Source, SourceInfo

YEAR = 2025
LANDINGS_URL = "https://assets.publishing.service.gov.uk/media/6ae1c6a09bca21f1c5036e4f/Section_2_Landings_2025.ods"
LANDINGS_FILE = "Section_2_Landings_2025.ods"
SHEET = "Table_2_13"
TOTAL_LABEL = "Total All Ports"
OTHERS_LABEL = "Others"
GROUPS = {"all species": "all", "demersal": "demersal", "pelagic": "pelagic", "shellfish": "shellfish"}

# (lon, lat) of each port's town, from Wikidata (CC0). "Scalloway and Isles" is placed at Scalloway.
PORT_PLACES = {
    "Peterhead": (-1.7832, 57.5091),
    "Lerwick": (-1.14861, 60.15417),
    "Newlyn": (-5.55239, 50.10065),
    "Brixham": (-3.5205, 50.3849),
    "Fraserburgh": (-2.005, 57.693),
    "Scrabster": (-3.5525, 58.60972),
    "Shoreham-by-Sea": (-0.2682, 50.8329),
    "Ullapool": (-5.16139, 57.89729),
    "Hull": (-0.3325, 53.74444),
    "Lochinver": (-5.25, 58.15),
    "Kinlochbervie": (-5.05, 58.46667),
    "Ardglass": (-5.601, 54.253),
    "Kilkeel": (-5.992, 54.059),
    "Scalloway and Isles": (-1.275, 60.137),
    "Bridlington": (-0.2004, 54.088),
    "Belfast": (-5.93, 54.59667),
    "Grimsby": (-0.08, 53.5675),
    "Portavogie": (-5.444, 54.462),
    "Plymouth": (-4.14222, 50.37139),
    "Mallaig": (-5.8293, 57.0045),
    "Aberdeen": (-2.1, 57.15),
    "Pittenweem": (-2.72861, 56.21306),
    "Cullivoe": (-1.007, 60.705),
}


def col_index(letter: str) -> int:
    """'A' -> 0, 'Z' -> 25, 'AA' -> 26."""
    n = 0
    for ch in letter:
        n = n * 26 + ord(ch) - 64
    return n - 1


def _layout(rows: list[dict[str, str]]) -> tuple[int, dict[tuple[str, str, int], str]]:
    """Find the measure row ("Quantity ..." / "Value ...") and the year row under it; return the index of the first
    data row and {(group, measure, year): column letter}, the group coming from the species-group row below."""
    for i, r in enumerate(rows):
        if any(v.startswith("Quantity") for v in r.values()) and any(v.startswith("Value") for v in r.values()):
            break
    else:
        raise RuntimeError(f"mmo_landings: no measure row in {SHEET}")
    measures = sorted((col_index(c), "tonnes" if v.startswith("Quantity") else "value") for c, v in rows[i].items())
    years = rows[i + 1]
    groups = []
    for j in range(i + 2, min(i + 5, len(rows))):
        for c, v in rows[j].items():
            key = re.sub(r"^\(\w\)\s*", "", v).strip().lower()
            if key in GROUPS:
                groups.append((col_index(c), GROUPS[key]))
        if groups:
            first_data = j + 1
            break
    else:
        raise RuntimeError(f"mmo_landings: no species-group row in {SHEET}")
    groups.sort()
    cols = {}
    for c, y in years.items():
        if not re.fullmatch(r"\d{4}", y):
            continue
        k = col_index(c)
        measure = [m for start, m in measures if start <= k]
        group = [g for start, g in groups if start <= k]
        if measure and group:
            cols[(group[-1], measure[-1], int(y))] = c
    for g in GROUPS.values():
        for m in ("tonnes", "value"):
            if (g, m, YEAR) not in cols:
                raise RuntimeError(f"mmo_landings: no {g} {m} column for {YEAR} in {SHEET}")
    return first_data, cols


def parse_landings(rows: list[dict[str, str]]) -> dict:
    first, cols = _layout(rows)

    def get(r, group, measure, year=YEAR):
        c = cols.get((group, measure, year))
        v = num(r.get(c)) if c else None
        return 0.0 if v is None and c and r.get(c) == "-" else v

    # Footnote markers ("(a) Ports in Isle of Man ...") of the ports outside the UK.
    foreign = {m.group(1) for r in rows for v in r.values() if "Isle of Man" in v and (m := re.match(r"^(\(\w\))\s", v))}
    ports, others, total, dropped = [], None, None, []
    for r in rows[first:]:
        label = r.get("C") or r.get("B")
        if not label:
            continue
        if TOTAL_LABEL in r.values():
            total = r
            break
        if label == OTHERS_LABEL:
            others = r
            continue
        if r.get("B") in foreign:
            dropped.append(label)
            continue
        if get(r, "all", "value") is None:
            continue
        t, v = get(r, "all", "tonnes"), get(r, "all", "value")
        tp, vp = get(r, "all", "tonnes", YEAR - 1), get(r, "all", "value", YEAR - 1)
        place = PORT_PLACES.get(label)
        ports.append({
            "name": label,
            "tonnes": round(t * 1000), "tonnes_prev": round(tp * 1000) if tp is not None else None,
            "value": round(v * 1e6), "value_prev": round(vp * 1e6) if vp is not None else None,
            "by_group": {g: round((get(r, g, "value") or 0) * 1e6) for g in ("demersal", "pelagic", "shellfish")},
            "lon": place[0] if place else None, "lat": place[1] if place else None,
        })
    if total is None or others is None:
        raise RuntimeError(f"mmo_landings: no {TOTAL_LABEL!r} or {OTHERS_LABEL!r} row in {SHEET}")
    named = sum(p["value"] for p in ports) / 1e6 + get(others, "all", "value")
    # The total covers every port in the table, the Isle of Man's included.
    iom = sum(get(r, "all", "value") or 0 for r in rows[first:] if r.get("B") in foreign)
    if abs(named + iom - get(total, "all", "value")) > 0.05:
        raise RuntimeError(f"mmo_landings: ports add to £{named + iom:.1f}m, the table's total is "
                           f"£{get(total, 'all', 'value'):.1f}m")
    ports.sort(key=lambda p: -p["value"])
    for i, p in enumerate(ports, 1):
        p["rank"] = i
    return {"ports": ports, "dropped": dropped,
            "others": {"tonnes": round(get(others, "all", "tonnes") * 1000), "value": round(get(others, "all", "value") * 1e6)},
            "total": {"tonnes": round(get(total, "all", "tonnes") * 1000), "value": round(get(total, "all", "value") * 1e6)}}


class MmoLandings(Source):
    info = SourceInfo(
        id="mmo_landings",
        title=f"UK Sea Fisheries Statistics {YEAR}, Section 2: landings into UK ports by UK vessels (Table 2.13)",
        publisher="Marine Management Organisation",
        homepage="https://www.gov.uk/government/statistics/uk-sea-fisheries-annual-statistics-report-2025",
        license="Open Government Licence v3.0",
        description=f"The quantity and value of fish and shellfish landed by UK vessels at each UK port, {YEAR - 4} to "
        f"{YEAR}, split into demersal fish, pelagic fish and shellfish. Landings by foreign vessels are not included. "
        "Official statistics, no longer accredited: the designation was suspended in December 2024 and cancelled "
        "in October 2026 while the MMO improves its methods.",
        used_for=["Fishing ports on the map", "Energy & Resources advisor"],
    )

    def fetch(self, force=False):
        self.download(LANDINGS_URL, LANDINGS_FILE, force=force, expect_binary=True)

    def process(self):
        out = parse_landings(list(ods_rows(self.raw_dir / LANDINGS_FILE, SHEET)))
        placed = sum(p["lon"] is not None for p in out["ports"])
        print(f"    {len(out['ports'])} UK ports ({placed} placed), £{out['total']['value'] / 1e6:,.1f}m and "
              f"{out['total']['tonnes'] / 1000:,.1f} thousand tonnes landed in {YEAR}; dropped {', '.join(out['dropped'])}")
        return {"vintage": f"MMO UK Sea Fisheries Statistics {YEAR}", "year": YEAR, "_files": [LANDINGS_FILE], **out}

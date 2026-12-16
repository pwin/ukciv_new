"""The latest graph (revised_proposal.md, section 7.5), computed from the store with SPARQL.

For each observation key (the series-level cube plus its key dimensions) the latest graph holds the
observation from the newest release whose current version has that key. So for each series-level cube, the
releases' current versions are taken newest first, and each contributes the observations whose keys no newer
one has. That reduces to "the latest release" for a restating series, "the union of the releases" for an
adding one, and "the newer release for shared periods" for an overlapping one, without treating them
differently.

Each series-level cube `<kind>` gets an observation set `<kind>/latest`. For reference series, the current
version of the newest release is included in whole, and so is the taxonomy. Observations keep their IRIs,
which say which version they came from.

The graph is computed with CONSTRUCT queries (one per cube), written to an
N-Quads file and bulk-loaded: an ordinary update commits at most about 400,000 quads, and the latest graph is
well over a million.
"""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from . import config
from .graph import prefix_block

LATEST = config.LATEST_GRAPH
TAXONOMY = config.NS["ukg"] + "taxonomy"
OBSERVATION = "https://cube.link/observation"


def _rows(store, query: str) -> list[dict]:
    return [r.to_dict() for r in store.query(prefix_block() + query)]


def current_versions(store) -> list[dict]:
    """Every release's current version, with its series, behaviour and position in the series (0 = first),
    newest first within each series."""
    return _rows(store, f"""
        SELECT ?series ?behaviour ?release ?version (COUNT(?earlier) AS ?position)
        WHERE {{
          GRAPH <{config.CATALOGUE_GRAPH}> {{
            ?series a dcat:DatasetSeries ; ukv:seriesBehaviour ?behaviour .
            ?release dcat:inSeries ?series ; dcat:hasCurrentVersion ?version .
            OPTIONAL {{ ?release dcat:prev+ ?earlier }}
          }}
        }}
        GROUP BY ?series ?behaviour ?release ?version
        ORDER BY ?series DESC(?position)""")


def cubes_of(store, version: str) -> dict[str, tuple[str, list[str]]]:
    """A version's cubes: cube IRI -> (series-level cube, key dimensions from its shape)."""
    rows = _rows(store, f"""
        SELECT ?cube ?kind ?dim
        WHERE {{
          GRAPH <{config.CATALOGUE_GRAPH}> {{ <{version}> dct:hasPart ?cube . ?cube dct:isVersionOf ?kind }}
          GRAPH <{version}> {{
            ?cube cube:observationConstraint/sh:property ?p .
            ?p a cube:KeyDimension ; sh:path ?dim .
          }}
        }} ORDER BY ?cube ?dim""")
    out: dict[str, tuple[str, list[str]]] = {}
    for r in rows:
        out.setdefault(r["cube"], (r["kind"], []))[1].append(r["dim"])
    return out


def _graph_lines(store, graph: str):
    for t in store.query(f"CONSTRUCT {{ ?s ?p ?o }} WHERE {{ GRAPH <{graph}> {{ ?s ?p ?o }} }}"):
        yield f"{t} <{LATEST}> .\n"


def plan(store) -> tuple[list[str], dict[str, list[tuple[str, str, list[str]]]]]:
    """Reference graphs to include, and for each series-level cube its (version, cube, dims), newest first."""
    reference: list[str] = []
    seen_series: set[str] = set()
    kinds: dict[str, list[tuple[str, str, list[str]]]] = defaultdict(list)
    for row in current_versions(store):
        if row["behaviour"].endswith("behaviour-vintage"):
            if row["series"] not in seen_series:
                reference.append(row["version"])
                seen_series.add(row["series"])
            continue
        for cube, (kind, dims) in cubes_of(store, row["version"]).items():
            kinds[kind].append((row["version"], cube, dims))
    return reference, kinds


def write_nquads(store, path: Path) -> dict[str, int]:
    """Compute the latest graph into an N-Quads file; returns how many observations each series-level cube got."""
    reference, kinds = plan(store)
    counts: dict[str, int] = {}
    with open(path, "w", encoding="utf-8", newline="\n") as out:
        for graph in [TAXONOMY, *reference]:
            out.writelines(_graph_lines(store, graph))
        for kind, versions in kinds.items():
            latest_set = f"{kind}/latest"
            out.write(f"<{kind}> <https://cube.link/observationSet> <{latest_set}> <{LATEST}> .\n")
            out.write(f"<{latest_set}> <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> "
                      f"<https://cube.link/ObservationSet> <{LATEST}> .\n")
            members: set[str] = set()   # distinct: HOLOS 0.35's CONSTRUCT can repeat a triple
            for i, (version, cube, dims) in enumerate(versions):
                for t in store.query(prefix_block() + _construct(version, cube, dims, versions[:i], latest_set)):
                    out.write(f"{t} <{LATEST}> .\n")
                    if f"> <{OBSERVATION}> <" in t:
                        members.add(t)
            counts[kind] = len(members)
    return counts


def _construct(version: str, cube: str, dims: list[str], newer: list, latest_set: str) -> str:
    """The cube's observations whose keys no newer version of the same series-level cube has.

    One query per cube: in HOLOS 0.35 a query inside GRAPH has a fixed cost that grows with the graph, so
    batching a large version graph by period costs far more than one query."""
    pattern = " ; ".join(f"<{d}> ?d{i}" for i, d in enumerate(dims))
    minus = ""
    if newer:
        values = " ".join(f"(<{v}> <{c}/observations>)" for v, c, _ in newer)
        minus = f"MINUS {{ VALUES (?g ?set) {{ {values} }} GRAPH ?g {{ ?set cube:observation ?x . ?x {pattern} }} }}"
    return f"""
        CONSTRUCT {{ <{latest_set}> cube:observation ?obs . ?obs ?p ?o }}
        WHERE {{
          GRAPH <{version}> {{ <{cube}/observations> cube:observation ?obs . ?obs {pattern} . ?obs ?p ?o }}
          {minus}
        }}"""


def rebuild(store, workdir: Path) -> dict[str, int]:
    """Replace the latest graph in `store`. Meant for a store being built: dropping a large existing latest
    graph would itself exceed one commit."""
    store.update(f"DROP SILENT GRAPH <{LATEST}>")
    path = workdir / "latest.nq"
    counts = write_nquads(store, path)
    store.load(str(path), format="nquads", bulk=True)
    path.unlink()
    return counts

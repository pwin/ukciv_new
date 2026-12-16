"""Partition the built store into static files that a browser loads on demand (docs/design/partitions.md).

Every named graph is written as gzipped N-Quads:

* a graph without observations (the ontology, taxonomy, catalogue, manifests and reference editions) as one
  file, `<graph path>.nq.gz`
* a graph with observations as `<graph path>/structure.nq.gz`, everything except the observations, plus one
  file for each cube and period, `<graph path>/<series>/<kind>/<period>.nq.gz` in the latest graph and
  `<graph path>/<kind>/<period>.nq.gz` in a version graph.

A graph's path is its IRI after the data or graph namespace: `versions/ashe/2026/provisional`,
`graphs/latest`. The index, `index.trig`, describes every file as a `ukv:Partition` in the graph
`ukg:partitions`: the graph it holds, its cube and period where it has them, its quad count and size, and two sha256 checksums: of the gzipped file,
and of its content uncompressed (`ukv:contentChecksum`), which a client can check even when a web server has
sent the file with `Content-Encoding: gzip` and the browser has already decompressed it.
Its file IRIs are relative, so a client that loads it with its own URL as the base gets the URLs to fetch,
wherever the files are hosted.

The files are deterministic: lines sorted, blank nodes relabelled from their place in the graph, gzip
without a timestamp. A slice that did not change is byte-identical to the last export, so git stores it once
and a client that cached it by checksum can keep it.
"""

from __future__ import annotations

import gzip
import hashlib
from collections import defaultdict
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import semops_system as so

from . import config

OUT_DIR = config.ROOT / "views" / "public" / "data"
INDEX = "index.trig"
PARTITIONS_GRAPH = config.NS["ukg"] + "partitions"
PERIOD = f"<{config.NS['ukv']}period>"
ID = "http://reference.data.gov.uk/id/"
IANA = "https://www.iana.org/assignments/media-types/"
NQUADS = IANA + "application/n-quads"
GZIP = IANA + "application/gzip"


@dataclass(frozen=True)
class Partition:
    path: str          # relative to the export directory
    graph: str
    cube: str | None
    period: str | None
    quads: int
    size: int
    sha256: str        # of the gzipped file
    content_sha256: str  # of the N-Quads uncompressed


def graph_path(graph: str) -> str:
    for ns, folder in ((config.NS["ukd"], "versions"), (config.NS["ukg"], "graphs")):
        if graph.startswith(ns):
            return f"{folder}/{graph[len(ns):]}"
    raise ValueError(f"no path for graph {graph}")


def period_token(period: str) -> str:
    """`year-2024`, `gregorian-instant-2025-06-30`: the period IRI after /id/, made a file name."""
    iri = period.strip("<>")
    if not iri.startswith(ID):
        raise ValueError(f"not a placetime period: {period}")
    return iri[len(ID):].replace("T00:00:00", "").replace("/", "-").replace(":", "")


def _is_bnode(term: str) -> bool:
    return term.startswith("_:")


def canonical_bnodes(triples: list[tuple[str, str, str]]) -> list[tuple[str, str, str]]:
    """Relabel blank nodes from their content and their parent, so that the same graph gets the same labels
    in every export. HOLOS labels them afresh on each load. Shapes and RDF lists are trees of blank nodes
    under an IRI, which is all this needs to handle; it refuses anything else."""
    children: dict[str, list[tuple[str, str]]] = defaultdict(list)
    parent: dict[str, tuple[str, str]] = {}
    for s, p, o in triples:
        if _is_bnode(s):
            children[s].append((p, o))
        if _is_bnode(o):
            if o in parent:
                raise ValueError(f"blank node {o} has two parents: not a tree")
            parent[o] = (s, p)

    @cache
    def content(b: str) -> str:
        return "\n".join(sorted(f"{p} {content(o) if _is_bnode(o) else o}" for p, o in children[b]))

    @cache
    def label(b: str) -> str:
        s, p = parent.get(b, ("", ""))
        up = label(s) if _is_bnode(s) else s
        return "_:b" + hashlib.sha1(f"{up} {p} {content(b)}".encode()).hexdigest()[:16]

    def term(t: str) -> str:
        return label(t) if _is_bnode(t) else t

    return [(term(s), p, term(o)) for s, p, o in triples]


def _split(line: str) -> tuple[str, str, str]:
    s, p, o = line.split(" ", 2)
    return s, p, o


def slices(graph: str, triples: list[tuple[str, str, str]]) -> dict[tuple[str, str] | None, list[tuple[str, str, str]]]:
    """The graph's triples by (cube, period) of the observation they belong to; None for the rest. A triple
    belongs to an observation if the observation is its subject, or its object (set membership)."""
    period = {s: o for s, p, o in triples if p == PERIOD}
    latest = graph == config.LATEST_GRAPH
    out: dict[tuple[str, str] | None, list] = defaultdict(list)
    for t in triples:
        s, _, o = t
        obs = s if s in period else (o if o in period else None)
        if obs is None:
            out[None].append(t)
            continue
        cube = obs[1:obs.index("/obs/")]                        # <version>/cube/<kind>
        if latest:                                              # the series-level cube
            version, kind = cube.rsplit("/cube/", 1)
            series = version[:version.index("/", len(config.NS["ukd"]))]
            cube = f"{series}/cube/{kind}"
        out[(cube, period[obs].strip("<>"))].append(t)
    return out


def _slice_path(graph: str, cube: str, period: str) -> str:
    kind = cube.rsplit("/cube/", 1)[1]
    if graph == config.LATEST_GRAPH:
        series = cube[len(config.NS["ukd"]):].split("/", 1)[0]
        return f"{graph_path(graph)}/{series}/{kind}/{period_token(period)}.nq.gz"
    return f"{graph_path(graph)}/{kind}/{period_token(period)}.nq.gz"


def _write(out_dir: Path, path: str, graph: str, triples, cube=None, period=None) -> Partition:
    lines = sorted({f"{s} {p} {o} <{graph}> .\n" for s, p, o in triples})
    content = "".join(lines).encode("utf-8")
    data = gzip.compress(content, compresslevel=9, mtime=0)
    target = out_dir / path
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists() or target.read_bytes() != data:
        target.write_bytes(data)
    return Partition(path, graph, cube, period, len(lines), len(data), hashlib.sha256(data).hexdigest(),
                     hashlib.sha256(content).hexdigest())


def index_trig(parts: list[Partition]) -> str:
    """The index, with file IRIs relative to its own URL."""
    pre = config.PREFIXES
    head = "".join(f"@prefix {k}: <{pre[k]}> ." + "\n" for k in ("cube", "dcat", "dct", "spdx", "ukg", "ukv", "xsd"))
    body = [f"ukg:partitions {{",
            f"  <> a dcat:Catalog ;",
            f'    dct:title "ukciv knowledge graph, partitioned for loading on demand"@en ;',
            f"    dct:isPartOf <{config.NS['ukd']}catalogue> ;",
            f"    dct:license <https://creativecommons.org/licenses/by/4.0/> ;",
            "    dcat:distribution " + ", ".join(f"<{p.path}>" for p in parts) + " .",
            ]
    for p in parts:
        body.append(f"  <{p.path}> a ukv:Partition ;")
        body.append(f"    ukv:partitionGraph <{p.graph}> ;")
        if p.cube:
            body.append(f"    ukv:partitionCube <{p.cube}> ;")
            body.append(f"    ukv:partitionPeriod <{p.period}> ;")
        body.append(f"    ukv:quadCount {p.quads} ;")
        body.append(f'    dcat:byteSize "{p.size}"^^xsd:nonNegativeInteger ;')
        body.append(f"    dcat:mediaType <{NQUADS}> ;")
        body.append(f"    dcat:compressFormat <{GZIP}> ;")
        body.append(f"    spdx:checksum <{p.path}#sha256> ;")
        body.append(f"    ukv:contentChecksum <{p.path}#content-sha256> .")
        for frag, value in (("sha256", p.sha256), ("content-sha256", p.content_sha256)):
            body.append(f"  <{p.path}#{frag}> a spdx:Checksum ;")
            body.append("    spdx:algorithm spdx:checksumAlgorithm_sha256 ;")
            body.append(f'    spdx:checksumValue "{value}"^^xsd:hexBinary .')
    body.append("}")
    return head + "\n" + "\n".join(body) + "\n"


def export(store_dir: Path = config.STORE_DIR, out_dir: Path = OUT_DIR) -> list[Partition]:
    """Write every graph of the store to `out_dir` as partitions, and the index. Files from an earlier export
    that this one doesn't write are removed."""
    store = so.holos.Store(str(store_dir))
    parts: list[Partition] = []
    try:
        for graph in sorted(str(g).strip("<>") for g in store.named_graphs()):
            triples = canonical_bnodes([_split(t) for t in store.query(
                f"CONSTRUCT {{ ?s ?p ?o }} WHERE {{ GRAPH <{graph}> {{ ?s ?p ?o }} }}")])
            by_slice = slices(graph, triples)
            rest = by_slice.pop(None, [])
            if not by_slice:
                parts.append(_write(out_dir, graph_path(graph) + ".nq.gz", graph, rest))
                continue
            parts.append(_write(out_dir, graph_path(graph) + "/structure.nq.gz", graph, rest))
            for (cube, period), ts in sorted(by_slice.items()):
                parts.append(_write(out_dir, _slice_path(graph, cube, period), graph, ts, cube, period))
    finally:
        store.close()
    (out_dir / INDEX).write_text(index_trig(parts), encoding="utf-8", newline="\n")
    keep = {out_dir / p.path for p in parts} | {out_dir / INDEX}
    for f in sorted(out_dir.rglob("*"), reverse=True):
        if f.is_file() and f not in keep:
            f.unlink()
        elif f.is_dir() and not any(f.iterdir()):
            f.rmdir()
    return parts

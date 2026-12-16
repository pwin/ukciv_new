"""Build the store from scratch: every pinned version of every series, the catalogue, the latest graph and the
pinned consolidations, validating each part before it goes in.

Named graphs (graph IRI = version IRI for every version, revised_proposal.md section 7.3):

* `ukg:ontology`, `ukg:taxonomy`: the extension ontology and the code lists
* one graph per version, reference and statistical
* `ukg:catalogue`: DCAT and PROV
* `ukg:manifests`: the consolidation manifests in `manifests/`
* `ukg:latest`: the current reference layer, the latest observations and the taxonomy
* `ukg:derived`: figures derived from the latest ones by the site's methods, with their provenance
  (`derive.py`).

A consolidation is not copied into a graph of its own: its imports are version IRIs, which are graph IRIs, so
`query_consolidation` passes them to HOLOS as the query's default graph.

The store is written to `build/store.new` and replaces `build/store` only when everything has passed.
"""

from __future__ import annotations

import shutil
import time
from datetime import datetime, timezone
from pathlib import Path

import semops_system as so

from . import catalogue, config, derive, latest, rdf, releases, sources, validate
from .graph import prefix_block

ONTOLOGY_DIR = config.ROOT / "ontology"
MANIFESTS_DIR = config.ROOT / "manifests"
ONTOLOGY_GRAPH = config.NS["ukg"] + "ontology"
TAXONOMY_GRAPH = config.NS["ukg"] + "taxonomy"
MANIFESTS_GRAPH = config.NS["ukg"] + "manifests"


def _log(msg: str) -> None:
    print(msg, flush=True)


def _turtle_to_ntriples(text: str) -> str:
    st = so.holos.Store()
    st.load_text(text, format="turtle")
    return "".join(t + " .\n" for t in st.query("CONSTRUCT { ?s ?p ?o } WHERE { ?s ?p ?o }"))


def _quads(ntriples: str, graph: str) -> str:
    suffix = f" <{graph}> .\n"
    return "".join(line[:-2] + suffix for line in ntriples.splitlines() if line)


def ontology_nt() -> str:
    return "".join(_turtle_to_ntriples(p.read_text(encoding="utf-8")) for p in sorted(ONTOLOGY_DIR.glob("*.ttl")))


def manifests_text() -> str:
    return "".join(_turtle_to_ntriples(p.read_text(encoding="utf-8")) for p in sorted(MANIFESTS_DIR.glob("*.ttl")))


def check_manifests(manifests_nt: str, catalogue_nt: str) -> list[str]:
    return validate.check(validate.SHAPES_DIR / "manifest.ttl", manifests_nt + catalogue_nt, "consolidation manifests")


def build(store_dir: Path = config.STORE_DIR) -> dict:
    started = datetime.now(timezone.utc).replace(microsecond=0)
    build_iri = config.NS["ukd"] + "build/" + started.strftime("%Y%m%dT%H%M%SZ")
    all_series = sorted(sources.all_series(), key=lambda s: s.kind != "reference")   # reference first
    known_areas: set[str] = set()
    graphs: list[tuple[str, str]] = []          # (graph IRI, N-Triples)
    built: list[catalogue.BuiltSeries] = []
    notes: list[str] = []

    for s in all_series:
        t0 = time.perf_counter()
        fetched = releases.fetch_series(s)
        bvs = []
        reference_nt = []
        skipped: set[str] = set()
        for v, files in fetched.items():
            vi = s.version_iri(v)
            mapped = s.map(v, {f.spec.name: f.path for f in files}, known_areas)
            if s.kind == "reference":
                known_areas |= mapped.areas
                text = mapped.graph.text()
                reference_nt.append(text)
            else:
                g = rdf.Graph(vi)
                for c in mapped.cubes:
                    notes += validate.check(c.shapes_text(), c.observations_text(), f"{c.iri} against its shape",
                                            shapes_text=True)
                    c.write_structure(g)
                    c.write_observations(g)
                text = g.text()
            skipped |= mapped.skipped
            graphs.append((vi, text))
            bvs.append(catalogue.BuiltVersion(v, files, mapped.cubes))
        if reference_nt:
            # With the ontology, so that sh:class sees ukv:GssCode as a gist:ID (rdfs:subClassOf in the data).
            notes += validate.check(validate.SHAPES_DIR / "reference.ttl", ontology_nt() + "".join(reference_nt),
                                    f"{s.id} areas")
        built.append(catalogue.BuiltSeries(s, bvs))
        if skipped:
            notes.append(f"NOTE {s.id}: figures for {len(skipped)} area(s) outside the reference layer not loaded: "
                         f"{', '.join(sorted(skipped)[:6])}{' ...' if len(skipped) > 6 else ''}")
        n_obs = sum(len(c.observations) for bv in bvs for c in bv.cubes)
        _log(f"  {s.id}: {len(bvs)} version(s), {n_obs:,} observations ({time.perf_counter() - t0:.1f}s)")

    cat = rdf.Graph(config.CATALOGUE_GRAPH)
    catalogue.write(cat, built, build_iri, started, datetime.now(timezone.utc).replace(microsecond=0))
    catalogue_nt = cat.text()
    notes += validate.check(validate.SHAPES_DIR / "catalogue.ttl", catalogue_nt, "catalogue")
    manifests_nt = manifests_text()
    notes += check_manifests(manifests_nt, catalogue_nt)

    t0 = time.perf_counter()
    new_dir = store_dir.with_name(store_dir.name + ".new")
    shutil.rmtree(new_dir, ignore_errors=True)
    new_dir.parent.mkdir(parents=True, exist_ok=True)
    store = so.holos.Store(str(new_dir))
    try:
        store.load(str(ONTOLOGY_DIR / "ukciv.ttl"), graph=ONTOLOGY_GRAPH)
        store.load(str(ONTOLOGY_DIR / "ukciv-taxonomy.ttl"), graph=TAXONOMY_GRAPH)
        # One N-Quads file on the bulk path: much faster than a commit per graph, and a failed load is
        # simply discarded with build/store.new.
        load_file = new_dir.with_name("load.nq")
        with open(load_file, "w", encoding="utf-8", newline="\n") as out:
            for iri, text in graphs + [(config.CATALOGUE_GRAPH, catalogue_nt), (MANIFESTS_GRAPH, manifests_nt)]:
                out.write(_quads(text, iri))
        store.load(str(load_file), format="nquads", bulk=True)
        load_file.unlink()
        _log(f"  loaded {len(graphs)} version graphs, the catalogue and the manifests "
             f"({time.perf_counter() - t0:.1f}s)")

        t0 = time.perf_counter()
        counts = latest.rebuild(store, new_dir.parent)
        _log(f"  latest graph: " + ", ".join(f"{k.rsplit('/', 1)[-1]} {n:,}" for k, n in counts.items())
             + f" ({time.perf_counter() - t0:.1f}s)")

        t0 = time.perf_counter()
        derived_nt, derived_notes, derived_counts = derive.derive(store, build_iri)
        notes += derived_notes
        store.load_text(derived_nt, format="ntriples", graph=derive.DERIVED_GRAPH)
        _log(f"  derived: " + ", ".join(f"{k} {n:,}" for k, n in derived_counts.items())
             + f" ({time.perf_counter() - t0:.1f}s)")

        total = len(store)
    finally:
        store.close()

    shutil.rmtree(store_dir, ignore_errors=True)
    new_dir.replace(store_dir)
    for line in notes:
        _log(f"  {line}")
    return {"quads": total, "graphs": len(graphs) + 6, "notes": notes}


def consolidations(store) -> dict[str, list[str]]:
    """Each consolidation's version IRI and the graphs it imports, from the manifests graph."""
    out: dict[str, list[str]] = {}
    for r in store.query(prefix_block() + f"""
            SELECT ?graph ?import WHERE {{
              GRAPH <{MANIFESTS_GRAPH}> {{ ?c a ukv:Consolidation ; owl:versionIRI ?graph ; owl:imports ?import }}
            }} ORDER BY ?graph ?import"""):
        row = r.to_dict()
        out.setdefault(row["graph"], []).append(row["import"])
    return out


def query_consolidation(store, version_iri: str, query: str) -> list:
    """Run `query` with a consolidation as its default graph: the union of the version graphs it imports
    (revised_proposal.md, section 7.6). Because graph IRI = version IRI, the imports are the graph list."""
    graphs = consolidations(store)[version_iri]
    return store.query(prefix_block() + query, default_graph=graphs)

"""The partitions in views/public/data (docs/design/partitions.md): deterministic, complete and current."""

from __future__ import annotations

import gzip
import hashlib

import semops_system as so

from ukciv_kg import config, export


def test_blank_nodes_get_the_same_labels_however_the_store_named_them():
    def graph(a: str, b: str, c: str):
        return [("<s>", "<p>", a), (a, "<path>", "<x>"), (a, "<or>", b), (b, "<first>", c), (c, "<dt>", "<int>"),
                ("<s>", "<p>", "_:other"), ("_:other", "<path>", "<y>")]
    first = export.canonical_bnodes(graph("_:a1", "_:a2", "_:a3"))
    second = export.canonical_bnodes(graph("_:zz", "_:yy", "_:xx"))
    assert sorted(first) == sorted(second)
    assert len({t for s, p, o in first for t in (s, o) if t.startswith("_:")}) == 4   # distinct nodes stay distinct


def test_period_tokens_are_file_names():
    assert export.period_token("<http://reference.data.gov.uk/id/year/2024>") == "year-2024"
    assert export.period_token("http://reference.data.gov.uk/id/gregorian-instant/2025-06-30T00:00:00") == \
        "gregorian-instant-2025-06-30"


def test_the_committed_partitions_match_the_store(store):
    """Every graph is there, every quad is counted once, and every file matches the index's checksums. Run
    `ukciv-kg export` after a build that changes anything but the build time."""
    out = export.OUT_DIR
    index = so.holos.Store()
    index.load_text((out / export.INDEX).read_text(encoding="utf-8"), format="trig", base=(out / export.INDEX).as_uri())
    rows = [r.to_dict() for r in index.query(f"""
        PREFIX ukv: <{config.NS['ukv']}> PREFIX spdx: <http://spdx.org/rdf/terms#>
        SELECT ?file ?graph ?quads ?sha ?content WHERE {{ GRAPH <{export.PARTITIONS_GRAPH}> {{
          ?file ukv:partitionGraph ?graph ; ukv:quadCount ?quads ;
                spdx:checksum/spdx:checksumValue ?sha ; ukv:contentChecksum/spdx:checksumValue ?content .
        }} }}""")]
    assert {r["graph"] for r in rows} == {str(g).strip("<>") for g in store.named_graphs()}
    assert sum(int(r["quads"]) for r in rows) == len(store)
    root = out.as_uri() + "/"
    for r in rows:
        data = (out / r["file"][len(root):]).read_bytes()
        assert hashlib.sha256(data).hexdigest() == r["sha"], r["file"]
        assert hashlib.sha256(gzip.decompress(data)).hexdigest() == r["content"], r["file"]

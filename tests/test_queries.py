"""Every acceptance query parses and runs on SemOps HOLOS (on an empty store, so it returns nothing)."""

import re

import pytest
import semops_system as so

from ukciv_kg import graph
from ukciv_kg import config as kg_config

QUERIES = sorted(kg_config.QUERIES_DIR.glob("*.rq"))


@pytest.fixture(scope="module")
def empty_store():
    return so.holos.Store()


@pytest.mark.parametrize("path", QUERIES, ids=[p.stem for p in QUERIES])
def test_query_parses_and_runs(empty_store, path):
    rows = graph.select(empty_store, path.read_text(encoding="utf-8"))
    assert isinstance(rows, list)


# --- HOLOS 0.35: aggregates over a join under FROM come back empty (docs/semops-findings.md, item 6) --------

AGGREGATE = re.compile(r"\b(COUNT|SUM|MIN|MAX|AVG|SAMPLE|GROUP_CONCAT)\s*\(|\bGROUP\s+BY\b", re.I)
FROM = re.compile(r"^\s*FROM\s", re.I | re.M)


@pytest.mark.parametrize("path", QUERIES, ids=[p.stem for p in QUERIES])
def test_aggregating_queries_name_their_graph(path):
    """Until HOLOS is fixed, a query that aggregates reads its data with GRAPH, never FROM."""
    text = path.read_text(encoding="utf-8")
    assert not (AGGREGATE.search(text) and FROM.search(text)), f"{path.name} aggregates under FROM"


TINY = """<http://x/o1> <http://x/value> "5"^^<http://www.w3.org/2001/XMLSchema#integer> <http://x/g> .
<http://x/o2> <http://x/value> "7"^^<http://www.w3.org/2001/XMLSchema#integer> <http://x/g> .
<http://x/o1> <http://x/period> <http://x/p1> <http://x/g> .
<http://x/o2> <http://x/period> <http://x/p2> <http://x/g> .
"""


def test_holos_aggregates_correctly_inside_graph():
    st = so.holos.Store()
    st.load_text(TINY, format="nquads")
    rows = st.query("SELECT (SUM(?v) AS ?x) WHERE { GRAPH <http://x/g> { ?o <http://x/period> ?p ; <http://x/value> ?v } }")
    assert [r.to_dict()["x"] for r in rows] == [12]


@pytest.mark.xfail(strict=True, reason="HOLOS 0.35 returns SUM 0 here: when this passes, the bug is fixed and "
                                       "the GRAPH-only rule above can go")
def test_holos_aggregates_correctly_under_from():
    st = so.holos.Store()
    st.load_text(TINY, format="nquads")
    rows = st.query("SELECT (SUM(?v) AS ?x) FROM <http://x/g> WHERE { ?o <http://x/period> ?p ; <http://x/value> ?v }")
    assert [r.to_dict()["x"] for r in rows] == [12]

"""Every acceptance query parses and runs on SemOps HOLOS (on an empty store, so it returns nothing)."""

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


# --- Aggregates over a join under FROM came back empty before SemOps System 0.37.1 -------------------------
# (docs/semops-findings.md, item 6; pwin/SemopsSystem#153). The same query, three ways, gives one answer.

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


def test_holos_aggregates_correctly_under_from():
    st = so.holos.Store()
    st.load_text(TINY, format="nquads")
    rows = st.query("SELECT (SUM(?v) AS ?x) FROM <http://x/g> WHERE { ?o <http://x/period> ?p ; <http://x/value> ?v }")
    assert [r.to_dict()["x"] for r in rows] == [12]


def test_holos_aggregates_correctly_with_a_default_graph_option():
    st = so.holos.Store()
    st.load_text(TINY, format="nquads")
    rows = st.query("SELECT (SUM(?v) AS ?x) WHERE { ?o <http://x/period> ?p ; <http://x/value> ?v }",
                    default_graph=["http://x/g"])
    assert [r.to_dict()["x"] for r in rows] == [12]

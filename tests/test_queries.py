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

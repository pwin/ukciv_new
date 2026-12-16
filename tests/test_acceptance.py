"""The graph must give the answers the site publishes (fixtures in fixtures/site, built by oracle.py)."""

import json

import pytest

from ukciv_kg import acceptance, graph, oracle
from ukciv_kg import config as kg_config

FIXTURES = sorted((kg_config.FIXTURES_DIR / "site").glob("*.json"))


def _param(path):
    fixture = json.loads(path.read_text(encoding="utf-8"))
    return pytest.param(fixture, id=path.stem, marks=pytest.mark.phase(fixture["phase"]))


@pytest.mark.parametrize("fixture", [_param(p) for p in FIXTURES])
def test_answer_matches_site(store, fixture):
    query = (kg_config.QUERIES_DIR / fixture["query"]).read_text(encoding="utf-8")
    problems = acceptance.compare(fixture, graph.select(store, query))
    assert not problems, f"{fixture['question']}:\n  " + "\n  ".join(problems)


@pytest.mark.parametrize("spec", [pytest.param(s, id=s.name) for s in oracle.SPECS if s.pending])
def test_pending_oracle(spec):
    pytest.skip(f"no expected answer yet: {spec.pending}")

"""The acceptance harness works end to end: toy data in HOLOS, a real draft query, the real comparator."""

import json

import semops_system as so

from ukciv_kg import acceptance, graph
from ukciv_kg import config as kg_config

TOY = r"""
INSERT DATA { GRAPH ukg:latest {
  ukd:area\/E06000001 a ukv:LocalAuthorityDistrict ; gist:isIdentifiedBy ukd:id\/E06000001 .
  ukd:id\/E06000001 a ukv:GssCode ; gist:uniqueText "E06000001" .
  ukd:area\/N09000001 a ukv:LocalAuthorityDistrict ; gist:isIdentifiedBy ukd:id\/N09000001 .
  ukd:id\/N09000001 a ukv:GssCode ; gist:uniqueText "N09000001" .

  ukd:obs\/1 a cube:Observation ; ukv:area ukd:area\/E06000001 ; ukv:period year:2026 ;
    ukv:medianGrossAnnualPayFullTime 36528 .
  ukd:obs\/2 a cube:Observation ; ukv:area ukd:area\/N09000001 ; ukv:period year:2026 ;
    ukv:medianGrossAnnualPayFullTime ""^^cube:Undefined .
} }
"""


def _store():
    store = so.holos.Store()
    store.update(graph.prefix_block() + TOY)
    return store


def _rows():
    query = (kg_config.QUERIES_DIR / "district_pay.rq").read_text(encoding="utf-8")
    return graph.select(_store(), query)


def test_toy_graph_answers_like_the_site():
    real = json.loads((kg_config.FIXTURES_DIR / "site" / "housing_district_pay_2026.json").read_text(encoding="utf-8"))
    toy = {**real, "expected": {code: real["expected"][code] for code in ("E06000001", "N09000001")}}
    assert toy["expected"] == {"E06000001": 36528, "N09000001": None}
    assert acceptance.compare(toy, _rows()) == []


def test_undefined_reaches_python_as_empty_string():
    values = {r["code"]: r["value"] for r in _rows()}
    assert values["N09000001"] == ""

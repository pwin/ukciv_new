"""How a query's rows are compared with an expected answer."""

from ukciv_kg.acceptance import compare


def fixture(expected, keys=(), tolerance=0):
    return {"expected": expected, "keys": list(keys), "tolerance": tolerance}


def test_single_value():
    assert compare(fixture(69483939), [{"value": 69483939}]) == []
    assert compare(fixture(69483939), [{"value": "69483939"}]) == []
    assert compare(fixture(69483939), [{"value": 69483938}]) != []
    assert compare(fixture(69483939), []) == ["expected one row, got 0"]


def test_tolerance():
    assert compare(fixture(0.0765, tolerance=0.00005), [{"value": 0.07654}]) == []
    assert compare(fixture(0.0765, tolerance=0.00005), [{"value": 0.0767}]) != []


def test_keyed_values():
    f = fixture({"E06000001": 99656, "E06000002": 150000}, keys=["code"])
    assert compare(f, [{"code": "E06000001", "value": 99656}, {"code": "E06000002", "value": 150000}]) == []
    problems = compare(f, [{"code": "E06000001", "value": 99656}, {"code": "X", "value": 1}])
    assert "missing E06000002" in problems and "unexpected X = 1" in problems


def test_nested_keys():
    f = fixture({"GBLON": {"2024": 51869128, "2025": 56584317}}, keys=["port", "year"])
    rows = [{"port": "GBLON", "year": "2024", "value": 51869128}, {"port": "GBLON", "year": "2025", "value": 56584317}]
    assert compare(f, rows) == []


def test_set_of_keys():
    f = fixture(["E06000052", "E06000053"], keys=["code"])
    assert compare(f, [{"code": "E06000053"}, {"code": "E06000052"}]) == []
    assert compare(f, [{"code": "E06000053"}]) == ["missing E06000052"]


def test_missing_must_be_recorded_and_never_zero():
    f = fixture({"N09000001": None}, keys=["code"])
    assert compare(f, [{"code": "N09000001", "value": ""}]) == []      # cube:Undefined
    assert compare(f, [{"code": "N09000001", "value": None}]) == []    # unbound
    assert compare(f, [{"code": "N09000001", "value": 0}]) != []       # never 0
    assert compare(f, []) == ["missing N09000001"]                     # never absent

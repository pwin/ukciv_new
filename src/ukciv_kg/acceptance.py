"""Compare a query's rows with an expected answer from the oracle (see oracle.py).

A fixture's `keys` name the result variables that key the expected answer, outermost first, and the
variable `value` holds the figure:

* no keys: one row, whose `value` is the answer
* one key and a list: the set of that key's values
* keys and a dict: a nested dict, keys outermost first

A null in the expected answer means the publisher gives no figure. The graph must then hold the key with
`cube:Undefined` (which reaches Python as an empty string) or an unbound value: present, never 0, never
absent.
"""

from __future__ import annotations

import math
from typing import Any

MAX_REPORTED = 12


def is_undefined(value: Any) -> bool:
    return value is None or value == ""


def _number(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(str(value))
    except ValueError:
        return None


def same(actual: Any, expected: Any, tolerance: float = 0) -> bool:
    if expected is None:
        return is_undefined(actual)
    if is_undefined(actual):
        return False
    if isinstance(expected, (int, float)) and not isinstance(expected, bool):
        a = _number(actual)
        if a is None:
            return False
        if tolerance == 0 and isinstance(expected, int):
            return a == expected and math.isfinite(a)
        return abs(a - expected) <= tolerance + 1e-12
    return str(actual) == str(expected)


def nest(rows: list[dict], keys: list[str]) -> dict:
    out: dict = {}
    for row in rows:
        d = out
        for k in keys[:-1]:
            d = d.setdefault(str(row.get(k)), {})
        d[str(row.get(keys[-1]))] = row.get("value")
    return out


def _walk(actual: dict, expected: dict, tolerance: float, path: str, problems: list[str]) -> None:
    for key in sorted(expected.keys() - actual.keys()):
        problems.append(f"missing {path}{key}")
    for key in sorted(actual.keys() - expected.keys()):
        problems.append(f"unexpected {path}{key} = {actual[key]!r}")
    for key in sorted(expected.keys() & actual.keys()):
        e, a = expected[key], actual[key]
        if isinstance(e, dict):
            if not isinstance(a, dict):
                problems.append(f"{path}{key}: expected a group, got {a!r}")
            else:
                _walk(a, e, tolerance, f"{path}{key}/", problems)
        elif not same(a, e, tolerance):
            problems.append(f"{path}{key}: expected {e!r}, got {a!r}")


def compare(fixture: dict, rows: list[dict]) -> list[str]:
    """Differences between the rows and the fixture's expected answer; empty when they agree."""
    keys, expected, tolerance = fixture["keys"], fixture["expected"], fixture["tolerance"]
    problems: list[str] = []
    if not keys:
        if len(rows) != 1:
            return [f"expected one row, got {len(rows)}"]
        if not same(rows[0].get("value"), expected, tolerance):
            problems.append(f"expected {expected!r}, got {rows[0].get('value')!r}")
    elif isinstance(expected, list):
        got = sorted({str(r.get(keys[0])) for r in rows})
        want = sorted(str(x) for x in expected)
        problems += [f"missing {x}" for x in want if x not in got]
        problems += [f"unexpected {x}" for x in got if x not in want]
    else:
        _walk(nest(rows, keys), expected, tolerance, "", problems)
    if len(problems) > MAX_REPORTED:
        problems = problems[:MAX_REPORTED] + [f"… and {len(problems) - MAX_REPORTED} more"]
    return problems

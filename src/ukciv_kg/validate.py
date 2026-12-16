"""SHACL validation with SemOps, reported in the site's grades: Violation is FAIL, Warning is WARN, Info is NOTE."""

from __future__ import annotations

from pathlib import Path

import semops_system as so

from . import config, fetch

SHAPES_DIR = config.ROOT / "shapes"
GRADE = {"Violation": "FAIL", "Warning": "WARN", "Info": "NOTE"}


class ValidationFailed(RuntimeError):
    def __init__(self, what: str, lines: list[str]):
        super().__init__(f"{what}: {len(lines)} problem(s)\n  " + "\n  ".join(lines[:20]))
        self.lines = lines


def _short(term) -> str:
    text = str(term).strip("<>") if term is not None else ""
    for prefix, ns in config.PREFIXES.items():
        if text.startswith(ns):
            return f"{prefix}:{text[len(ns):]}"
    return text


def report_lines(report) -> list[tuple[str, str]]:
    out = []
    for r in report.results:
        grade = GRADE.get(str(r.severity).rsplit("#", 1)[-1], str(r.severity))
        path = f" {_short(r.path)}" if r.path else ""
        value = f" = {r.value_plain}" if r.value is not None else ""
        out.append((grade, f"{grade} {_short(r.focus_node)}{path}{value}: {r.message}"))
    return out


def check(shapes: str | Path, data: str, what: str, *, shapes_text: bool = False) -> list[str]:
    """Validate N-Triples `data`; raise on any FAIL, return the WARN and NOTE lines."""
    compiled = (so.shacl.Shapes.from_text(str(shapes)) if shapes_text
                else so.shacl.Shapes.from_file(str(shapes)))
    report = compiled.validate_text(data, format="ntriples")
    lines = report_lines(report)
    fails = [text for grade, text in lines if grade == "FAIL"]
    if fails:
        raise ValidationFailed(what, fails)
    return [text for _, text in lines]


# Zazuko's cube.link validation profiles. The repository states no licence, so they are not vendored: they are
# downloaded and pinned by sha256 like any publisher's file (releases/cube-link.json).
CUBE_LINK = "https://raw.githubusercontent.com/zazuko/cube-link/main/validation/"


def cube_link_profile(name: str) -> Path:
    pins = fetch.load_pins("cube-link")
    try:
        path, _ = fetch.ensure("cube-link", f"validation/{name}.ttl", CUBE_LINK + f"{name}.ttl", pins)
    finally:
        fetch.save_pins(pins)
    return path


GIST_URL = "https://ontologies.semanticarts.com/ontology/gistCore14.1.0.ttl"   # where w3id.org redirects


def gist() -> Path:
    """gist 14.1.0, for the ontology checks, downloaded once and pinned by sha256 (releases/gist.json)."""
    pins = fetch.load_pins("gist")
    try:
        path, _ = fetch.ensure("gist", "14.1.0/gistCore14.1.0.ttl", GIST_URL, pins)
    finally:
        fetch.save_pins(pins)
    return path

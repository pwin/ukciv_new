"""Cubes in Zazuko's Cube Schema (cube.link): observations plus one SHACL shape per cube.

A version of a release holds one cube for each set of dimensions it publishes. The cube's IRI is
`<version>/cube/<kind>`, and `dct:isVersionOf` links it to the series-level cube `<series>/cube/<kind>`,
which is what stays the same from release to release. The latest graph and the consolidation rules use that
link to tell which cubes are versions of the same thing.

Every observation has every measure: a missing value is `cube:Undefined`, with a `ukv:status` saying why.

A cube records the files it was made from (`sources`), which the catalogue states with `prov:wasDerivedFrom`.
A derived cube (revised_proposal.md, section 6.4) instead links each observation to the observations it was
computed from, also with `prov:wasDerivedFrom`, and its shape requires that link.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date

from . import rdf

YEAR = "http://reference.data.gov.uk/id/year/"
INSTANT = "http://reference.data.gov.uk/id/gregorian-instant/"
INTERVAL = "http://reference.data.gov.uk/id/gregorian-interval/"


def year(y: int | str) -> str:
    return f"{YEAR}{y}"


def instant(d: date) -> str:
    return f"{INSTANT}{d.isoformat()}T00:00:00"


def interval(start: date, years: int) -> str:
    """A placetime interval of whole years from a start date, such as mid-2021 to mid-2025."""
    return f"{INTERVAL}{start.isoformat()}T00:00:00/P{years}Y"


def period_span(period: str) -> tuple[date, date]:
    """First and last day a placetime period covers (only the kinds used so far)."""
    if period.startswith(YEAR):
        y = int(period[len(YEAR):])
        return date(y, 1, 1), date(y, 12, 31)
    if period.startswith(INSTANT):
        d = date.fromisoformat(period[len(INSTANT):][:10])
        return d, d
    m = re.fullmatch(re.escape(INTERVAL) + r"(\d{4}-\d{2}-\d{2})T00:00:00/P(\d+)Y", period)
    if m:
        start = date.fromisoformat(m.group(1))
        return start, start.replace(year=start.year + int(m.group(2)))
    raise ValueError(f"no span known for period {period}")


@dataclass(frozen=True)
class Measure:
    prop: str
    unit: str
    datatype: str = "xsd:integer"


@dataclass
class Cube:
    version: str                 # the version IRI
    series: str                  # the series IRI
    kind: str                    # local name, the same in every release: "gdp", "population"
    title: str
    keys: list[str]              # key dimension properties, ukv:area and ukv:period first
    measures: list[Measure]
    statuses: list[str] = field(default_factory=list)   # allowed ukv:status values
    sources: list[str] = field(default_factory=list)    # names of the version's files the cube was made from
    derived: bool = False                               # observations carry prov:wasDerivedFrom
    observations: list[tuple[str, dict[str, str], dict, str | None, tuple[str, ...]]] = field(default_factory=list)

    @property
    def iri(self) -> str:
        return f"{self.version}/cube/{self.kind}"

    @property
    def kind_iri(self) -> str:
        return f"{self.series}/cube/{self.kind}"

    @property
    def shape(self) -> str:
        return f"{self.iri}/shape"

    def add(self, tokens: list[str], keys: dict[str, str], values: dict, status: str | None = None,
            derived_from: tuple[str, ...] = ()) -> None:
        """One observation. `tokens` make its IRI unique within the cube (area code, year, ...). A derived
        cube's observations name the observations they were computed from."""
        if set(keys) != set(self.keys):
            raise ValueError(f"{self.kind}: keys {sorted(keys)} differ from {sorted(self.keys)}")
        if set(values) != {m.prop for m in self.measures}:
            raise ValueError(f"{self.kind}: measures {sorted(values)} differ from the cube's")
        if any(v is None for v in values.values()) and status is None:
            raise ValueError(f"{self.kind} {tokens}: a missing value needs a status")
        if status is not None and status not in self.statuses:
            raise ValueError(f"{self.kind}: status {status} not declared")
        if self.derived != bool(derived_from):
            raise ValueError(f"{self.kind} {tokens}: derived_from is required in a derived cube, and only there")
        self.observations.append((f"{self.iri}/obs/" + "/".join(tokens), keys, values, status, tuple(derived_from)))

    def span(self) -> tuple[date, date]:
        spans = [period_span(keys["ukv:period"]) for _, keys, _, _, _ in self.observations]
        return min(s for s, _ in spans), max(e for _, e in spans)

    def periods(self) -> list[str]:
        return sorted({keys["ukv:period"] for _, keys, _, _, _ in self.observations})

    def write_structure(self, g: rdf.Graph) -> None:
        """The cube, its observation set and its shape (in the version graph)."""
        obs_set = f"{self.iri}/observations"
        g.add(self.iri, "rdf:type", "cube:Cube")
        g.add(self.iri, "cube:observationConstraint", self.shape)
        g.add(self.iri, "cube:observationSet", obs_set)
        g.add(obs_set, "rdf:type", "cube:ObservationSet")
        self._write_shape(g, target=False)

    def _write_shape(self, g: rdf.Graph, target: bool) -> None:
        s = self.shape
        g.add(s, "rdf:type", "cube:Constraint")
        g.add(s, "rdf:type", "sh:NodeShape")
        g.add(s, "sh:closed", rdf.lit(True))
        if target:
            g.add(s, "sh:targetClass", "cube:Observation")
        p = rdf.bnode()
        g.add(s, "sh:property", p)
        g.add(p, "sh:path", "rdf:type")
        g.add(p, "sh:nodeKind", "sh:IRI")
        g.add(p, "sh:in", g.add_list(["cube:Observation"]))
        for k in self.keys:
            p = rdf.bnode()
            g.add(s, "sh:property", p)
            g.add(p, "rdf:type", "cube:KeyDimension")
            g.add(p, "sh:path", k)
            g.add(p, "sh:nodeKind", "sh:IRI")
            g.add(p, "sh:minCount", rdf.lit(1))
            g.add(p, "sh:maxCount", rdf.lit(1))
        for m in self.measures:
            p = rdf.bnode()
            g.add(s, "sh:property", p)
            g.add(p, "rdf:type", "cube:MeasureDimension")
            g.add(p, "sh:path", m.prop)
            g.add(p, "qudt:hasUnit", m.unit)
            g.add(p, "sh:minCount", rdf.lit(1))
            g.add(p, "sh:maxCount", rdf.lit(1))
            alternatives = []
            for dt in (m.datatype, "cube:Undefined"):
                a = rdf.bnode()
                g.add(a, "sh:datatype", dt)
                alternatives.append(a)
            g.add(p, "sh:or", g.add_list(alternatives))
        if self.derived:
            p = rdf.bnode()
            g.add(s, "sh:property", p)
            g.add(p, "sh:path", "prov:wasDerivedFrom")
            g.add(p, "sh:nodeKind", "sh:IRI")
            g.add(p, "sh:minCount", rdf.lit(1))
        p = rdf.bnode()
        g.add(s, "sh:property", p)
        g.add(p, "sh:path", "ukv:status")
        g.add(p, "sh:nodeKind", "sh:IRI")
        g.add(p, "sh:maxCount", rdf.lit(1))
        g.add(p, "sh:in", g.add_list(self.statuses))

    def write_observations(self, g: rdf.Graph, *, in_set: bool = True) -> None:
        obs_set = f"{self.iri}/observations"
        for obs, keys, values, status, derived_from in self.observations:
            if in_set:
                g.add(obs_set, "cube:observation", obs)
            g.add(obs, "rdf:type", "cube:Observation")
            for k in self.keys:
                g.add(obs, k, keys[k])
            for m in self.measures:
                v = values[m.prop]
                g.add(obs, m.prop, rdf.UNDEFINED if v is None else rdf.lit(v, m.datatype))
            if status is not None:
                g.add(obs, "ukv:status", status)
            for source in derived_from:
                g.add(obs, "prov:wasDerivedFrom", source)

    def shapes_text(self) -> str:
        """The shape with a target, for validating the observations on their own."""
        g = rdf.Graph(self.shape)
        self._write_shape(g, target=True)
        return g.text()

    def observations_text(self) -> str:
        g = rdf.Graph(self.iri)
        self.write_observations(g, in_set=False)
        return g.text()

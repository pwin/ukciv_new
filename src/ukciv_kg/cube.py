"""Cubes in Zazuko's Cube Schema (cube.link): observations plus one SHACL shape per cube.

A version of a release holds one cube for each set of dimensions it publishes. The cube's IRI is
`<version>/cube/<kind>`, and `dct:isVersionOf` links it to the series-level cube `<series>/cube/<kind>`,
which is what stays the same from release to release. The latest graph and the consolidation rules use that
link to tell which cubes are versions of the same thing.

Every observation has every measure: a missing value is `cube:Undefined`, with a `ukv:status` saying why.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from . import rdf

YEAR = "http://reference.data.gov.uk/id/year/"
INSTANT = "http://reference.data.gov.uk/id/gregorian-instant/"


def year(y: int | str) -> str:
    return f"{YEAR}{y}"


def instant(d: date) -> str:
    return f"{INSTANT}{d.isoformat()}T00:00:00"


def period_span(period: str) -> tuple[date, date]:
    """First and last day a placetime period covers (only the kinds used so far)."""
    if period.startswith(YEAR):
        y = int(period[len(YEAR):])
        return date(y, 1, 1), date(y, 12, 31)
    if period.startswith(INSTANT):
        d = date.fromisoformat(period[len(INSTANT):][:10])
        return d, d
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
    observations: list[tuple[str, dict[str, str], dict[str, int | None], str | None]] = field(default_factory=list)

    @property
    def iri(self) -> str:
        return f"{self.version}/cube/{self.kind}"

    @property
    def kind_iri(self) -> str:
        return f"{self.series}/cube/{self.kind}"

    @property
    def shape(self) -> str:
        return f"{self.iri}/shape"

    def add(self, tokens: list[str], keys: dict[str, str], values: dict[str, int | None],
            status: str | None = None) -> None:
        """One observation. `tokens` make its IRI unique within the cube (area code, year, ...)."""
        if set(keys) != set(self.keys):
            raise ValueError(f"{self.kind}: keys {sorted(keys)} differ from {sorted(self.keys)}")
        if set(values) != {m.prop for m in self.measures}:
            raise ValueError(f"{self.kind}: measures {sorted(values)} differ from the cube's")
        if any(v is None for v in values.values()) and status is None:
            raise ValueError(f"{self.kind} {tokens}: a missing value needs a status")
        if status is not None and status not in self.statuses:
            raise ValueError(f"{self.kind}: status {status} not declared")
        self.observations.append((f"{self.iri}/obs/" + "/".join(tokens), keys, values, status))

    def span(self) -> tuple[date, date]:
        spans = [period_span(keys["ukv:period"]) for _, keys, _, _ in self.observations]
        return min(s for s, _ in spans), max(e for _, e in spans)

    def periods(self) -> list[str]:
        return sorted({keys["ukv:period"] for _, keys, _, _ in self.observations})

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
        p = rdf.bnode()
        g.add(s, "sh:property", p)
        g.add(p, "sh:path", "ukv:status")
        g.add(p, "sh:nodeKind", "sh:IRI")
        g.add(p, "sh:maxCount", rdf.lit(1))
        g.add(p, "sh:in", g.add_list(self.statuses))

    def write_observations(self, g: rdf.Graph, *, in_set: bool = True) -> None:
        obs_set = f"{self.iri}/observations"
        for obs, keys, values, status in self.observations:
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

    def shapes_text(self) -> str:
        """The shape with a target, for validating the observations on their own."""
        g = rdf.Graph(self.shape)
        self._write_shape(g, target=True)
        return g.text()

    def observations_text(self) -> str:
        g = rdf.Graph(self.iri)
        self.write_observations(g, in_set=False)
        return g.text()

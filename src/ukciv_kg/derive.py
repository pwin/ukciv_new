"""Derived figures (revised_proposal.md, section 6.4), computed from the latest graph's published figures into
the graph `ukg:derived`, kept apart from what publishers published.

Each derivation is a SPARQL query that selects its inputs from the store, and a computation on the rows. Where
the site has the computation as a function, it is the site's own code (vendored at the pinned version), so the
figures match the site's by construction; otherwise the definition says what the site does, and the tests
compare the figures with the site's.

For each derived cube the graph records:

* its method, a `prov:Plan` with a definition and the query (`ukv:derivationQuery`)
* the activity that ran it in this build, associated with the plan
* the published cubes it used, and the build
* for every observation, the published observations it was computed from (`prov:wasDerivedFrom`).

Queries name the graph (`GRAPH ukg:derived`): the latest graph holds published figures only.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Callable, Iterable

from . import config, rdf, site, validate
from .catalogue import AGENT, CC_BY4
from .cube import INSTANT, YEAR, Cube, Measure, interval
from .graph import prefix_block
from .sources import ukd

DERIVED_GRAPH = config.NS["ukg"] + "derived"
BASE = ukd("derived")
NOT_DERIVED = "ukx:status-not-derived"
AREA = config.NS["ukd"] + "area/"

Row = dict
Out = tuple[list[str], dict[str, str], object, str | None, tuple[str, ...]]   # tokens, keys, value, status, from


@dataclass
class Derivation:
    kind: str
    title: str
    measure: Measure
    keys: list[str]
    inputs: list[str]          # the published series-level cubes it reads
    definition: str
    query: Callable[[object], str]   # store -> SPARQL (some need a period found in the data)
    compute: Callable[[list[Row]], Iterable[Out]]
    statuses: tuple[str, ...] = ()


def _code(area: str) -> str:
    return area[len(AREA):]


# The queries read the latest graph with FROM: in HOLOS 0.35 the same pattern runs several times faster with
# FROM than inside GRAPH (docs/semops-findings.md). The latest graph carries the taxonomy, so the age groups'
# youngest ages are there too.

def _rows(store, query: str) -> list[Row]:
    return [r.to_dict() for r in store.query(prefix_block() + query)]


def latest_set(kind: str) -> str:
    """The latest graph's observation set for a series-level cube: inputs are chosen by cube, not by measure,
    because cubes share measures (the population totals and the population by age both use ukv:population)."""
    return f"<{ukd(kind)}/latest>"


POPULATION = latest_set("ons_mye/cube/population")


def _latest_population_year(store) -> int:
    # No aggregate here: under FROM, HOLOS before 0.37.1 returned empty aggregates over a join
    # (docs/semops-findings.md, item 6).
    rows = _rows(store, f"""SELECT DISTINCT ?p FROM ukg:latest WHERE {{ {POPULATION} cube:observation ?o . ?o ukv:period ?p }}""")
    return max(int(r["p"][len(INSTANT):][:4]) for r in rows)


# --- GDP per head: GDP of a year over residents at 30 June of that year (the site's counties.py and states.py) ---

def _gdp_per_head_query(store) -> str:
    return f"""SELECT ?area ?year ?gdpObs ?gdp ?popObs ?pop FROM ukg:latest WHERE {{
  {POPULATION} cube:observation ?popObs .
  ?popObs ukv:population ?pop ; ukv:period ?instant ; ukv:area ?area .
  BIND (IRI(CONCAT(STR(year:), SUBSTR(STRAFTER(STR(?instant), STR(instant:)), 1, 4))) AS ?year)
  ?gdpObs ukv:period ?year ; ukv:area ?area ; ukv:gdp ?gdp .
  {latest_set("ons_gdp/cube/gdp")} cube:observation ?gdpObs .
}}"""


def _gdp_per_head(rows: list[Row]) -> Iterable[Out]:
    for r in rows:
        y = r["year"][len(YEAR):]
        value = round(int(r["gdp"]) / int(r["pop"])) if r["gdp"] != "" and int(r["pop"]) else None
        yield ([_code(r["area"]), y], {"ukv:area": r["area"], "ukv:period": r["year"]}, value,
               None if value is not None else NOT_DERIVED, (r["gdpObs"], r["popObs"]))


# --- Population growth from mid-2021 to the latest year (the site's build/growth.py) -------------------------------

def _growth_query(store) -> str:
    growth = site.standalone("build.growth")
    end = _latest_population_year(store)
    return f"""SELECT ?area ?period ?obs ?n FROM ukg:latest WHERE {{
  VALUES ?period {{ <{INSTANT}{growth.BASELINE_YEAR}-06-30T00:00:00> <{INSTANT}{end}-06-30T00:00:00> }}
  ?obs ukv:period ?period ; ukv:area ?area ; ukv:population ?n .
  {POPULATION} cube:observation ?obs .
}}"""


def _growth(rows: list[Row]) -> Iterable[Out]:
    """Pairs each area's populations at the two dates (one pattern and a pairing here is much faster in HOLOS
    0.35 than joining the two dates in SPARQL)."""
    growth = site.standalone("build.growth")
    by_area: dict[str, dict[int, Row]] = defaultdict(dict)
    for r in rows:
        by_area[r["area"]][int(r["period"][len(INSTANT):][:4])] = r
    start_year = growth.BASELINE_YEAR
    for area, years in sorted(by_area.items()):
        if len(years) != 2:
            raise RuntimeError(f"population growth: {area} lacks one of the two years")
        end_year = max(years)
        start, end = years[start_year], years[end_year]
        period = interval(date(start_year, 6, 30), end_year - start_year)
        g = growth.rate(int(end["n"]), int(start["n"]))
        yield ([_code(area), f"mid-{start_year}-to-mid-{end_year}"], {"ukv:area": area, "ukv:period": period},
               None if g is None else Decimal(str(g)), None if g is not None else NOT_DERIVED,
               (start["obs"], end["obs"]))


# --- Median age from single years of age (the site's sources/ons_mye.py) -----------------------------------------

def _median_age_query(store) -> str:
    return f"""SELECT ?area ?period ?obs ?n ?youngest FROM ukg:latest WHERE {{
  ?obs ukv:ageGroup ?group ; ukv:period ?period ; ukv:area ?area ; ukv:population ?n .
  ?group ukv:youngestAge ?youngest .
  {latest_set("ons_mye/cube/population-by-age")} cube:observation ?obs .
}}"""


def _median_age(rows: list[Row]) -> Iterable[Out]:
    mye = site.module("sources.ons_mye")
    groups: dict[tuple[str, str], list[Row]] = defaultdict(list)
    for r in rows:
        groups[(r["area"], r["period"])].append(r)
    for (area, period), rs in sorted(groups.items()):
        rs.sort(key=lambda r: int(r["youngest"]))
        if [int(r["youngest"]) for r in rs] != list(range(mye.OLDEST + 1)):
            raise RuntimeError(f"median age: {area} does not have ages 0 to {mye.OLDEST} and over")
        m = mye.median_age([float(r["n"]) for r in rs])
        yield ([_code(area), f"mid-{period[len(INSTANT):][:4]}"], {"ukv:area": area, "ukv:period": period},
               None if m is None else Decimal(str(m)), None if m is not None else NOT_DERIVED,
               tuple(r["obs"] for r in rs))


DERIVATIONS = [
    Derivation(
        "gdp-per-head", "GDP per head, over the latest population estimates",
        Measure("ukv:gdpPerHead", "cur:GBP"), ["ukv:area", "ukv:period"],
        [ukd("ons_gdp/cube/gdp"), ukd("ons_mye/cube/population")],
        "GDP at current market prices for a year, divided by usual residents at 30 June of that year from the latest "
        "mid-year estimates, rounded to whole pounds with Python's round(), as the ukciv site does (pipeline/build/"
        "counties.py and states.py). The ONS's own GDP per head (ons_gdp's gdp-per-head cube) uses the population "
        "estimates available when the GDP release was made, so the two can differ.",
        _gdp_per_head_query, _gdp_per_head, (NOT_DERIVED,)),
    Derivation(
        "population-growth", "Population growth since mid-2021",
        Measure("ukv:populationGrowth", "unit:FRACTION", "xsd:decimal"), ["ukv:area", "ukv:period"],
        [ukd("ons_mye/cube/population")],
        "Usual residents at 30 June of the latest year divided by those at 30 June 2021, less 1, rounded to four "
        "decimal places; no value when the change is more than a quarter either way. The ukciv site's rate() in "
        "pipeline/build/growth.py, run on the vendored code.",
        _growth_query, _growth, (NOT_DERIVED,)),
    Derivation(
        "median-age", "Median age of usual residents",
        Measure("ukv:medianAge", "unit:YR", "xsd:decimal"), ["ukv:area", "ukv:period"],
        [ukd("ons_mye/cube/population-by-age")],
        "The median of the single-year-of-age distribution (0 to 89, and 90 and over), interpolated within the "
        "median year of age and rounded to one decimal place. The ukciv site's median_age() in "
        "pipeline/sources/ons_mye.py, run on the vendored code.",
        _median_age_query, _median_age, (NOT_DERIVED,)),
]


def derive(store, build_iri: str) -> tuple[str, list[str], dict[str, int]]:
    """Every derivation run on the store's latest graph: the N-Triples of `ukg:derived`, validation notes, and
    the number of observations in each derived cube."""
    g = rdf.Graph(DERIVED_GRAPH)
    notes: list[str] = []
    counts: dict[str, int] = {}
    g.add(BASE, "rdf:type", "dcat:Dataset")
    g.add(BASE, "dct:title", rdf.lit("Derived figures", lang="en"))
    g.add(BASE, "dct:description", rdf.lit(
        "Figures computed from the published ones by the ukciv site's methods, each with its method and the "
        "observations it was computed from.", lang="en"))
    g.add(BASE, "dct:license", CC_BY4)
    g.add(BASE, "prov:wasGeneratedBy", build_iri)
    for d in DERIVATIONS:
        query = d.query(store)
        cube = Cube(BASE, BASE, d.kind, d.title, keys=d.keys, measures=[d.measure], statuses=list(d.statuses),
                    derived=True)
        for tokens, keys, value, status, sources in d.compute(_rows(store, query)):
            cube.add(tokens, keys, {d.measure.prop: value}, status, derived_from=sources)
        if not cube.observations:
            raise RuntimeError(f"derived {d.kind}: no observations; are its inputs in the latest graph?")
        notes += validate.check(cube.shapes_text(), cube.observations_text(), f"{cube.iri} against its shape",
                                shapes_text=True)
        cube.write_structure(g)
        cube.write_observations(g)
        counts[d.kind] = len(cube.observations)
        plan = f"{BASE}/method/{d.kind}"
        activity = f"{build_iri}/derive/{d.kind}"
        association = f"{activity}/association"
        g.add(BASE, "dct:hasPart", cube.iri)
        g.add(cube.iri, "dct:title", rdf.lit(d.title, lang="en"))
        g.add(cube.iri, "ukv:observationCount", rdf.lit(len(cube.observations), "xsd:nonNegativeInteger"))
        for source in d.inputs:
            g.add(cube.iri, "prov:wasDerivedFrom", source)
        g.add(cube.iri, "prov:wasGeneratedBy", activity)
        g.add(activity, "rdf:type", "prov:Activity")
        g.add(activity, "prov:wasAssociatedWith", AGENT)
        g.add(activity, "prov:qualifiedAssociation", association)
        g.add(association, "rdf:type", "prov:Association")
        g.add(association, "prov:agent", AGENT)
        g.add(association, "prov:hadPlan", plan)
        g.add(plan, "rdf:type", "prov:Plan")
        g.add(plan, "skos:prefLabel", rdf.lit(d.title, lang="en"))
        g.add(plan, "skos:definition", rdf.lit(d.definition, lang="en"))
        g.add(plan, "ukv:derivationQuery", rdf.lit(query))
        undefined = sum(1 for o in cube.observations if o[3] is not None)
        if undefined:
            notes.append(f"NOTE derived {d.kind}: {undefined} observation(s) with no value, as the method gives none")
    return g.text(), notes, counts

"""The catalogue graph: DCAT 3 series, releases, versions and distributions, with PROV for fetches and builds.

* series: `dcat:DatasetSeries`, with its publisher, licence, attribution, behaviour and frequency, and
  `dcat:first` and `dcat:last`
* release: `dcat:Dataset`, `dcat:inSeries`, `dcat:prev`, `dcat:hasVersion`, `dcat:hasCurrentVersion`
* version: `dcat:Dataset`, `dcat:version`, `dcat:previousVersion`, its distributions, the build that made its
  graph, and `dct:hasPart` its cubes, each with `dct:isVersionOf` its series-level cube, its observation
  count, its temporal coverage (which the consolidation rules use) and `prov:wasDerivedFrom` the files it
  was made from
* the catalogue itself: `dcat:Catalog`, with the licence for ukciv's own additions and `dcat:dataset` each
  series
* distribution: one downloaded file, with its URL, size, media type and `spdx:checksum`, and the fetch that
  got it.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from . import __version__, rdf
from .cube import Cube
from .releases import FetchedFile
from .sources import OGL3, Series, VersionSpec, ukd

ORGANISATIONS = {
    "ons": ("Office for National Statistics", "https://www.ons.gov.uk/"),
    "nrs": ("National Records of Scotland", "https://www.nrscotland.gov.uk/"),
    "nisra": ("Northern Ireland Statistics and Research Agency", "https://www.nisra.gov.uk/"),
}
CC_BY4 = "https://creativecommons.org/licenses/by/4.0/"
LICENCES = {OGL3: "Open Government Licence v3.0", CC_BY4: "Creative Commons Attribution 4.0 International"}
CATALOG = ukd("catalogue")
RIGHTS = ("ukciv's own additions (its identifiers, this catalogue, the cube structures, the choice of latest "
          "figures and the derived figures) are licensed under CC BY 4.0. The figures themselves stay under "
          "their publishers' licences: each series and version gives its licence and the attribution statement "
          "to use.")
AGENT = ukd("agent/ukciv-kg")
IANA = "https://www.iana.org/assignments/media-types/"


def org(key: str) -> str:
    return ukd(f"org/{key}")


@dataclass
class BuiltVersion:
    spec: VersionSpec
    files: list[FetchedFile]
    cubes: list[Cube] = field(default_factory=list)


@dataclass
class BuiltSeries:
    series: Series
    versions: list[BuiltVersion]


def _datetime(text: str) -> str:
    return rdf.lit(text, "xsd:dateTime")


def write(g: rdf.Graph, built: list[BuiltSeries], build_iri: str, started: datetime, ended: datetime) -> None:
    g.add(AGENT, "rdf:type", "prov:SoftwareAgent")
    g.add(AGENT, "skos:prefLabel", rdf.lit(f"ukciv-kg {__version__}"))
    for key, (name, home) in ORGANISATIONS.items():
        g.add(org(key), "rdf:type", "gist:GovernmentOrganization")
        g.add(org(key), "rdf:type", "foaf:Organization")
        g.add(org(key), "skos:prefLabel", rdf.lit(name, lang="en"))
        g.add(org(key), "foaf:homepage", home)
    for iri, name in LICENCES.items():
        g.add(iri, "rdf:type", "dct:LicenseDocument")
        g.add(iri, "skos:prefLabel", rdf.lit(name, lang="en"))

    g.add(CATALOG, "rdf:type", "dcat:Catalog")
    g.add(CATALOG, "dct:title", rdf.lit("ukciv knowledge graph", lang="en"))
    g.add(CATALOG, "dct:license", CC_BY4)
    g.add(CATALOG, "dct:rights", f"{CATALOG}/rights")
    g.add(f"{CATALOG}/rights", "rdf:type", "dct:RightsStatement")
    g.add(f"{CATALOG}/rights", "skos:prefLabel", rdf.lit(RIGHTS, lang="en"))

    g.add(build_iri, "rdf:type", "prov:Activity")
    g.add(build_iri, "prov:startedAtTime", _datetime(started.isoformat(timespec="seconds")))
    g.add(build_iri, "prov:endedAtTime", _datetime(ended.isoformat(timespec="seconds")))
    g.add(build_iri, "prov:wasAssociatedWith", AGENT)

    for bs in built:
        _series(g, bs, build_iri)


def _series(g: rdf.Graph, bs: BuiltSeries, build_iri: str) -> None:
    s = bs.series
    g.add(s.iri, "rdf:type", "dcat:DatasetSeries")
    g.add(CATALOG, "dcat:dataset", s.iri)
    g.add(s.iri, "dct:title", rdf.lit(s.title, lang="en"))
    g.add(s.iri, "dct:description", rdf.lit(s.description, lang="en"))
    g.add(s.iri, "dct:publisher", org(s.publisher))
    for c in getattr(s, "contributors", ()):
        g.add(s.iri, "dct:contributor", org(c))
    g.add(s.iri, "dcat:landingPage", s.landing_page)
    g.add(s.iri, "dct:license", s.licence)
    g.add(s.iri, "ukv:attributionStatement", rdf.lit(s.attribution, lang="en"))
    g.add(s.iri, "ukv:seriesBehaviour", f"ukx:behaviour-{s.behaviour}")
    g.add(s.iri, "dct:accrualPeriodicity", f"freq:{s.periodicity}")

    releases: dict[str, list[BuiltVersion]] = {}
    for bv in bs.versions:
        releases.setdefault(bv.spec.release, []).append(bv)
    order = list(releases)
    g.add(s.iri, "dcat:first", s.release_iri(order[0]))
    g.add(s.iri, "dcat:last", s.release_iri(order[-1]))
    for i, rid in enumerate(order):
        r = s.release_iri(rid)
        versions = releases[rid]
        g.add(r, "rdf:type", "dcat:Dataset")
        g.add(r, "dct:title", rdf.lit(versions[-1].spec.release_title or f"{s.title}, {rid}", lang="en"))
        g.add(r, "dcat:inSeries", s.iri)
        if i:
            g.add(r, "dcat:prev", s.release_iri(order[i - 1]))
        for j, bv in enumerate(versions):
            v = s.version_iri(bv.spec)
            g.add(r, "dcat:hasVersion", v)
            if j:
                g.add(v, "dcat:previousVersion", s.version_iri(versions[j - 1].spec))
            _version(g, s, bv, v, build_iri)
        g.add(r, "dcat:hasCurrentVersion", s.version_iri(versions[-1].spec))


def _version(g: rdf.Graph, s: Series, bv: BuiltVersion, v: str, build_iri: str) -> None:
    spec = bv.spec
    g.add(v, "rdf:type", "dcat:Dataset")
    g.add(v, "dct:title", rdf.lit(f"{spec.release_title or spec.release}, {spec.version}", lang="en"))
    g.add(v, "dcat:version", rdf.lit(spec.version))
    g.add(v, "dct:license", s.licence)
    g.add(v, "ukv:attributionStatement", rdf.lit(s.attribution, lang="en"))
    if spec.note:
        g.add(v, "skos:scopeNote", rdf.lit(spec.note, lang="en"))
    g.add(v, "prov:wasGeneratedBy", build_iri)
    for f in bv.files:
        d = f"{v}/file/{f.spec.name}"
        g.add(v, "dcat:distribution", d)
        g.add(build_iri, "prov:used", d)
        g.add(d, "rdf:type", "dcat:Distribution")
        g.add(d, "dct:title", rdf.lit(f.spec.name))
        g.add(d, "dcat:downloadURL", f.pin["url"])
        g.add(d, "dcat:mediaType", IANA + f.spec.media_type)
        g.add(d, "dcat:byteSize", rdf.lit(f.pin["bytes"], "xsd:nonNegativeInteger"))
        checksum = f"{d}/checksum"
        g.add(d, "spdx:checksum", checksum)
        g.add(checksum, "rdf:type", "spdx:Checksum")
        g.add(checksum, "spdx:algorithm", "spdx:checksumAlgorithm_sha256")
        g.add(checksum, "spdx:checksumValue", rdf.lit(f.pin["sha256"], "xsd:hexBinary"))
        fetch = f"{d}/fetch"
        g.add(d, "prov:wasGeneratedBy", fetch)
        g.add(fetch, "rdf:type", "prov:Activity")
        g.add(fetch, "prov:endedAtTime", _datetime(f.pin["retrieved"]))
        g.add(fetch, "prov:wasAssociatedWith", AGENT)
    for c in bv.cubes:
        g.add(v, "dct:hasPart", c.iri)
        g.add(c.iri, "rdf:type", "cube:Cube")
        g.add(c.iri, "dct:title", rdf.lit(c.title, lang="en"))
        g.add(c.iri, "dct:isVersionOf", c.kind_iri)
        g.add(c.iri, "ukv:observationCount", rdf.lit(len(c.observations), "xsd:nonNegativeInteger"))
        names = {f.spec.name for f in bv.files}
        unknown = set(c.sources) - names
        if unknown:
            raise ValueError(f"{c.iri}: sources {sorted(unknown)} are not files of {v}")
        for name in sorted(c.sources or names):
            g.add(c.iri, "prov:wasDerivedFrom", f"{v}/file/{name}")
        start, end = c.span()
        t = f"{c.iri}/temporal"
        g.add(c.iri, "dct:temporal", t)
        g.add(t, "rdf:type", "dct:PeriodOfTime")
        g.add(t, "dcat:startDate", rdf.lit(start.isoformat(), "xsd:date"))
        g.add(t, "dcat:endDate", rdf.lit(end.isoformat(), "xsd:date"))
        g.add(c.kind_iri, "dct:title", rdf.lit(c.title, lang="en"))
        g.add(c.kind_iri, "dct:isPartOf", s.iri)

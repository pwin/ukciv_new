"""One module per source. Each defines a `Series`: its catalogue facts, the versions of its releases with the
files that make them up, and how a version's files become RDF.

Series, releases and versions (revised_proposal.md, section 7.1):

* a series is a source over time (`dcat:DatasetSeries`), IRI `ukd:<series>`
* a release is one publication in it (`dcat:Dataset`, `dcat:inSeries`), IRI `ukd:<series>/<release>`
* a version is one state of a release (`dcat:Dataset`, `dcat:hasVersion`), IRI `<release>/<version>`, and
  that is also the IRI of the named graph that holds it.

A series is either statistical (its versions hold cubes) or reference (its versions hold areas or code
lists). Releases are listed oldest first, and versions within a release oldest first; the last version of a
release is its current one.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .. import config, rdf
from ..cube import Cube

OGL3 = "http://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/"


def ukd(local: str) -> str:
    return config.NS["ukd"] + local


@dataclass(frozen=True)
class FileSpec:
    name: str          # the cached file's name
    url: str
    media_type: str    # IANA media type


@dataclass(frozen=True)
class VersionSpec:
    release: str       # the release's id within the series: "2026", "1998to2024", "mid-2025"
    version: str       # "provisional", "revised", "v1"
    files: tuple[FileSpec, ...]
    release_title: str = ""
    note: str = ""


@dataclass
class Mapped:
    """What mapping one version gives: cubes (statistical series) and/or plain triples (reference series)."""
    cubes: list[Cube] = field(default_factory=list)
    graph: rdf.Graph | None = None
    skipped: set[str] = field(default_factory=set)   # area codes published but outside the reference layer
    areas: set[str] = field(default_factory=set)     # area codes a reference version describes


class Series:
    id: str
    title: str
    description: str
    publisher: str                 # an organisation key in catalogue.ORGANISATIONS
    landing_page: str
    licence: str = OGL3
    attribution: str = ""
    behaviour: str = ""            # restating | adding | overlapping | vintage
    periodicity: str = ""          # an EU frequency code: ANNUAL, QUARTERLY, MONTHLY, IRREG
    site_source: str | None = None  # the site's source id, where the site uses this series
    kind = "statistical"           # or "reference"

    @property
    def iri(self) -> str:
        return ukd(self.id)

    def release_iri(self, release: str) -> str:
        return f"{self.iri}/{release}"

    def version_iri(self, v: VersionSpec) -> str:
        return f"{self.iri}/{v.release}/{v.version}"

    def versions(self) -> list[VersionSpec]:
        raise NotImplementedError

    def map(self, v: VersionSpec, files: dict[str, Path], known_areas: set[str]) -> Mapped:
        """The version's RDF. `known_areas` are the area codes in the reference layer; a statistical series
        skips (and reports) figures for any other area."""
        raise NotImplementedError

    def file_key(self, v: VersionSpec, f: FileSpec) -> str:
        return f"{v.release}/{v.version}/{f.name}"


def all_series() -> list[Series]:
    from . import ashe, geography, ons_gdp, ons_mye
    return [geography.Boundaries(), geography.Ttwa(), ons_mye.OnsMye(), ashe.Ashe(), ons_gdp.OnsGdp()]


def by_id() -> dict[str, Series]:
    return {s.id: s for s in all_series()}

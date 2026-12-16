"""Project settings: paths, namespaces, and how far the phases have got."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

VENDOR_DIR = ROOT / "vendor"            # the site's code at a pinned version (in git)
DATA_DIR = ROOT / "data"                # downloads (not in git)
RAW_DIR = DATA_DIR / "raw"
BUILD_DIR = ROOT / "build"              # stores and dumps (not in git)
STORE_DIR = BUILD_DIR / "store"         # the HOLOS store the tests query
TESTS_DIR = ROOT / "tests"
FIXTURES_DIR = TESTS_DIR / "fixtures"
QUERIES_DIR = TESTS_DIR / "queries"

# Decision 1 (docs/decisions/0001-open-decisions.md): SemOps placetime's pattern on semantechs.co.uk,
# one path segment per kind of term with the project name last. Everything that mints or queries IRIs
# reads it from here.
BASE = "https://www.semantechs.co.uk/ns/"

NS = {
    "ukv": BASE + "ontology/ukciv/",   # classes, dimension and measure properties
    "ukx": BASE + "taxonomy/ukciv/",   # code lists
    "ukd": BASE + "data/ukciv/",       # series, releases, versions, observations, areas, features
    "uksh": BASE + "shapes/ukciv/",    # SHACL shapes (catalogue, reference, manifest, invariants)
    "ukg": BASE + "graph/ukciv/",      # named graphs that are not version graphs
}

CATALOGUE_GRAPH = NS["ukg"] + "catalogue"
LATEST_GRAPH = NS["ukg"] + "latest"

PREFIXES = {
    **NS,
    "cube": "https://cube.link/",
    "meta": "https://cube.link/meta/",
    "dcat": "http://www.w3.org/ns/dcat#",
    "dct": "http://purl.org/dc/terms/",
    "foaf": "http://xmlns.com/foaf/0.1/",
    "geo": "http://www.opengis.net/ont/geosparql#",
    "gist": "https://w3id.org/semanticarts/ns/ontology/gist/",
    "owl": "http://www.w3.org/2002/07/owl#",
    "prov": "http://www.w3.org/ns/prov#",
    "qb": "http://purl.org/linked-data/cube#",
    "qudt": "http://qudt.org/schema/qudt/",
    "unit": "http://qudt.org/vocab/unit/",
    "cur": "http://qudt.org/vocab/currency/",
    "freq": "http://publications.europa.eu/resource/authority/frequency/",
    "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
    "rdfs": "http://www.w3.org/2000/01/rdf-schema#",
    "sh": "http://www.w3.org/ns/shacl#",
    "skos": "http://www.w3.org/2004/02/skos/core#",
    "spdx": "http://spdx.org/rdf/terms#",
    "xsd": "http://www.w3.org/2001/XMLSchema#",
    # placetime URIs (served by holos-server --placetime) for reference periods
    "year": "http://reference.data.gov.uk/id/year/",
    "month": "http://reference.data.gov.uk/id/month/",
    "instant": "http://reference.data.gov.uk/id/gregorian-instant/",
    "interval": "http://reference.data.gov.uk/id/gregorian-interval/",
}

# The last phase whose exit criteria are met (revised_proposal.md, section 12). Tests marked for a later
# phase are expected to fail; when a phase is done, raise this and remove nothing else.
COMPLETED_PHASE = 1

# Tests from a later phase that already pass, named by test function or by acceptance fixture. They are run
# as ordinary tests, so they must keep passing. Clear the set when COMPLETED_PHASE catches up.
AHEAD: set[str] = {
    # Phase 2, slice 2a (docs/phases/phase-2.md): derived figures
    "economy_district_gdp_per_head_2024",
    "people_district_growth_2021_2025",
    "people_district_median_age_mid_2025",
}

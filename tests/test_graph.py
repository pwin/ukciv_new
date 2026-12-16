"""Phase 1 exit criteria beyond the site's figures (revised_proposal.md, section 12): series behaviours,
revisions, the catalogue, the pinned consolidation and the invariants on missing values."""

from __future__ import annotations

import pytest

from ukciv_kg import build, config, graph, rdf

pytestmark = pytest.mark.phase(1)

UKD = config.NS["ukd"]
LATEST = config.LATEST_GRAPH


def one(store, query: str):
    rows = graph.select(store, query)
    assert len(rows) == 1, rows
    return rows[0]


def uk_gdp(store, source: str, year: int):
    return one(store, f"""
        SELECT ?obs ?value WHERE {{
          GRAPH <{source}> {{
            ?obs ukv:area <{UKD}area/K02000001> ; ukv:period year:{year} ; ukv:gdp ?value .
          }}
        }}""")


# Inside GRAPH, HOLOS 0.35 runs patterns in the order written, so a leading `?obs a cube:Observation` makes a
# query scan every observation; these queries lead with a selective pattern instead.

# --- revisions in a restating series (regional GDP) ---------------------------------------------------

def test_each_gdp_release_keeps_its_own_figure_for_2023(store):
    assert uk_gdp(store, f"{UKD}ons_gdp/1998to2023/v1", 2023)["value"] == 2_720_029_000_000
    assert uk_gdp(store, f"{UKD}ons_gdp/1998to2024/v1", 2023)["value"] == 2_752_164_000_000


def test_latest_takes_the_revised_figure_from_the_newer_release(store):
    row = uk_gdp(store, LATEST, 2023)
    assert row["value"] == 2_752_164_000_000
    assert row["obs"].startswith(f"{UKD}ons_gdp/1998to2024/v1/")


def test_the_older_gdp_release_contributes_nothing_to_latest(store):
    """Restating: the newer release has every key the older one has."""
    row = one(store, f"""
        SELECT (COUNT(?obs) AS ?n) WHERE {{
          GRAPH <{LATEST}> {{ ?obs a cube:Observation }}
          FILTER STRSTARTS(STR(?obs), "{UKD}ons_gdp/1998to2023/")
        }}""")
    assert row["n"] == 0


def test_published_extra_regio_is_kept_as_published(store):
    """The ONS publishes £25,140m; the site's £25,139m is a residual (see the acceptance fixture)."""
    row = one(store, (config.QUERIES_DIR / "extra_regio_gdp.rq").read_text())
    assert row["value"] == 25_140_000_000


# --- an adding series (ASHE) ----------------------------------------------------------------------------

def test_latest_pay_is_the_union_of_the_ashe_releases(store):
    rows = graph.select(store, f"""
        SELECT ?period (COUNT(?obs) AS ?n) (SAMPLE(?obs) AS ?some) WHERE {{
          GRAPH <{LATEST}> {{ ?obs ukv:medianGrossAnnualPayFullTime [] ; ukv:period ?period }}
        }} GROUP BY ?period""")
    by_year = {r["period"].rsplit("/", 1)[-1]: r for r in rows}
    assert sorted(by_year) == [str(y) for y in range(2002, 2027)]
    for y, r in by_year.items():
        assert r["n"] == 375, y   # 361 districts, 9 English regions, the UK and its 4 nations
        version = "provisional" if y == "2026" else "revised"
        assert r["some"].startswith(f"{UKD}ashe/{y}/{version}/"), r["some"]


def test_districts_have_ashe_figures_from_2008(store):
    rows = graph.select(store, f"""
        SELECT ?period (COUNT(?obs) AS ?n) WHERE {{
          GRAPH <{LATEST}> {{
            ?obs ukv:medianGrossAnnualPayFullTime ?v ; ukv:period ?period ; ukv:area ?d .
            ?d a ukv:LocalAuthorityDistrict .
            FILTER (DATATYPE(?v) != cube:Undefined)
          }}
        }} GROUP BY ?period""")
    years = {r["period"].rsplit("/", 1)[-1]: r["n"] for r in rows}
    assert min(years) == "2008"
    assert all(n > 300 for n in years.values())


# --- missing values ----------------------------------------------------------------------------------

def test_every_missing_value_has_a_status_and_none_is_zero(store):
    assert not graph.ask(store, f"""
        ASK {{ GRAPH <{LATEST}> {{
          ?obs a cube:Observation ; ?measure ?v .
          FILTER (isLiteral(?v) && DATATYPE(?v) = cube:Undefined)
          FILTER NOT EXISTS {{ ?obs ukv:status [] }}
        }} }}""")
    assert not graph.ask(store, f"""
        ASK {{ GRAPH <{LATEST}> {{
          ?obs a cube:Observation ; ukv:status [] ; ?measure ?v .
          FILTER (isNumeric(?v) && ?v = 0)
        }} }}""")


def test_northern_ireland_pay_is_missing_not_zero(store):
    row = one(store, f"""
        SELECT ?v ?status WHERE {{ GRAPH <{LATEST}> {{
          ?obs ukv:area <{UKD}area/N09000003> ; ukv:period year:2026 ;
               ukv:medianGrossAnnualPayFullTime ?v ; ukv:status ?status .
        }} }}""")
    assert row["v"] == ""
    assert row["status"] == config.NS["ukx"] + "status-missing"


def test_withheld_industry_figures_are_undefined_with_status(store):
    row = one(store, f"""
        SELECT (COUNT(?obs) AS ?n) WHERE {{ GRAPH <{LATEST}> {{
          ?obs ukv:industry [] ; ukv:status ukx:status-withheld ; ukv:gva ?v .
          FILTER (DATATYPE(?v) = cube:Undefined)
        }} }}""")
    assert row["n"] == 810   # the six districts' "[c]" cells, 1998 to 2024


# --- the catalogue ------------------------------------------------------------------------------------

def test_series_first_and_last_releases(store):
    rows = graph.select(store, """
        SELECT ?series ?first ?last FROM ukg:catalogue
        WHERE { ?series a dcat:DatasetSeries ; dcat:first ?first ; dcat:last ?last }""")
    got = {r["series"].rsplit("/", 1)[-1]: (r["first"].rsplit("/", 1)[-1], r["last"].rsplit("/", 1)[-1]) for r in rows}
    assert got == {"ashe": ("2002", "2026"), "ons_gdp": ("1998to2023", "1998to2024"), "ons_mye": ("mid-2025",) * 2,
                   "ons_boundaries": ("2024-12",) * 2, "ttwa": ("2011",) * 2}


def test_the_catalogue_states_its_licence_and_every_series_its_own(store):
    """Decision 10: ukciv's own additions are CC BY 4.0; each series keeps its publisher's licence."""
    rows = graph.select(store, """
        SELECT ?series ?licence ?own FROM ukg:catalogue WHERE {
          ?catalogue a dcat:Catalog ; dct:license ?own ; dcat:dataset ?series .
          ?series dct:license ?licence ; ukv:attributionStatement [] .
        }""")
    assert {r["own"] for r in rows} == {"https://creativecommons.org/licenses/by/4.0/"}
    assert len(rows) == 5
    assert {r["licence"] for r in rows} == {"http://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/"}


def test_every_cube_in_the_catalogue_counts_its_observations(store):
    rows = graph.select(store, """
        SELECT ?cube ?n ?g WHERE {
          GRAPH ukg:catalogue { ?v dct:hasPart ?cube . ?cube ukv:observationCount ?n }
          BIND (?v AS ?g)
        }""")
    # ASHE years; MYE (totals, by age, land area, density); GDP 1998to2023 (gdp, per head);
    # GDP 1998to2024 (gdp, per head, gva, gva by industry)
    assert len(rows) == 25 + 4 + 2 + 4
    for r in rows:
        actual = one(store, f"""SELECT (COUNT(?o) AS ?n) WHERE {{ GRAPH <{r['g']}> {{
                                  <{r['cube']}/observations> cube:observation ?o }} }}""")["n"]
        assert actual == int(r["n"]), r["cube"]


# --- the pinned consolidation -------------------------------------------------------------------------

SITE = f"{UKD}consolidation/site-2026-12-07/phase-1"


def test_site_consolidation_answers_from_its_imports_only(store):
    rows = build.query_consolidation(store, SITE, f"""
        SELECT ?period ?value WHERE {{
          ?obs ukv:area <{UKD}area/K02000001> ; ukv:period ?period ; ukv:medianGrossAnnualPayFullTime ?value .
        }}""")
    assert [r.to_dict()["period"] for r in rows] == ["http://reference.data.gov.uk/id/year/2026"]
    rows = build.query_consolidation(store, SITE, f"""
        SELECT ?value WHERE {{ ?obs ukv:area <{UKD}area/K02000001> ; ukv:period year:2024 ; ukv:gdp ?value }}""")
    assert [r.to_dict()["value"] for r in rows] == [2_884_006_000_000]


def _catalogue_nt(store) -> str:
    return "".join(t + " .\n" for t in store.query(
        f"CONSTRUCT {{ ?s ?p ?o }} WHERE {{ GRAPH <{config.CATALOGUE_GRAPH}> {{ ?s ?p ?o }} }}"))


def _manifest(imports: list[str]) -> str:
    g = rdf.Graph("x")
    c = f"{UKD}consolidation/test"
    g.add(c, "rdf:type", "owl:Ontology")
    g.add(c, "rdf:type", "ukv:Consolidation")
    g.add(c, "owl:versionIRI", f"{c}/1")
    g.add(c, "dct:title", rdf.lit("test", lang="en"))
    for i in imports:
        g.add(c, "owl:imports", f"{UKD}{i}")
    return g.text()


def test_the_site_manifest_passes(store):
    build.check_manifests(build.manifests_text(), _catalogue_nt(store))


@pytest.mark.parametrize("imports, message", [
    (["ons_gdp/1998to2023/v1", "ons_gdp/1998to2024/v1"], "which both cover"),
    (["ashe/2026/provisional", "ashe/2026"], "not a version in the catalogue"),
    (["ashe/2026/provisional", "ashe/2027/provisional"], "not a version in the catalogue"),
])
def test_consolidation_rules_reject_a_bad_manifest(store, imports, message):
    from ukciv_kg.validate import ValidationFailed
    with pytest.raises(ValidationFailed) as failed:
        build.check_manifests(_manifest(imports), _catalogue_nt(store))
    assert any(message in line for line in failed.value.lines), failed.value.lines


def test_consolidation_rules_allow_adding_releases(store):
    build.check_manifests(_manifest(["ashe/2025/revised", "ashe/2026/provisional"]), _catalogue_nt(store))


def test_consolidation_rules_reject_two_versions_of_one_release(store):
    """No release has two versions yet, so the catalogue is given a second version of ASHE 2026."""
    from ukciv_kg.validate import ValidationFailed
    extra = rdf.Graph("x")
    extra.add(f"{UKD}ashe/2026", "dcat:hasVersion", f"{UKD}ashe/2026/revised")
    with pytest.raises(ValidationFailed) as failed:
        build.check_manifests(_manifest(["ashe/2026/provisional", "ashe/2026/revised"]),
                              _catalogue_nt(store) + extra.text())
    assert any("two versions of the release" in line for line in failed.value.lines), failed.value.lines


def test_consolidation_rules_reject_two_editions_of_a_reference_series(store):
    from ukciv_kg.validate import ValidationFailed
    extra = rdf.Graph("x")
    extra.add(f"{UKD}ttwa/2021", "dcat:inSeries", f"{UKD}ttwa")
    extra.add(f"{UKD}ttwa/2021", "dcat:hasVersion", f"{UKD}ttwa/2021/v1")
    with pytest.raises(ValidationFailed) as failed:
        build.check_manifests(_manifest(["ttwa/2011/v1", "ttwa/2021/v1"]), _catalogue_nt(store) + extra.text())
    assert any("two editions of the reference series" in line for line in failed.value.lines), failed.value.lines


# --- cube.link's own profile (revised_proposal.md, section 8) -----------------------------------------

def test_every_version_passes_cube_links_basic_profile(store):
    """Zazuko's basic-cube-constraint runs on the SemOps engine and every version graph passes it. (Their
    standalone profile asks for LINDAS's schema.org metadata and cube:observedBy, which is decision 7.)"""
    from ukciv_kg import validate
    profile = validate.cube_link_profile("basic-cube-constraint")
    versions = [r["v"] for r in graph.select(store, "SELECT DISTINCT ?v FROM ukg:catalogue WHERE { ?v dct:hasPart [] }")]
    assert len(versions) == 28   # 25 ASHE years, MYE, two GDP releases
    for v in versions:
        data = "".join(t + " .\n" for t in store.query(f"CONSTRUCT {{ ?s ?p ?o }} WHERE {{ GRAPH <{v}> {{ ?s ?p ?o }} }}"))
        validate.check(profile, data, v)


# --- where each cube came from, and the derived figures (Phase 2, slice 2a) -------------------------------

def test_every_cube_names_the_files_it_was_made_from(store):
    rows = graph.select(store, """
        SELECT ?cube (COUNT(?file) AS ?n) WHERE { GRAPH ukg:catalogue {
          ?version dct:hasPart ?cube ; dcat:distribution ?file .
          ?cube prov:wasDerivedFrom ?file .
        } } GROUP BY ?cube""")
    n = {r["cube"].split("/ukciv/", 1)[1]: r["n"] for r in rows}
    assert len(n) == 35
    assert n["ons_gdp/1998to2024/v1/cube/gva-by-industry"] == 12   # one workbook per ITL1 region
    assert n["ons_gdp/1998to2024/v1/cube/gdp"] == 2                # the ITL and the local authority workbooks
    assert n["ashe/2026/provisional/cube/pay"] == 1


def test_the_age_groups_add_up_to_the_totals(store):
    # Two queries compared here: joining the two cubes inside GRAPH is very slow in HOLOS 0.35 (item 1).
    ages = graph.select(store, f"""
        SELECT ?area (SUM(?n) AS ?sum) WHERE {{ GRAPH ukg:latest {{
          <{UKD}ons_mye/cube/population-by-age/latest> cube:observation ?obs .
          ?obs ukv:area ?area ; ukv:population ?n .
        }} }} GROUP BY ?area""")
    totals = graph.select(store, f"""
        SELECT ?area ?total WHERE {{ GRAPH ukg:latest {{
          <{UKD}ons_mye/cube/population/latest> cube:observation ?t .
          ?t ukv:period instant:2025-06-30T00:00:00 ; ukv:area ?area ; ukv:population ?total .
        }} }}""")
    assert len(ages) == 375
    assert {r["area"]: r["sum"] for r in ages} == {r["area"]: r["total"] for r in totals}


def test_derived_figures_say_how_and_from_what(store):
    """Every derived observation names the published observations it came from, and each derived cube has a
    plan whose stored query still runs and returns its inputs."""
    assert not graph.ask(store, """ASK { GRAPH ukg:derived {
        ?obs ukv:period [] . FILTER NOT EXISTS { ?obs prov:wasDerivedFrom [] } } }""")
    assert not graph.ask(store, """ASK {
        GRAPH ukg:derived { ?obs ukv:period [] ; prov:wasDerivedFrom ?source }
        FILTER NOT EXISTS { GRAPH ukg:latest { ?set cube:observation ?source } } }"""), "a source isn't published"
    plans = graph.select(store, """SELECT ?cube ?query ?definition WHERE { GRAPH ukg:derived {
        ?cube prov:wasGeneratedBy/prov:qualifiedAssociation/prov:hadPlan ?plan .
        ?plan ukv:derivationQuery ?query ; skos:definition ?definition } }""")
    assert {r["cube"].rsplit("/", 1)[1] for r in plans} == {"gdp-per-head", "population-growth", "median-age"}
    for r in plans:
        assert graph.select(store, r["query"]), r["cube"]


def test_derived_and_published_gdp_per_head_differ_only_by_population(store):
    """The ONS's GDP per head uses the population estimates of its day; the derived one the latest. In the
    1998to2023 release Northern Ireland's 2023 figures were suppressed, pending those estimates."""
    rows = graph.select(store, f"""SELECT ?v ?status WHERE {{
        GRAPH <{UKD}ons_gdp/1998to2023/v1> {{
          ?obs ukv:area <{UKD}area/N09000003> ; ukv:period year:2023 ; ukv:gdpPerHead ?v ; ukv:status ?status }} }}""")
    assert rows == [{"v": "", "status": config.NS["ukx"] + "status-suppressed"}]
    derived = one(store, f"""SELECT ?v WHERE {{ GRAPH ukg:derived {{
        ?obs ukv:area <{UKD}area/N09000003> ; ukv:period year:2023 ; ukv:gdpPerHead ?v }} }}""")
    assert isinstance(derived["v"], int) and derived["v"] > 0


def test_city_of_london_growth_is_not_derived(store):
    """The site's growth method gives no value beyond a quarter either way; the City of London grew by 80%."""
    row = one(store, f"""SELECT ?v ?status WHERE {{ GRAPH ukg:derived {{
        ?obs ukv:area <{UKD}area/E09000001> ; ukv:populationGrowth ?v ; ukv:status ?status }} }}""")
    assert row == {"v": "", "status": config.NS["ukx"] + "status-not-derived"}

"""The fixtures are up to date with the vendored site data, and that data is consistent with itself."""

import json

from ukciv_kg import oracle
from ukciv_kg import config as kg_config


def _expected(name):
    return json.loads((oracle.OUT_DIR / f"{name}.json").read_text(encoding="utf-8"))["expected"]


def test_fixtures_are_up_to_date():
    assert oracle.check() == [], "run `uv run ukciv-kg oracle`"


def test_every_fixture_has_a_query():
    for spec in oracle.SPECS:
        assert (kg_config.QUERIES_DIR / spec.query).exists() or spec.pending, spec.query


def test_spec_names_are_unique():
    names = [s.name for s in oracle.SPECS]
    assert len(names) == len(set(names))


def test_figures_quoted_in_the_proposal():
    assert _expected("fixed_uk_population_mid_2025") == 69_483_939
    assert _expected("fixed_uk_gdp_2024") == 2_884_006_000_000
    assert _expected("fixed_district_count") == 361
    assert _expected("fixed_region_count") == 12
    assert _expected("fixed_ttwa_count") == 228
    assert _expected("fixed_ttwa_metro_count") == 147


def test_site_extra_regio_is_uk_less_regions():
    """The site derives Extra-Regio as the residual, so on the site's figures this is exact. (On the ONS's
    published figures it is £1m over: Extra-Regio is published as £25,140m.)"""
    assert _expected("fixed_regions_gdp_2024_sum") + _expected("fixed_extra_regio_gdp_2024") == _expected("fixed_uk_gdp_2024")


def test_districts_meet_regions_within_ons_rounding():
    gap = abs(_expected("fixed_regions_gdp_2024_sum") - _expected("fixed_districts_gdp_2024_sum"))
    assert gap <= 361 * 500_000      # each district rounded to £1m


def test_missing_figures_stay_missing():
    pay = _expected("housing_district_pay_2026")
    northern_ireland = {code: v for code, v in pay.items() if code.startswith("N09")}
    assert northern_ireland and all(v is None for v in northern_ireland.values())
    assert 0 not in pay.values()


def test_site_median_ages_leave_out_the_over_90s():
    """The site's published median ages are exactly the median without residents aged 90 and over (its code
    reads a '90+' column that the ONS workbook calls '90 and over'). If the site fixes this, this test fails
    and the median-age fixture can go back to the site's own figures."""
    import pytest
    try:
        without = oracle.median_ages(oldest_column="90+")
    except FileNotFoundError as e:
        pytest.skip(str(e))
    site_values = oracle._by_district("median_age")
    assert without == site_values
    full = oracle.median_ages()
    assert all(full[c] > without[c] for c in without)

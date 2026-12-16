"""The site's code is vendored at the pinned version, unchanged."""

from ukciv_kg import vendor


def test_vendored_tree_matches_pin():
    assert vendor.verify() == []


def test_pin_keeps_the_licence_and_the_data():
    record = vendor.FILES_RECORD.read_text(encoding="utf-8")
    for path in ("LICENSE", "docs/DATA_CONTRACTS.md", "web/data/sources.json", "pipeline/sources/ashe.py"):
        assert f'"path": "{path}"' in record


def test_no_us_code_is_vendored():
    assert not (vendor.TARGET_DIR / "pipeline" / "sources" / "us").exists()

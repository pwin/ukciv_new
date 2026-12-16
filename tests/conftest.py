import pytest

from ukciv_kg import config as kg_config
from ukciv_kg import graph


def pytest_collection_modifyitems(config, items):
    """Tests for a phase not yet complete are expected to fail (strictly: a pass is reported), except those
    in config.AHEAD, which are done early and must pass."""
    for item in items:
        marker = item.get_closest_marker("phase")
        name = item.callspec.id if hasattr(item, "callspec") else item.originalname
        if name in kg_config.AHEAD:
            continue   # done ahead of its phase: it must pass
        if marker and marker.args[0] > kg_config.COMPLETED_PHASE:
            item.add_marker(pytest.mark.xfail(
                strict=True,
                reason=f"needs the phase {marker.args[0]} graph; completed phase is {kg_config.COMPLETED_PHASE}",
            ))


@pytest.fixture(scope="session")
def store():
    return graph.open_store()

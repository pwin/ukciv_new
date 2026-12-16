"""The ukciv ontology and taxonomy pass SemOps' ontology quality checks with gist loaded (revised_proposal.md,
section 8): no finding beyond those gist 14.1.0 has on its own."""

from __future__ import annotations

import semops_system as so

from ukciv_kg import config, validate

ONTOLOGY = [str(config.ROOT / "ontology" / f) for f in ("ukciv.ttl", "ukciv-taxonomy.ttl")]


def _key(f: dict) -> tuple:
    return f["check_id"], f["focus_node"], f.get("path"), f.get("value")


def test_ukciv_adds_no_findings_to_gists_own():
    gist = str(validate.gist())
    baseline = {_key(f) for f in so.check(gist)["findings"]}
    result = so.check(gist, *ONTOLOGY)
    assert result["complete"]
    new = [f"{f['check_id']} {f['severity']} {f['focus_node']}: {f['message']}"
           for f in result["findings"] if _key(f) not in baseline]
    assert not new, "\n".join(new)

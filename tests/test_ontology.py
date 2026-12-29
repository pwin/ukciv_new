"""The ukciv ontology and taxonomy pass SemOps' ontology quality checks with gist loaded (revised_proposal.md,
section 8): no finding beyond those gist 14.1.0 has on its own."""

from __future__ import annotations

import semops_system as so

from ukciv_kg import config, validate

ONTOLOGY = [str(config.ROOT / "ontology" / f) for f in ("ukciv.ttl", "ukciv-taxonomy.ttl")]
UKV = "https://www.semantechs.co.uk/ns/ontology/ukciv/"

# From SemOps System 0.36.0, `semops check` runs the OWL 2 profile checks, REA-010 to REA-012: Info findings
# that say which profiles an ontology is outside, and why. gist is outside EL, QL and RL on its own. ukciv
# adds one reason of its own: attributionStatement's range is rdf:langString, a statement that comes in
# several languages, which OWL 2 DL has and the three profiles leave out. That one is expected; any other
# finding, a profile finding included, is new.
EXPECTED = {(check, f"{UKV}attributionStatement") for check in ("REA-010", "REA-011", "REA-012")}


def _key(f: dict) -> tuple:
    return f["check_id"], f["focus_node"], f.get("path"), f.get("value")


def test_ukciv_adds_no_findings_to_gists_own():
    gist = str(validate.gist())
    baseline = {_key(f) for f in so.check(gist)["findings"]}
    result = so.check(gist, *ONTOLOGY)
    assert result["complete"]
    new = [f"{f['check_id']} {f['severity']} {f['focus_node']}: {f['message']}"
           for f in result["findings"]
           if _key(f) not in baseline and (f["check_id"], f["focus_node"]) not in EXPECTED]
    assert not new, "\n".join(new)

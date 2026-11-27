import copy
from pathlib import Path

import pytest
import yaml

import privet

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / "examples" / "northwind-coaching.privet.yaml"


def ex():
    return yaml.safe_load(EX.read_text())


def test_baseline_catalog_conforms():
    c = privet.baseline()
    assert len(c.classes) >= 30
    groups = {cl["group"] for cl in c.classes.values()}
    assert groups == {"personal", "special", "credential", "confidential"}
    # every GDPR Art. 9 class is restricted and blocked by default
    for cid, cl in c.classes.items():
        if cid.startswith("special."):
            assert cl["sensitivity"] == "restricted"


def test_example_model_conforms():
    assert privet.validate(EX) == []


def test_default_rules_and_overrides():
    m = privet.Model(EX)
    assert m.action("personal.email", "internal") == "allow"
    assert m.action("personal.email", "external_ai") == "pseudonymize"     # confidential -> handling
    assert m.action("personal.email", "public") == "block"
    assert m.action("credential.secret", "internal") == "redact"           # restricted -> handling
    assert m.action("special.health", "partner") == "block"
    assert m.action("org.coachee_notes", "internal") == "pseudonymize"     # override
    assert m.action("org.coachee_notes", "external_ai") == "block"         # concept tightened to restricted
    assert privet.strictest_action(["allow", "redact", "review"]) == "review"


def test_field_profile_takes_the_strictest_class():
    m = privet.Model(EX)
    f = {"name": "x", "classes": [{"class": "personal.email", "confidence": 1, "status": "proposed"},
                                  {"class": "credential.secret", "confidence": 1, "status": "proposed"}]}
    assert m.field_profile(f) == ("restricted", "redact")


@pytest.mark.parametrize("mutate, message", [
    (lambda d: d["concepts"].__setitem__(0, dict(d["concepts"][0], sensitivity="public")), "sensitivity lower"),
    (lambda d: d["concepts"].__setitem__(0, dict(d["concepts"][0], extends="personal.nope")), "unknown class"),
    (lambda d: d["sources"][0].__setitem__("locator", "postgresql://bob:hunter2@db/crm"), "credentials"),
    (lambda d: d["identifiers"][0].__setitem__("pattern", "CE-[0-9"), "invalid pattern"),
    (lambda d: d["sources"][0]["datasets"][0]["fields"][0].__setitem__("identifier", "nope"), "unknown identifier"),
    (lambda d: d.__setitem__("colour", "blue"), "Additional properties"),
])
def test_invalid_models_are_rejected(mutate, message):
    d = copy.deepcopy(ex())
    mutate(d)
    errs = privet.validate(d)
    assert errs and any(message in e for e in errs), errs


def test_evidence_cannot_carry_values_by_schema():
    d = ex()
    d["sources"][0]["datasets"][0]["fields"][1]["classes"][0]["evidence"][0]["value"] = "Jane Doe"
    assert privet.validate(d)


def test_industry_presets():
    p = privet.presets()
    assert len(p) == 15 and privet.validate(ROOT / "presets" / "industries.preset.yaml") == []
    assert privet.preset_for_naics("622110")["id"] == "healthcare"
    assert "special.health" in p["healthcare"]["focus_classes"]
    assert privet.preset_for_naics("999999")["id"] == "generic"

from __future__ import annotations

import pytest

from conftest import make_formula
from xenoblx.models import Severity
from xenoblx.observe import load_rules, observe_formula, rule_usability_fixtures


def test_rule_engine_returns_observations_not_scores(serum) -> None:
    observations = observe_formula(serum)
    assert isinstance(observations, list)


def test_serum_within_rules(serum) -> None:
    observations = observe_formula(serum)
    assert all(o.severity.value in {"info", "low"} for o in observations), [o.rule_id for o in observations]


def test_retinol_plus_vitamin_c_triggers(db) -> None:
    formula = make_formula(("Retinol", 0.3), ("Ascorbic Acid", 10.0), ph=3.5)
    observations = observe_formula(formula, db=db)
    ids = {o.rule_id for o in observations}
    assert "SKIN-001" in ids


def test_benzoyl_peroxide_plus_retinol_is_critical(db) -> None:
    formula = make_formula(("Retinol", 0.3), ("Benzoyl Peroxide", 5.0), ph=6.0)
    observations = observe_formula(formula, db=db)
    severe = [o for o in observations if o.rule_id == "SKIN-004"]
    assert severe and severe[0].severity == Severity.CRITICAL


def test_salicylic_above_regulatory_limit(db) -> None:
    formula = make_formula(("Water", 95.0), ("Salicylic Acid", 3.0), ph=3.8)
    observations = observe_formula(formula, db=db)
    assert any(o.severity == Severity.REGULATORY for o in observations)


def test_total_pct_above_100(db) -> None:
    formula = make_formula(("Water", 60.0), ("Glycerin", 60.0), ph=6.0)
    observations = observe_formula(formula, db=db)
    assert any(o.rule_id == "SKIN-025" for o in observations)


def test_observations_carry_source_and_confidence(db) -> None:
    formula = make_formula(("Retinol", 0.5), ("Benzoyl Peroxide", 5.0), ph=6.0)
    for obs in observe_formula(formula, db=db):
        assert obs.source
        assert 0.0 <= obs.confidence <= 1.0


def test_substructure_extraction(db) -> None:
    formula = make_formula(("Retinol", 0.5), ("Benzoyl Peroxide", 5.0), ph=6.0)
    observations = observe_formula(formula, db=db)
    assert observations


def test_every_rule_has_friendly_message_fixture(db) -> None:
    fixtures = rule_usability_fixtures(db=db)
    rules = load_rules()
    missing = [r.id for r in rules if r.id not in fixtures]
    assert not missing, f"rules without fixture: {missing}"
    for rid, obs in fixtures.items():
        assert obs.rule_id == rid
        assert len(obs.message) > 10
        assert obs.rationale


def test_malformed_rule_raises_clear_error(db) -> None:
    from xenoblx.models import Rule

    bad = Rule(id="BAD-1", severity=Severity.LOW, when={"kind": "unknown_kind"}, message="x", source="s")
    formula = make_formula(("Water", 100.0), ph=6.0)
    with pytest.raises(ValueError, match="unknown_kind"):
        observe_formula(formula, rules=[bad], db=db)


def test_ingredient_any_condition(db) -> None:
    rules = {r.id: r for r in load_rules()}
    formula = make_formula(("Retinol", 0.3), ("Mandelic Acid", 5.0), ph=6.0)
    observations = observe_formula(formula, rules=[rules["SKIN-002"]], db=db)
    assert observations

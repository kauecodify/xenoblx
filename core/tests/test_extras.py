from __future__ import annotations

from conftest import make_formula
from xenoblx.adapters.openmix import export_openmix_rules, import_openmix_rules
from xenoblx.extras import (
    anvisa_export,
    compare_formulas,
    cost_quote,
    environmental_footprint,
    fetch_open_beauty_facts,
)
from xenoblx.observe import load_rules, observe_formula
from xenoblx.suggest import probabilistic_suggestions


def test_openmix_round_trip_preserves_rules(tmp_path) -> None:
    rules = load_rules()[:5]
    exported = export_openmix_rules(rules)
    path = tmp_path / "openmix.yaml"
    path.write_text(exported, encoding="utf-8")
    imported = import_openmix_rules(path)
    assert len(imported) == len(rules)
    assert {r.id for r in imported} == {r.id for r in rules}


def test_suggestions_are_separate_from_observations(db) -> None:
    formula = make_formula(("Water", 90.0), ("Retinol", 2.0), ph=6.0)
    suggestions = probabilistic_suggestions(formula, db=db)
    observations = observe_formula(formula, db=db)
    assert suggestions
    assert all(s.confidence <= 0.5 for s in suggestions)
    assert all(hasattr(o, "engine") for o in observations)


def test_footprint_estimate(serum) -> None:
    fp = environmental_footprint(serum, batch_kg=1.0)
    assert fp["co2e_kg"] > 0
    assert fp["water_l"] > 0
    assert "estimativa" in fp["disclaimer"].lower()


def test_cost_quote_picks_best_supplier(serum) -> None:
    quote = cost_quote(serum)
    assert len(quote["quotes"]) == 2
    assert quote["best"] is not None
    prices = [q["total"] for q in quote["quotes"] if q["total"] > 0]
    assert quote["best"]["total"] == min(prices)


def test_anvisa_export_structure(serum) -> None:
    data = anvisa_export(serum)
    assert data["documento"] == "export-anvisa-v1"
    assert data["componentes"]
    first = data["componentes"][0]
    assert {"inci", "funcao", "concentracao_pct"} <= set(first)


def test_compare_formulas(db) -> None:
    a = make_formula(("Water", 90.0), ("Niacinamide", 5.0), ph=6.0)
    b = make_formula(("Water", 90.0), ("Niacinamide", 10.0), ("Retinol", 0.3), ph=6.0)
    result = compare_formulas(a, b, db=db)
    assert result["only_in_b"] == ["Retinol"]
    assert result["pct_changed"]
    assert result["rules_only_in_b"]


def test_open_beauty_facts_graceful() -> None:
    result = fetch_open_beauty_facts("shampoo")
    assert "source" in result

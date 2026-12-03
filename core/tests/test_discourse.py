from __future__ import annotations

from conftest import make_formula
from xenoblx.discourse import build_report
from xenoblx.observe import observe_formula
from xenoblx.predict import predict_stability


def test_report_has_three_plain_sections(serum) -> None:
    text = build_report(serum)
    assert "O que foi visto" in text
    assert "O que esperavamos" in text
    assert "Onde discordam" in text
    assert "Limitacoes" in text


def test_report_is_self_explanatory_for_non_expert(db) -> None:
    formula = make_formula(("Water", 90.0), ("Retinol", 0.5), ("Benzoyl Peroxide", 5.0), ph=6.0)
    text = build_report(formula, db=db)
    assert "SKIN-004" in text
    assert "confianca" in text.lower()
    assert "aviso" in text.lower()


def test_report_lists_components_with_source(serum) -> None:
    text = build_report(serum)
    assert "Niacinamide" in text
    assert "curated" in text


def test_report_without_observations(db) -> None:
    from conftest import make_formula

    formula = make_formula(
        ("Water", 94.5, "water"), ("Glycerin", 5.0, "water"), ("Phenoxyethanol", 0.5, "water"), ph=6.5
    )
    text = build_report(formula, db=db)
    assert "Nenhuma divergencia" in text
    assert "Nenhuma regra foi acionada" in text


def test_report_with_stability_and_suggestions(db) -> None:
    formula = make_formula(("Water", 50.0), ("Squalane", 50.0))
    observations = observe_formula(formula, db=db)
    stability = predict_stability(formula, db=db)
    text = build_report(formula, observations, stability, [], db=db)
    assert "estabilidade" in text.lower()

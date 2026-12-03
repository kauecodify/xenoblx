from __future__ import annotations

from conftest import make_formula
from xenoblx.predict import predict_stability


def test_single_phase_report(serum) -> None:
    report = predict_stability(serum)
    assert report.model
    assert report.model_version
    assert report.risk == "single-phase"
    assert report.limitations


def test_two_phase_distance(db) -> None:
    formula = make_formula(("Water", 50.0, "water"), ("Squalane", 50.0, "oil"))
    report = predict_stability(formula, db=db)
    assert report.phases
    assert len(report.phases) == 2
    assert report.phase_distance is not None
    assert report.phase_distance > 10
    assert report.risk in {"high", "very high"}


def test_miscible_mixture_low_risk(db) -> None:
    formula = make_formula(("Water", 50.0, "water"), ("Glycerin", 50.0, "water"))
    report = predict_stability(formula, db=db)
    assert report.risk in {"low", "single-phase"}
    assert report.risk_score <= 0.5


def test_report_declares_model_limits_and_disclaimer(serum) -> None:
    report = predict_stability(serum)
    assert "xenoblx" in report.model
    assert len(report.limitations) >= 3
    assert "estabilidade" in report.disclaimer.lower()


def test_heavy_sim_flag_is_honest(db) -> None:
    formula = make_formula(("Water", 50.0, "water"), ("Squalane", 50.0, "oil"))
    report = predict_stability(formula, db=db, heavy_sim=True)
    assert any("heavy-sim" in lim for lim in report.limitations)

"""Usability tests mapped 1:1 to USABILITY.md Fase 1 checkpoints."""

from __future__ import annotations

import subprocess
import sys

from xenoblx.discourse import build_report
from xenoblx.observe import load_rules, observe_formula, rule_usability_fixtures
from xenoblx.predict import predict_stability
from xenoblx.resolve import descriptor_explanations, resolve_inci


def test_checkpoint_resolve_three_commands_with_plain_descriptors(db) -> None:
    ing = resolve_inci("Niacinamide", db=db)
    assert ing.descriptors is not None
    explanations = descriptor_explanations()
    assert set(explanations) >= {"mw", "logp", "tpsa", "hbd", "hba"}
    result = subprocess.run(
        [sys.executable, "-m", "xenoblx.cli", "resolve", "Niacinamide", "--show-descriptors", "--explain-descriptors"],
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert result.returncode == 0
    assert result.stdout.count("\n") >= 5


def test_checkpoint_every_rule_fixture_and_plain_language(db) -> None:
    fixtures = rule_usability_fixtures(db=db)
    rules = load_rules()
    assert len(fixtures) == len(rules)
    for rule in rules:
        obs = fixtures[rule.id]
        assert obs.message == rule.message
        assert rule.rationale


def test_checkpoint_stability_report_declares_model_and_limits(serum) -> None:
    report = predict_stability(serum)
    assert report.model and report.model_version
    assert 0.0 < report.confidence <= 1.0
    assert report.limitations
    assert report.disclaimer


def test_checkpoint_optimization_reproducible_from_export(db) -> None:
    from conftest import make_formula
    from xenoblx.optimize import OptimizationSpace, optimize_formula, run_to_yaml

    base = make_formula(("Water", 85.0), ("Phenoxyethanol", 0.8), ph=6.0)
    space = [OptimizationSpace(inci="Niacinamide", pct_min=2.0, pct_max=6.0)]
    run = optimize_formula(base, space, n_trials=8, seed=42, top_n=1, db=db)
    import yaml

    payload = yaml.safe_load(run_to_yaml(run))
    assert payload["seed"] == 42 and payload["n_trials"] == 8
    assert payload["rules_version"] and payload["ingredients_version"]
    replay = optimize_formula(base, space, n_trials=payload["n_trials"], seed=payload["seed"], top_n=1, db=db)
    assert replay.results[0].formula.components == run.results[0].formula.components


def test_checkpoint_report_one_sentence_explanation(db) -> None:
    from conftest import make_formula

    alert = make_formula(
        ("Water", 90.0, "water"), ("Retinol", 0.5, "water"), ("Benzoyl Peroxide", 5.0, "water"), ph=6.0
    )
    text = build_report(alert, db=db)
    for section in ["O que foi visto", "O que esperavamos", "Onde discordam"]:
        assert section in text
    assert "SKIN-004" in text
    assert len([line for line in text.splitlines() if line.startswith("- **SKIN-004")]) == 1


def test_checkpoint_probabilistic_layer_separate(db) -> None:
    from conftest import make_formula
    from xenoblx.suggest import probabilistic_suggestions

    formula = make_formula(("Water", 90.0), ("Retinol", 2.0), ph=6.0)
    suggestions = probabilistic_suggestions(formula, db=db)
    observations = observe_formula(formula, db=db)
    assert all(o.engine == "xenoblx-rules" for o in observations)
    assert all("probabilistica" in s.disclaimer.lower() or "baixa" in s.disclaimer.lower() for s in suggestions)

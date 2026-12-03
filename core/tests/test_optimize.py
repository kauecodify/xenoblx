from __future__ import annotations

import csv
import io

import yaml

from conftest import make_formula
from xenoblx.models import OptimizationWeights
from xenoblx.optimize import OptimizationSpace, optimize_formula, run_to_csv, run_to_yaml


def test_optimization_reproducible_from_export(db) -> None:
    base = make_formula(("Water", 80.0), ("Phenoxyethanol", 0.8), ph=6.0)
    space = [
        OptimizationSpace(inci="Niacinamide", pct_min=2.0, pct_max=6.0),
        OptimizationSpace(inci="Glycerin", pct_min=3.0, pct_max=8.0),
    ]
    weights = OptimizationWeights()
    run_a = optimize_formula(base, space, weights=weights, n_trials=12, seed=42, top_n=3, db=db)
    run_b = optimize_formula(base, space, weights=weights, n_trials=12, seed=42, top_n=3, db=db)
    assert run_a.seed == run_b.seed == 42
    assert run_a.results[0].formula.components == run_b.results[0].formula.components
    assert abs(run_a.results[0].objective - run_b.results[0].objective) < 1e-9


def test_export_yaml_has_reproducibility_payload(db) -> None:
    base = make_formula(("Water", 80.0), ("Phenoxyethanol", 0.8), ph=6.0)
    space = [OptimizationSpace(inci="Niacinamide", pct_min=2.0, pct_max=6.0)]
    run = optimize_formula(base, space, n_trials=8, seed=7, top_n=2, db=db)
    payload = yaml.safe_load(run_to_yaml(run))
    for key in ["seed", "n_trials", "sampler", "weights", "rules_version", "ingredients_version", "xenoblx_version"]:
        assert key in payload
    assert payload["seed"] == 7


def test_export_csv(db) -> None:
    base = make_formula(("Water", 80.0), ph=6.0)
    space = [OptimizationSpace(inci="Niacinamide", pct_min=2.0, pct_max=6.0)]
    run = optimize_formula(base, space, n_trials=8, seed=7, top_n=2, db=db)
    rows = list(csv.DictReader(io.StringIO(run_to_csv(run))))
    assert len(rows) == 2
    assert "formula" in rows[0]


def test_top_results_sorted(db) -> None:
    base = make_formula(("Water", 80.0), ("Phenoxyethanol", 0.8), ph=6.0)
    space = [OptimizationSpace(inci="Niacinamide", pct_min=2.0, pct_max=8.0)]
    run = optimize_formula(base, space, n_trials=15, seed=1, top_n=4, db=db)
    objectives = [r.objective for r in run.results]
    assert objectives == sorted(objectives, reverse=True)

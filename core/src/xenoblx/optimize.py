"""`optimize` layer: reproducible multiobjective optimization with Optuna."""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass

import optuna
import yaml

from .models import (
    Component,
    Formula,
    Observation,
    OptimizationRecord,
    OptimizationRun,
    OptimizationWeights,
    Rule,
)
from .observe import load_rules, load_rules_version, observe_formula
from .predict import predict_stability
from .resolve import INGREDIENTS_VERSION, IngredientDatabase, load_database

optuna.logging.set_verbosity(optuna.logging.WARNING)


@dataclass
class OptimizationSpace:
    """Which components may vary and within which bounds."""

    inci: str
    pct_min: float
    pct_max: float
    phase: str = "water"

    def to_yaml_dict(self) -> dict[str, object]:
        return {"inci": self.inci, "pct_min": self.pct_min, "pct_max": self.pct_max, "phase": self.phase}


def _objective_score(
    formula: Formula,
    weights: OptimizationWeights,
    db: IngredientDatabase,
    observations: list[Observation],
) -> tuple[float, dict[str, float]]:
    severity_penalty = {"info": 0.0, "low": 0.5, "medium": 1.5, "high": 4.0, "critical": 10.0, "regulatory": 8.0}
    rule_adherence = 1.0 / (1.0 + sum(severity_penalty.get(o.severity.value, 1.0) for o in observations))

    stability = predict_stability(formula, db=db)
    stability_score = 1.0 - stability.risk_score

    efficacy = 0.0
    cost = 0.0
    for comp in formula.components:
        ing = db.get(comp.inci)
        if ing is None:
            continue
        share = comp.pct / 100.0
        efficacy += share * (1.0 if ing.category in {"active", "antioxidant", "uv_filter", "humectant"} else 0.3)
        if ing.cost_per_kg:
            cost += share * ing.cost_per_kg

    scores = {
        "rule_adherence": round(rule_adherence, 4),
        "stability": round(stability_score, 4),
        "efficacy": round(efficacy, 4),
        "cost": round(cost, 4),
    }
    objective = (
        weights.rule_adherence * rule_adherence
        + weights.stability * stability_score
        + weights.efficacy * efficacy
        - weights.cost * (cost / 100.0)
    )
    return objective, scores


def optimize_formula(
    base: Formula,
    space: list[OptimizationSpace],
    *,
    weights: OptimizationWeights | None = None,
    n_trials: int = 60,
    seed: int = 42,
    top_n: int = 5,
    db: IngredientDatabase | None = None,
    rules: list[Rule] | None = None,
) -> OptimizationRun:
    database = db or load_database()
    rule_set = rules if rules is not None else load_rules()
    w = weights or OptimizationWeights()

    def objective(trial: optuna.Trial) -> float:
        components = []
        fixed = [c for c in base.components if c.inci.casefold() not in {s.inci.casefold() for s in space}]
        components.extend(fixed)
        for var in space:
            pct = trial.suggest_float(var.inci, var.pct_min, var.pct_max)
            components.append(Component(inci=var.inci, pct=round(pct, 3), phase=var.phase))
        formula = Formula(name=f"{base.name}-opt", components=components, ph=base.ph)
        observations = observe_formula(formula, rules=rule_set, db=database)
        score, _ = _objective_score(formula, w, database, observations)
        return score

    sampler = optuna.samplers.TPESampler(seed=seed)
    study = optuna.create_study(direction="maximize", sampler=sampler)
    study.optimize(objective, n_trials=n_trials, show_progress_bar=False)

    results: list[OptimizationRecord] = []
    for rank, trial in enumerate(study.trials, start=1):
        components = []
        fixed = [c for c in base.components if c.inci.casefold() not in {s.inci.casefold() for s in space}]
        components.extend(fixed)
        for var in space:
            components.append(
                Component(inci=var.inci, pct=round(trial.params[var.inci], 3), phase=var.phase)
            )
        formula = Formula(name=f"{base.name}-opt", components=components, ph=base.ph)
        observations = observe_formula(formula, rules=rule_set, db=database)
        score, scores = _objective_score(formula, w, database, observations)
        results.append(
            OptimizationRecord(
                rank=rank,
                formula=formula,
                objective=round(score, 4),
                scores=scores,
                observations_count=len(observations),
            )
        )
    results.sort(key=lambda r: r.objective, reverse=True)

    return OptimizationRun(
        seed=seed,
        n_trials=n_trials,
        sampler="TPESampler",
        weights=w,
        rules_version=load_rules_version(),
        ingredients_version=INGREDIENTS_VERSION,
        xenoblx_version="0.1.0",
        results=results[:top_n],
    )


def run_to_yaml(run: OptimizationRun) -> str:
    payload = run.model_dump(mode="json")
    for record in payload["results"]:
        record["formula"] = record["formula"]
    return yaml.safe_dump(payload, sort_keys=False, allow_unicode=True, width=100)


def run_to_csv(run: OptimizationRun) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["rank", "objective", "scores", "formula"])
    for record in run.results:
        comp_str = "; ".join(f"{c.inci} {c.pct}%" for c in record.formula.components)
        writer.writerow([record.rank, record.objective, record.scores, comp_str])
    return buffer.getvalue()

"""`observe` layer: YAML rule engine returning Observation[], never a score."""

from __future__ import annotations

from importlib import resources
from pathlib import Path
from typing import Any

import yaml
from rdkit import Chem, RDLogger

from .models import Component, Formula, Ingredient, Observation, Rule, Suggestion
from .resolve import IngredientDatabase, load_database, resolve_inci

getattr(RDLogger, "DisableLog")("rdApp.error")

RULES_VERSION = "2026.02.1"
_DEFAULT_RULES_DIR = Path(str(resources.files("xenoblx").joinpath("data/rules")))


def load_rules(paths: list[Path] | Path | None = None) -> list[Rule]:
    if paths is None:
        candidates = sorted(_DEFAULT_RULES_DIR.glob("*.yaml"))
    elif isinstance(paths, Path):
        candidates = [paths]
    else:
        candidates = list(paths)
    rules: list[Rule] = []
    for path in candidates:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        for entry in raw.get("rules", []):
            rules.append(Rule.model_validate(entry))
    return rules


def load_rules_version() -> str:
    return RULES_VERSION


def _match_ingredient(name: str, components: list[Component], db: IngredientDatabase) -> list[Component]:
    target = db.get(name)
    keys = {name.strip().casefold()}
    if target is not None:
        keys.add(target.canonical_name.casefold())
        keys.add(target.inci.casefold())
        keys.update(s.casefold() for s in target.synonyms)
    matched = []
    for comp in components:
        ing = db.get(comp.inci)
        comp_keys = {comp.inci.strip().casefold()}
        if ing is not None:
            comp_keys.add(ing.canonical_name.casefold())
            comp_keys.add(ing.inci.casefold())
            comp_keys.update(s.casefold() for s in ing.synonyms)
        if keys & comp_keys:
            matched.append(comp)
    return matched


def _eval_condition(
    cond: dict[str, Any],
    formula: Formula,
    db: IngredientDatabase,
) -> tuple[bool, list[Component]]:
    kind = cond.get("kind")
    components = formula.components

    if kind == "ingredient":
        matched = _match_ingredient(str(cond["ingredient"]), components, db)
        return (len(matched) > 0, matched)

    if kind == "ingredient_absent":
        matched_any = False
        for name in cond.get("values", []):
            if _match_ingredient(str(name), components, db):
                matched_any = True
        return (not matched_any, [])

    if kind == "ingredient_any":
        collected: list[Component] = []
        for name in cond.get("values", []):
            collected.extend(_match_ingredient(str(name), components, db))
        return (len(collected) > 0, collected)

    if kind == "ingredient_count_above":
        names = {str(v).casefold() for v in cond.get("values", [])}
        count = 0
        for comp in components:
            keys = {comp.inci.casefold()}
            ing = db.get(comp.inci)
            if ing is not None:
                keys.update(s.casefold() for s in ing.synonyms)
                keys.add(ing.canonical_name.casefold())
            if keys & names:
                count += 1
        return (count > int(cond["value"]), [])

    if kind == "pct_above_any":
        for name in cond.get("values", []):
            matched = _match_ingredient(str(name), components, db)
            if any(c.pct > float(cond["value"]) for c in matched):
                return True, matched
        return False, []

    if kind == "sum_pct_above":
        total = 0.0
        matched = []
        for name in cond.get("values", []):
            m = _match_ingredient(str(name), components, db)
            matched.extend(m)
            total += sum(c.pct for c in m)
        return (total > float(cond["value"]), matched)

    if kind == "category_sum_pct_above":
        matched = []
        for comp in components:
            ing_c = db.get(comp.inci)
            if ing_c is not None and ing_c.category == cond.get("category"):
                matched.append(comp)
        total = sum(c.pct for c in matched)
        return (total > float(cond["value"]), matched)

    if kind == "category_absent":
        present = False
        for c in components:
            ing_a = db.get(c.inci)
            if ing_a is not None and ing_a.category == cond.get("category"):
                present = True
        return (not present, [])

    if kind == "ph_missing":
        return (formula.ph is None, [])

    if kind == "category":
        matched = []
        for comp in components:
            ing = db.get(comp.inci)
            if ing is not None and ing.category == cond.get("category"):
                matched.append(comp)
        return (len(matched) > 0, matched)

    if kind == "pct_above":
        matched = _match_ingredient(str(cond["ingredient"]), components, db)
        return (any(c.pct > float(cond["value"]) for c in matched), matched)

    if kind == "pct_below":
        matched = _match_ingredient(str(cond["ingredient"]), components, db)
        return (len(matched) > 0 and any(c.pct < float(cond["value"]) for c in matched), matched)

    if kind == "ph_outside":
        low, high = float(cond["low"]), float(cond["high"])
        ph = formula.ph
        return ((ph is None or not (low <= ph <= high)), [])

    if kind == "ph_below":
        return (formula.ph is not None and formula.ph < float(cond["value"]), [])

    if kind == "ph_above":
        return (formula.ph is not None and formula.ph > float(cond["value"]), [])

    if kind == "total_pct_above":
        return (formula.total_pct > float(cond["value"]), [])

    raise ValueError(f"Unknown condition kind: {kind!r}")


def _eval_when(
    when: dict[str, Any],
    formula: Formula,
    db: IngredientDatabase,
) -> tuple[bool, list[Component]]:
    """Evaluate a `when` block: {'all': [...]} / {'any': [...]} / single condition."""
    if "all" in when:
        matched: list[Component] = []
        for cond in when["all"]:
            ok, m = _eval_condition(cond, formula, db)
            if not ok:
                return False, []
            matched.extend(m)
        return True, matched
    if "any" in when:
        for cond in when["any"]:
            ok, m = _eval_condition(cond, formula, db)
            if ok:
                return True, m
        return False, []
    return _eval_condition(when, formula, db)


def _find_substructure(rule: Rule, matched: list[Component], db: IngredientDatabase) -> str | None:
    if rule.substructure_smarts is None:
        return None
    pattern = Chem.MolFromSmarts(rule.substructure_smarts)
    if pattern is None:
        return None
    for comp in matched:
        ing = db.get(comp.inci)
        if ing is None or not ing.smiles:
            continue
        mol = Chem.MolFromSmiles(ing.smiles)
        if mol is not None and mol.HasSubstructMatch(pattern):
            return Chem.MolToSmiles(mol)
    return None


def observe_formula(
    formula: Formula,
    *,
    rules: list[Rule] | None = None,
    db: IngredientDatabase | None = None,
) -> list[Observation]:
    """Return all observations for a formula. Deterministic and auditable."""
    database = db or load_database()
    rule_set = rules if rules is not None else load_rules()
    observations: list[Observation] = []
    for rule in rule_set:
        try:
            triggered, matched = _eval_when(rule.when, formula, database)
        except (KeyError, ValueError, TypeError) as exc:
            raise ValueError(f"Malformed rule {rule.id}: {exc}") from exc
        if not triggered:
            continue
        observations.append(
            Observation(
                rule_id=rule.id,
                severity=rule.severity,
                message=rule.message,
                rationale=rule.rationale,
                confidence=rule.confidence,
                source=rule.source,
                category=rule.category,
                matched_components=[c.inci for c in matched],
                substructure_smiles=_find_substructure(rule, matched, database),
                engine="xenoblx-rules",
            )
        )
    return observations


def rule_usability_fixtures(
    *,
    rules: list[Rule] | None = None,
    db: IngredientDatabase | None = None,
) -> dict[str, Observation]:
    """For every rule, produce one demonstration observation (usability test)."""
    database = db or load_database()
    rule_set = rules if rules is not None else load_rules()
    fixtures: dict[str, Observation] = {}
    for rule in rule_set:
        demo = _demo_formula_for(rule, database)
        if demo is None:
            continue
        obs = observe_formula(demo, rules=[rule], db=database)
        if obs:
            fixtures[rule.id] = obs[0]
    return fixtures


def _demo_formula_for(rule: Rule, db: IngredientDatabase) -> Formula | None:
    """Build a minimal formula that triggers a rule, from its condition tree."""
    pcts: dict[str, float] = {}
    ph: float | None = None
    total_trigger: float | None = None
    category_adds: list[tuple[str, float]] = []

    def add(name: str, pct: float) -> None:
        ing = db.get(name)
        inci = ing.inci if ing else name
        pcts[inci] = max(pcts.get(inci, 0.0), pct)

    def apply_cond(cond: dict[str, Any]) -> None:
        nonlocal ph, total_trigger
        kind = cond.get("kind")
        if kind == "ingredient":
            add(str(cond["ingredient"]), 10.0)
        elif kind == "ingredient_any":
            if cond.get("values"):
                add(str(cond["values"][0]), 10.0)
        elif kind == "pct_above":
            add(str(cond["ingredient"]), float(cond["value"]) + 1.0)
        elif kind == "pct_above_any":
            if cond.get("values"):
                add(str(cond["values"][0]), float(cond["value"]) + 1.0)
        elif kind == "pct_below":
            add(str(cond["ingredient"]), max(0.05, float(cond["value"]) / 2.0))
        elif kind == "sum_pct_above":
            values = cond.get("values", [])
            share = float(cond["value"]) / max(1, len(values)) + 0.5
            for name in values:
                add(str(name), share)
        elif kind == "category_sum_pct_above":
            category_adds.append((str(cond["category"]), float(cond["value"]) + 1.0))
        elif kind == "ingredient_count_above":
            for name in list(cond.get("values", []))[: int(cond["value"]) + 1]:
                add(str(name), 10.0)
        elif kind == "ph_outside":
            ph = float(cond["high"]) + 1.0
        elif kind == "ph_below":
            ph = max(0.5, float(cond["value"]) - 1.0)
        elif kind == "ph_above":
            ph = min(13.5, float(cond["value"]) + 1.0)
        elif kind == "ph_missing":
            ph = None
        elif kind == "total_pct_above":
            total_trigger = float(cond["value"])
        elif kind in {"category_absent", "ingredient_absent"}:
            pass

    def walk(when: dict[str, Any]) -> None:
        if "all" in when:
            for cond in when["all"]:
                apply_cond(cond)
        elif "any" in when:
            apply_cond(when["any"][0])
        else:
            apply_cond(when)

    walk(rule.when)
    for category, pct in category_adds:
        ing = next((i for i in db.all() if i.category == category and i.smiles), None)
        if ing is None:
            ing = next((i for i in db.all() if i.category == category), None)
        if ing is not None:
            add(ing.inci, pct)
    if not pcts and total_trigger is None:
        add("Water", 99.0)
        add("Glycerin", 1.0)
    if total_trigger is not None:
        add("Water", min(99.0, total_trigger + 10.0))
        if total_trigger + 10.0 > 99.0:
            add("Glycerin", 5.0)
    components = [Component(inci=name, pct=pct, phase="water") for name, pct in pcts.items()]
    return Formula(name=f"fixture-{rule.id}", components=components, ph=ph)


def suggest_probabilistic(
    formula: Formula,
    *,
    db: IngredientDatabase | None = None,
) -> list[Suggestion]:
    """Optional probabilistic layer (coscheminformatics-style), kept separate."""
    from .suggest import probabilistic_suggestions

    return probabilistic_suggestions(formula, db=db)


def resolve(formula: Formula, db: IngredientDatabase | None = None) -> list[Ingredient]:
    database = db or load_database()
    return [resolve_inci(c.inci, db=database) for c in formula.components]


__all__ = [
    "load_rules",
    "load_rules_version",
    "observe_formula",
    "rule_usability_fixtures",
    "suggest_probabilistic",
]

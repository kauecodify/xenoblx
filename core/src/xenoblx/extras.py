"""Fase 3 differentiators: footprint, cost quotes, OBF source, ANVISA export, plugins, compare."""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from importlib import resources
from pathlib import Path
from typing import Any

import yaml

from .models import Formula, Rule
from .resolve import IngredientDatabase, load_database

_EXTRA_DIR = Path(str(resources.files("xenoblx").joinpath("data/extras")))
_PLUGIN_DIR = Path.home() / ".xenoblx" / "plugins" / "rules"


def _load_yaml(path: Path) -> dict[str, Any]:
    data: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data


def environmental_footprint(
    formula: Formula,
    *,
    batch_kg: float = 1.0,
    db: IngredientDatabase | None = None,
) -> dict[str, Any]:
    """Estimate CO2e and water footprint per category (educational estimate)."""
    factors = _load_yaml(_EXTRA_DIR / "environmental_factors.yaml")["factors"]
    database = db or load_database()
    co2 = water = 0.0
    breakdown: dict[str, dict[str, float]] = {}
    for comp in formula.components:
        ing = database.get(comp.inci)
        category = ing.category if ing else "other"
        f = factors.get(category, factors["other"])
        kg = batch_kg * comp.pct / 100.0
        co2 += f["co2e_kg_per_kg"] * kg
        water += f["water_l_per_kg"] * kg
        slot = breakdown.setdefault(category, {"co2e_kg": 0.0, "water_l": 0.0, "pct": 0.0})
        slot["co2e_kg"] += f["co2e_kg_per_kg"] * kg
        slot["water_l"] += f["water_l_per_kg"] * kg
        slot["pct"] += comp.pct
    return {
        "model": "xenoblx-lca-category-factors-v1",
        "batch_kg": batch_kg,
        "co2e_kg": round(co2, 3),
        "water_l": round(water, 2),
        "breakdown": breakdown,
        "disclaimer": "Estimativa educativa por categoria; nao substitui ACV completa.",
    }


def cost_quote(formula: Formula, *, batch_kg: float = 1.0, db: IngredientDatabase | None = None) -> dict[str, Any]:
    """Cost calculator with best-supplier selection from suppliers.yaml."""
    suppliers = _load_yaml(_EXTRA_DIR / "suppliers.yaml")["suppliers"]
    database = db or load_database()
    quotes: list[dict[str, Any]] = []
    for supplier in suppliers:
        prices: dict[str, float] = supplier.get("prices", {})
        total = 0.0
        missing: list[str] = []
        for comp in formula.components:
            ing = database.get(comp.inci)
            key = ing.inci if ing else comp.inci
            price = prices.get(key)
            if price is None:
                price = prices.get(ing.canonical_name) if ing else None
            if price is None:
                missing.append(comp.inci)
                continue
            total += price * batch_kg * comp.pct / 100.0
        quotes.append(
            {
                "supplier": supplier["name"],
                "currency": supplier.get("currency", "BRL"),
                "total": round(total, 2),
                "per_kg": round(total / batch_kg, 2) if batch_kg else 0.0,
                "missing_prices": missing,
                "lead_time_days": supplier.get("lead_time_days"),
                "moq_kg": supplier.get("moq_kg"),
            }
        )
    priced = [q for q in quotes if q["total"] > 0]
    best = min(priced, key=lambda q: q["total"]) if priced else None
    return {"batch_kg": batch_kg, "quotes": quotes, "best": best}


def fetch_open_beauty_facts(query: str) -> dict[str, Any]:
    """Resolve a product from Open Beauty Facts and split its ingredient list."""
    url = f"https://world.openbeautyfacts.org/cgi/search.pl?search_terms={urllib.parse.quote(query)}&search_simple=1&action=process&json=1&page_size=3"
    try:
        with urllib.request.urlopen(url, timeout=15) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        return {"error": f"Open Beauty Facts indisponivel: {exc}", "source": "obf"}
    products = []
    for p in payload.get("products", [])[:3]:
        raw = (p.get("ingredients_text") or p.get("ingredients_text_with_allergens") or "")
        inci_list = [seg.strip(" .;-") for seg in raw.replace(",", ".").split(".") if seg.strip(" .;-")]
        products.append(
            {
                "name": p.get("product_name") or p.get("product_name_pt") or p.get("product_name_en"),
                "brand": p.get("brands"),
                "ingredients_raw": raw,
                "inci_candidates": inci_list[:40],
                "source": "obf",
            }
        )
    return {"source": "obf", "products": products}


def anvisa_export(formula: Formula, *, db: IngredientDatabase | None = None) -> dict[str, Any]:
    """Export formula fields following ANVISA rotulagem/INCI reporting structure."""
    database = db or load_database()
    components = []
    for comp in formula.components:
        ing = database.get(comp.inci)
        components.append(
            {
                "inci": ing.inci if ing else comp.inci,
                "funcao": ing.category if ing else "unresolved",
                "concentracao_pct": comp.pct,
                "fase": comp.phase,
                "fonte_dado": ing.source.value if ing else "unresolved",
            }
        )
    return {
        "documento": "export-anvisa-v1",
        "produto": formula.name,
        "ph": formula.ph,
        "processo": formula.process,
        "reivindicacao": formula.claim,
        "total_pct": formula.total_pct,
        "componentes": components,
        "aviso": "Documento auxiliar de conferencia; nao substitui dossie ANVISA oficial.",
    }


def compare_formulas(
    a: Formula, b: Formula, *, db: IngredientDatabase | None = None
) -> dict[str, Any]:
    """Side-by-side comparison of two formulas."""
    from .observe import observe_formula

    database = db or load_database()
    obs_a = observe_formula(a, db=database)
    obs_b = observe_formula(b, db=database)
    keys_a = {c.inci.casefold(): c.pct for c in a.components}
    keys_b = {c.inci.casefold(): c.pct for c in b.components}
    only_a = [c.inci for c in a.components if c.inci.casefold() not in keys_b]
    only_b = [c.inci for c in b.components if c.inci.casefold() not in keys_a]
    changed = [
        {"inci": c.inci, "pct_a": c.pct, "pct_b": keys_b[c.inci.casefold()]}
        for c in a.components
        if c.inci.casefold() in keys_b and abs(keys_b[c.inci.casefold()] - c.pct) > 1e-9
    ]
    rules_a = {o.rule_id for o in obs_a}
    rules_b = {o.rule_id for o in obs_b}
    return {
        "formula_a": a.name,
        "formula_b": b.name,
        "only_in_a": only_a,
        "only_in_b": only_b,
        "pct_changed": changed,
        "observations_a": [o.rule_id for o in obs_a],
        "observations_b": [o.rule_id for o in obs_b],
        "rules_only_in_a": sorted(rules_a - rules_b),
        "rules_only_in_b": sorted(rules_b - rules_a),
    }


def load_plugin_rules(extra_dir: Path | None = None) -> list[Rule]:
    """Marketplace-style plugin loader: user rules installed without touching the core."""
    from .observe import load_rules

    target = extra_dir or _PLUGIN_DIR
    if not target.exists():
        return []
    return load_rules(sorted(target.glob("*.yaml")))


def plugin_dir() -> Path:
    return _PLUGIN_DIR

"""Probabilistic suggestion layer (coscheminformatics-style reasoning).

Deliberately separate from the deterministic rule engine: suggestions are
low-confidence hypotheses, never auditable facts. Kept out of `Observation`.
"""

from __future__ import annotations

from .models import Formula, Suggestion
from .resolve import IngredientDatabase, load_database

MODEL = "xenoblx-heuristic-compat-v1"


def _logp_of(inci: str, db: IngredientDatabase) -> float | None:
    ing = db.get(inci)
    if ing is None or ing.descriptors is None:
        return None
    return ing.descriptors.logp


def probabilistic_suggestions(
    formula: Formula,
    *,
    db: IngredientDatabase | None = None,
) -> list[Suggestion]:
    database = db or load_database()
    suggestions: list[Suggestion] = []

    for comp in formula.components:
        ing = database.get(comp.inci)
        if ing is None:
            continue
        logp = _logp_of(comp.inci, database)
        if logp is not None and logp > 5:
            suggestions.append(
                Suggestion(
                    kind="penetration",
                    about=comp.inci,
                    suggestion=(
                        f"{comp.inci} tem LogP alto ({logp:.1f}); estatisticamente, "
                        "ingredientes muito lipofilicos permanecem na superficie. "
                        "Considere veiculo emulsionado para melhorar contato."
                    ),
                    confidence=0.3,
                    model=MODEL,
                )
            )
        if comp.pct > ing.typical_use_pct_max:
            suggestions.append(
                Suggestion(
                    kind="dosage",
                    about=comp.inci,
                    suggestion=(
                        f"{comp.inci} esta em {comp.pct}% acima da faixa de uso tipica "
                        f"(max {ing.typical_use_pct_max}%). Reduzir pode manter eficacia "
                        "com menor risco de irritacao."
                    ),
                    confidence=0.4,
                    model=MODEL,
                )
            )

    for i, a in enumerate(formula.components):
        for b in formula.components[i + 1 :]:
            ing_a = database.get(a.inci)
            if ing_a is not None and b.inci.casefold() in [
                s.casefold() for s in ing_a.incompatibilities
            ]:
                suggestions.append(
                    Suggestion(
                        kind="pairwise",
                        about=f"{a.inci} + {b.inci}",
                        suggestion=(
                            f"{a.inci} e {b.inci} aparecem como par potencialmente "
                            "instavel na base curada; monitore cor, odor e pH ao longo do tempo."
                        ),
                        confidence=0.35,
                        model=MODEL,
                    )
                )
    return suggestions

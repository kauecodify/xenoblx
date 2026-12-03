"""`predict` layer: Hansen Solubility Parameters and phase-separation risk.

Model: volume-fraction weighted averaging of per-ingredient HSP estimates
(fallback: category defaults refined by RDKit descriptors), following the
HSPiT methodology conceptually (Hansen 2007). This is an estimate, not a
measurement; every report declares model, limitations and confidence.
"""

from __future__ import annotations

import math

from .models import Component, Formula, HspValues, StabilityReport
from .resolve import IngredientDatabase, load_database

MODEL_NAME = "xenoblx-hsp-volume-weighted"
MODEL_VERSION = "1.0.0"

_RISK_BANDS = ((3.5, "low", 0.15), (7.0, "moderate", 0.45), (10.0, "high", 0.75))


def _phase_hsp(
    components: list[Component], db: IngredientDatabase
) -> HspValues:
    total = sum(c.pct for c in components)
    if total <= 0:
        return HspValues(d=0.0, p=0.0, h=0.0)
    d = p = h = 0.0
    for comp in components:
        ing = db.get(comp.inci)
        if ing is None:
            continue
        hsp = ing.hsp
        if hsp is None:
            from .resolve import estimate_hsp

            hsp = estimate_hsp(ing)
        w = comp.pct / total
        d += hsp.d * w
        p += hsp.p * w
        h += hsp.h * w
    return HspValues(d=round(d, 1), p=round(p, 1), h=round(h, 1))


def _ra_distance(a: HspValues, b: HspValues) -> float:
    """Hansen distance Ra = sqrt(4*dD^2 + dP^2 + dH^2)."""
    return math.sqrt(4.0 * (a.d - b.d) ** 2 + (a.p - b.p) ** 2 + (a.h - b.h) ** 2)


def _risk_for(distance: float) -> tuple[str, float]:
    for threshold, label, score in _RISK_BANDS:
        if distance <= threshold:
            return label, score
    return "very high", 0.95


def predict_stability(
    formula: Formula,
    *,
    db: IngredientDatabase | None = None,
    heavy_sim: bool = False,
) -> StabilityReport:
    database = db or load_database()
    phases: dict[str, list[Component]] = {}
    for comp in formula.components:
        phases.setdefault(comp.phase, []).append(comp)

    phase_hsp = {name: _phase_hsp(comps, database) for name, comps in phases.items()}

    distance: float | None = None
    if len(phase_hsp) >= 2:
        names = sorted(phase_hsp)
        distance = max(
            _ra_distance(phase_hsp[a], phase_hsp[b])
            for i, a in enumerate(names)
            for b in names[i + 1 :]
        )
        risk, score = _risk_for(distance)
    else:
        risk, score = "single-phase", 0.05

    explanation = (
        f"Fases identificadas: {', '.join(sorted(phase_hsp))}. "
        f"Distancia Hansen Ra entre fases: {distance:.1f} MPa^0.5. "
        "Ra baixo significa 'semelhante dissolve semelhante': mistura provavelmente "
        "homogenea. Ra alto indica risco de separacao de fases."
        if distance is not None
        else "Formula de fase unica: risco de separacao entre fases nao se aplica."
    )

    limitations = [
        "HSP por ingrediente e estimado (grupos contributivos + descritores), nao medido.",
        "Media ponderada por fracao de volume ignora interacoes especificas (ex.: tensoativos formando micelas).",
        "Nao modela emulsificantes, cristalizacao nem degradacao ao longo do tempo.",
    ]
    if heavy_sim:
        limitations.append(
            "Simulacao pesada (--heavy-sim) nao esta disponivel nesta versao: "
            "contrato reservado para o adapter PySFBox (ver USABILITY.md)."
        )

    return StabilityReport(
        model=MODEL_NAME,
        model_version=MODEL_VERSION,
        confidence=0.45 if distance is not None else 0.6,
        phases=phase_hsp,
        phase_distance=round(distance, 2) if distance is not None else None,
        risk=risk,
        risk_score=score,
        explanation=explanation,
        limitations=limitations,
    )

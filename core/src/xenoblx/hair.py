"""`xenoblx-hair`: cumulative hair damage simulation from treatment history.

Combines a chemical/mechanical damage model (Perm-inspired) with a
structural fiber model (porosity/cuticle, GeomHair-inspired). Both are
declared estimates with explicit confidence.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class HairTreatment(BaseModel):
    kind: str
    date_offset_weeks: int = Field(ge=0)
    intensity: float = Field(default=1.0, ge=0.0, le=2.0)


class HairHistory(BaseModel):
    treatments: list[HairTreatment] = Field(default_factory=list)
    baseline_porosity: float = Field(default=0.2, ge=0.0, le=1.0)


class FiberState(BaseModel):
    integrity: float = Field(ge=0.0, le=1.0)
    porosity: float = Field(ge=0.0, le=1.0)
    cuticle_damage: float = Field(ge=0.0, le=1.0)
    weekly_damage: dict[str, float] = Field(default_factory=dict)


class ReconstructionStep(BaseModel):
    week: int
    action: str
    rationale: str


class HairReport(BaseModel):
    model: str
    fiber: FiberState
    timeline: list[str]
    reconstruction_plan: list[ReconstructionStep]
    disclaimer: str


_DAMAGE_WEIGHTS: dict[str, float] = {
    "bleach": 0.18,
    "progressive": 0.12,
    "relaxer": 0.12,
    "heat": 0.06,
    "coloring": 0.08,
    "perm": 0.15,
}

_RECOVERY_PER_WEEK = 0.02


def simulate_hair(history: HairHistory) -> HairReport:
    integrity = 1.0
    porosity = history.baseline_porosity
    cuticle = 0.1
    timeline: list[str] = []
    weekly_damage: dict[str, float] = {}
    last_week = 0

    ordered = sorted(history.treatments, key=lambda t: t.date_offset_weeks)
    for treatment in ordered:
        weeks_elapsed = treatment.date_offset_weeks - last_week
        recovery = min(_RECOVERY_PER_WEEK * weeks_elapsed, 0.1)
        integrity = min(1.0, integrity + recovery)
        porosity = max(history.baseline_porosity, porosity - recovery / 2)
        cuticle = max(0.0, cuticle - recovery / 2)

        weight = _DAMAGE_WEIGHTS.get(treatment.kind, 0.08) * treatment.intensity
        integrity = max(0.05, integrity - weight)
        porosity = min(1.0, porosity + weight * 0.6)
        cuticle = min(1.0, cuticle + weight * 0.5)
        weekly_damage[str(treatment.date_offset_weeks)] = round(weight, 3)
        timeline.append(
            f"Semana {treatment.date_offset_weeks}: {treatment.kind} "
            f"(intensidade {treatment.intensity:g}) -> integridade {integrity:.0%}, "
            f"porosidade {porosity:.0%}, cuticula {cuticle:.0%}"
        )
        last_week = treatment.date_offset_weeks

    plan = _reconstruction_plan(integrity, porosity, cuticle, last_week)
    return HairReport(
        model="xenoblx-hair-cumulative-v1",
        fiber=FiberState(
            integrity=round(integrity, 3),
            porosity=round(porosity, 3),
            cuticle_damage=round(cuticle, 3),
            weekly_damage=weekly_damage,
        ),
        timeline=timeline,
        reconstruction_plan=plan,
        disclaimer=(
            "Estimativa educativa baseada em pesos literarios simplificados; nao "
            "substitui avaliacao por profissional. Cada numero e um modelo declarado, "
            "nao uma medida."
        ),
    )


def _reconstruction_plan(
    integrity: float, porosity: float, cuticle: float, start_week: int
) -> list[ReconstructionStep]:
    plan: list[ReconstructionStep] = []
    week = start_week + 1
    if integrity < 0.4:
        plan.append(
            ReconstructionStep(
                week=week,
                action="Pausar processos quimicos por 6-8 semanas",
                rationale="Integridade estimada abaixo de 40%: nova quimica ampliaria dano cumulativo.",
            )
        )
        week += 8
    if porosity > 0.5:
        plan.append(
            ReconstructionStep(
                week=week,
                action="Reposicao de massa (mascara com proteinas 1-2x por semana)",
                rationale=f"Porosidade estimada em {porosity:.0%}: fibra perde materia e retida com proteina.",
            )
        )
        week += 4
    if cuticle > 0.4:
        plan.append(
            ReconstructionStep(
                week=week,
                action="Selagem de cuticula (mascara acida + agua fria final)",
                rationale=f"Cuticula elevada estimada em {cuticle:.0%}: selar reduz embaraço e quebra.",
            )
        )
    plan.append(
        ReconstructionStep(
            week=week,
            action="Manutencao: hidratacao semanal e calor com protetor termico",
            rationale="Manutencao previne retorno do dano acumulado.",
        )
    )
    return plan

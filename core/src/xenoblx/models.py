"""Pydantic models shared across the xenoblx layers."""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class Severity(StrEnum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
    REGULATORY = "regulatory"


class IngredientSource(StrEnum):
    CURATED = "curated"
    PUBCHEM = "pubchem"
    COSING = "cosing"
    MIXTURE_OR_POLYMER = "mixture_or_polymer"
    UNRESOLVED = "unresolved"


class Descriptors(BaseModel):
    """RDKit-derived molecular descriptors."""

    mw: float
    logp: float | None = None
    tpsa: float | None = None
    hbd: int = 0
    hba: int = 0
    formal_charge: int = 0
    ring_count: int = 0
    aromatic_rings: int = 0


class HspValues(BaseModel):
    """Hansen Solubility Parameters (MPa^0.5)."""

    d: float
    p: float
    h: float


class Ingredient(BaseModel):
    model_config = ConfigDict(extra="forbid")

    inci: str
    canonical_name: str
    synonyms: list[str] = Field(default_factory=list)
    smiles: str | None = None
    category: str
    typical_use_pct_min: float = 0.0
    typical_use_pct_max: float = 100.0
    ph_stability_range: tuple[float, float] | None = None
    incompatibilities: list[str] = Field(default_factory=list)
    cost_per_kg: float | None = None
    notes: str = ""
    source: IngredientSource = IngredientSource.CURATED
    descriptors: Descriptors | None = None
    hsp: HspValues | None = None
    hlb: float | None = None
    cosing: dict[str, Any] | None = None


class Component(BaseModel):
    model_config = ConfigDict(extra="forbid")

    inci: str
    pct: float = Field(gt=0, le=100)
    phase: str = "water"
    note: str = ""


class Formula(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    components: list[Component] = Field(min_length=1)
    ph: float | None = Field(default=None, ge=0, le=14)
    process: str = ""
    claim: str = ""

    @property
    def total_pct(self) -> float:
        return sum(c.pct for c in self.components)


class RuleCondition(BaseModel):
    """Single condition inside a rule's `when` block."""

    kind: str
    ingredient: str | None = None
    category: str | None = None
    value: float | None = None
    tolerance: float | None = None


class Rule(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    severity: Severity
    when: dict[str, Any]
    message: str
    rationale: str = ""
    message_en: str = ""
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    source: str = ""
    category: str = "skincare"
    substructure_smarts: str | None = None


class Observation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rule_id: str
    severity: Severity
    message: str
    rationale: str = ""
    confidence: float
    source: str = ""
    category: str = "skincare"
    matched_components: list[str] = Field(default_factory=list)
    substructure_smiles: str | None = None
    engine: str = "xenoblx-rules"


class Suggestion(BaseModel):
    """Probabilistic output: never mixed with deterministic observations."""

    kind: str
    about: str
    suggestion: str
    confidence: float
    model: str
    disclaimer: str = (
        "Sugestao probabilistica de baixa confianca; nao e um fato auditavel."
    )


class StabilityReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    model: str
    model_version: str
    confidence: float
    phases: dict[str, HspValues] = Field(default_factory=dict)
    phase_distance: float | None = None
    risk: str = "unknown"
    risk_score: float = 0.0
    explanation: str = ""
    limitations: list[str] = Field(default_factory=list)
    disclaimer: str = (
        "Estimativa computacional; nao substitui teste de estabilidade "
        "experimental (centrifugacao, ciclos termicos, vida de prateleira)."
    )


class OptimizationWeights(BaseModel):
    cost: float = 1.0
    stability: float = 1.0
    efficacy: float = 1.0
    rule_adherence: float = 1.0


class OptimizationRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rank: int
    formula: Formula
    objective: float
    scores: dict[str, float]
    observations_count: int


class OptimizationRun(BaseModel):
    model_config = ConfigDict(extra="forbid")

    seed: int
    n_trials: int
    sampler: str
    weights: OptimizationWeights
    rules_version: str
    ingredients_version: str
    xenoblx_version: str
    results: list[OptimizationRecord] = Field(default_factory=list)

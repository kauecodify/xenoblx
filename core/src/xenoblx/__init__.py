"""xenoblx-core: auditable computational cosmetic formulation framework."""

from .models import (
    Component,
    Descriptors,
    Formula,
    Ingredient,
    Observation,
    Rule,
    Severity,
    StabilityReport,
    Suggestion,
)
from .observe import load_rules, observe_formula
from .predict import predict_stability
from .resolve import IngredientDatabase, descriptor_explanations, resolve_inci

__version__ = "0.1.0"

__all__ = [
    "Component",
    "Descriptors",
    "Formula",
    "Ingredient",
    "IngredientDatabase",
    "Observation",
    "Rule",
    "Severity",
    "StabilityReport",
    "Suggestion",
    "descriptor_explanations",
    "load_rules",
    "observe_formula",
    "predict_stability",
    "resolve_inci",
    "__version__",
]

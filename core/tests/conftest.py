from __future__ import annotations

from pathlib import Path

import pytest

from xenoblx.models import Component, Formula
from xenoblx.resolve import IngredientDatabase

DATA = Path(__file__).resolve().parents[1] / "src" / "xenoblx" / "data"


@pytest.fixture(scope="session")
def db() -> IngredientDatabase:
    return IngredientDatabase()


@pytest.fixture(scope="session")
def serum() -> Formula:
    import yaml

    raw = yaml.safe_load((DATA / "examples" / "serum-niacinamide.yaml").read_text(encoding="utf-8"))
    return Formula.model_validate(raw)


def make_formula(*pairs: tuple, ph: float | None = None) -> Formula:
    components = []
    for pair in pairs:
        name, pct = pair[0], pair[1]
        phase = pair[2] if len(pair) > 2 else "water"
        components.append(Component(inci=name, pct=pct, phase=phase))
    return Formula(name="test", components=components, ph=ph)

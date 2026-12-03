"""`xenoblx-biosensor`: color -> pH via open calibration curves (BioCosMe, pHigment)."""

from __future__ import annotations

from importlib import resources
from pathlib import Path

import yaml
from pydantic import BaseModel, Field


class CalibrationPoint(BaseModel):
    rgb: tuple[int, int, int]
    ph: float


class Calibration(BaseModel):
    id: str
    substrate: str
    source_system: str
    confidence: float = Field(ge=0.0, le=1.0)
    validated: bool = False
    points: list[CalibrationPoint]
    notes: str = ""


class BiosensorReading(BaseModel):
    calibration_id: str
    substrate: str
    estimated_ph: float
    confidence: float
    validated: bool
    warning: str = ""


_CALIBRATIONS_DIR = Path(str(resources.files("xenoblx").joinpath("data/calibrations")))


def load_calibration(calibration_id: str, *, path: Path | None = None) -> Calibration:
    target = path or (_CALIBRATIONS_DIR / f"{calibration_id}.yaml")
    if not target.exists():
        raise FileNotFoundError(f"Calibration '{calibration_id}' not found at {target}")
    raw = yaml.safe_load(target.read_text(encoding="utf-8"))
    return Calibration.model_validate(raw)


def _distance(a: tuple[int, int, int], b: tuple[int, int, int]) -> float:
    return float(sum((x - y) ** 2 for x, y in zip(a, b, strict=True)) ** 0.5)


def color_to_ph(color: tuple[int, int, int], calibration: Calibration) -> BiosensorReading:
    """Estimate pH from a captured RGB color using nearest calibration point."""
    if not calibration.points:
        raise ValueError("Calibration has no points")
    nearest = min(calibration.points, key=lambda pt: _distance(color, pt.rgb))
    dist = _distance(color, nearest.rgb)
    confidence = calibration.confidence * max(0.2, 1.0 - dist / 255.0)
    warning = ""
    if not calibration.validated:
        warning = (
            f"Substrato '{calibration.substrate}' nao validado: confianca reduzida "
            f"({confidence:.0%}). Valide com teste de laboratorio antes de uso clinico."
        )
    return BiosensorReading(
        calibration_id=calibration.id,
        substrate=calibration.substrate,
        estimated_ph=round(nearest.ph, 2),
        confidence=round(confidence, 2),
        validated=calibration.validated,
        warning=warning,
    )


def read_biosensor_image(
    color: tuple[int, int, int],
    calibration_id: str = "biocosme-v1",
    *,
    path: Path | None = None,
) -> BiosensorReading:
    calibration = load_calibration(calibration_id, path=path)
    return color_to_ph(color, calibration)

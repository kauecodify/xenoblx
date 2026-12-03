from __future__ import annotations

from xenoblx.biosensor import color_to_ph, load_calibration
from xenoblx.hair import HairHistory, HairTreatment, simulate_hair


def test_biocosme_reading() -> None:
    calibration = load_calibration("biocosme-v1")
    reading = color_to_ph((232, 88, 138), calibration)
    assert 5.0 <= reading.estimated_ph <= 8.0
    assert reading.validated
    assert reading.warning == ""


def test_phigment_substrate_not_validated_has_warning() -> None:
    calibration = load_calibration("phigment-unha-v1")
    reading = color_to_ph((230, 96, 142), calibration)
    assert not reading.validated
    assert "confianca" in reading.warning.lower() or "atencao" in reading.warning.lower()


def test_confidence_degrades_with_distance() -> None:
    calibration = load_calibration("biocosme-v1")
    near = color_to_ph((232, 88, 138), calibration)
    far = color_to_ph((10, 10, 10), calibration)
    assert far.confidence < near.confidence


def test_missing_calibration_raises() -> None:
    import pytest

    with pytest.raises(FileNotFoundError):
        load_calibration("nao-existe-v9")


def test_hair_damage_accumulates() -> None:
    history = HairHistory(
        treatments=[
            HairTreatment(kind="bleach", date_offset_weeks=10, intensity=1.5),
            HairTreatment(kind="heat", date_offset_weeks=2, intensity=1.0),
        ],
        baseline_porosity=0.2,
    )
    report = simulate_hair(history)
    assert report.fiber.integrity < 1.0
    assert report.fiber.porosity > 0.2
    assert len(report.timeline) == 2
    assert report.reconstruction_plan


def test_heavy_history_triggers_reconstruction() -> None:
    history = HairHistory(
        treatments=[
            HairTreatment(kind="bleach", date_offset_weeks=8, intensity=2.0),
            HairTreatment(kind="bleach", date_offset_weeks=4, intensity=2.0),
        ]
    )
    report = simulate_hair(history)
    assert report.fiber.integrity < 0.4
    assert any("Pausar" in step.action for step in report.reconstruction_plan)

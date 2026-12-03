from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import yaml

DATA = Path(__file__).resolve().parents[1] / "src" / "xenoblx" / "data"
EXAMPLES = DATA / "examples"


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "xenoblx.cli", *args],
        capture_output=True,
        text=True,
        timeout=300,
    )


def test_resolve_three_command_usability() -> None:
    result = run_cli("resolve", "Niacinamide", "--show-descriptors", "--explain-descriptors")
    assert result.returncode == 0
    assert "MW=" in result.stdout
    assert "LogP" in result.stdout
    assert "Peso molecular" in result.stdout


def test_evaluate_verbose_shows_why() -> None:
    formula = Path("/tmp/test-alert-formula.yaml")
    formula.write_text(
        yaml.safe_dump(
            {
                "name": "alerta",
                "ph": 6.0,
                "components": [
                    {"inci": "Water", "pct": 94.2, "phase": "water"},
                    {"inci": "Retinol", "pct": 0.3, "phase": "water"},
                    {"inci": "Benzoyl Peroxide", "pct": 5.0, "phase": "water"},
                    {"inci": "Phenoxyethanol", "pct": 0.5, "phase": "water"},
                ],
            }
        ),
        encoding="utf-8",
    )
    result = run_cli("evaluate", "--formula", str(formula), "-v")
    assert result.returncode == 0
    assert "SKIN-004" in result.stdout
    assert "Por que" in result.stdout


def test_report_command() -> None:
    result = run_cli("report", "--formula", str(EXAMPLES / "serum-niacinamide.yaml"))
    assert result.returncode == 0
    assert "O que foi visto" in result.stdout


def test_predict_show_hsp() -> None:
    result = run_cli("predict", "--formula", str(EXAMPLES / "moisturizer.yaml"), "--show-hsp")
    assert result.returncode == 0
    assert "Modelo:" in result.stdout
    assert "risco" in result.stdout


def test_optimize_two_command_reproduction(tmp_path: Path) -> None:
    out = tmp_path / "opt.yaml"
    result = run_cli(
        "optimize",
        "--formula", str(EXAMPLES / "serum-niacinamide.yaml"),
        "--space", str(EXAMPLES / "optimization-space.yaml"),
        "--weights", str(EXAMPLES / "weights.yaml"),
        "--trials", "10",
        "--seed", "42",
        "--out", str(out),
    )
    assert result.returncode == 0
    assert out.exists()
    payload = yaml.safe_load(out.read_text(encoding="utf-8"))
    assert payload["seed"] == 42
    assert payload["xenoblx_version"]
    second = run_cli(
        "optimize",
        "--formula", str(EXAMPLES / "serum-niacinamide.yaml"),
        "--space", str(EXAMPLES / "optimization-space.yaml"),
        "--trials", "10",
        "--seed", "42",
        "--out", str(tmp_path / "opt2.yaml"),
    )
    assert second.returncode == 0
    first_top = yaml.safe_load(out.read_text(encoding="utf-8"))["results"][0]
    second_top = yaml.safe_load((tmp_path / "opt2.yaml").read_text(encoding="utf-8"))["results"][0]
    assert first_top["formula"] == second_top["formula"]


def test_benchmark_openmix() -> None:
    result = run_cli("benchmark", "--formula", str(EXAMPLES / "serum-niacinamide.yaml"), "--against", "openmix")
    assert result.returncode == 0
    assert "concordancia" in result.stdout


def test_benchmark_skintwin_template() -> None:
    result = run_cli("benchmark", "--formula", str(EXAMPLES / "serum-niacinamide.yaml"), "--against", "skintwin")
    assert result.returncode == 0
    assert "SkinTwin" in result.stdout


def test_hair_command() -> None:
    result = run_cli("hair", "--history", str(DATA / "extras" / "history-example.yaml"))
    assert result.returncode == 0
    assert "Integridade final" in result.stdout


def test_biosensor_command() -> None:
    result = run_cli("biosensor", "--color", "232,88,138", "--calibration", "biocosme-v1")
    assert result.returncode == 0
    assert "pH estimado" in result.stdout


def test_fixtures_command() -> None:
    result = run_cli("fixtures")
    assert result.returncode == 0
    assert "regras com fixture" in result.stdout


def test_list_commands() -> None:
    assert run_cli("list", "rules").returncode == 0
    result = run_cli("list", "ingredients", "--query", "niacin", "--limit", "5")
    assert result.returncode == 0
    assert "Niacinamide" in result.stdout


def test_predict_heavy_sim_declares_unavailable() -> None:
    result = run_cli(
        "predict",
        "--formula", str(EXAMPLES / "moisturizer.yaml"),
        "--heavy-sim",
        "--show-hsp",
    )
    assert result.returncode == 0
    assert "PySFBox" in result.stdout

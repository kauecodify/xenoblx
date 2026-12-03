from __future__ import annotations

from pathlib import Path

import yaml

from xenoblx.cli import main

DATA = Path(__file__).resolve().parents[1] / "src" / "xenoblx" / "data"
EXAMPLES = DATA / "examples"


def test_resolve_command(capsys) -> None:
    assert main(["resolve", "Niacinamide", "--show-descriptors", "--explain-descriptors"]) == 0
    out = capsys.readouterr().out
    assert "MW=" in out and "Peso molecular" in out


def test_resolve_json_mode(capsys) -> None:
    assert main(["resolve", "Glycerin"]) == 0
    out = capsys.readouterr().out
    assert "Glycerin" in out


def test_resolve_unresolved_error_message(capsys) -> None:
    assert main(["resolve", "Inexistente XYZ"]) == 0
    out = capsys.readouterr().out
    assert "Inexistente" in out


def test_evaluate_and_report(capsys) -> None:
    formula = str(EXAMPLES / "serum-niacinamide.yaml")
    assert main(["evaluate", "--formula", formula, "-v"]) == 0
    capsys.readouterr()
    assert main(["report", "--formula", formula, "--probabilistic"]) == 0
    out = capsys.readouterr().out
    assert "O que foi visto" in out


def test_predict_and_suggest(capsys) -> None:
    formula = str(EXAMPLES / "moisturizer.yaml")
    assert main(["predict", "--formula", formula, "--show-hsp", "--heavy-sim"]) == 0
    out = capsys.readouterr().out
    assert "Modelo" in out and "PySFBox" in out
    capsys.readouterr()
    assert main(["suggest", "--formula", formula]) == 0


def test_optimize_exports(capsys, tmp_path: Path) -> None:
    out = tmp_path / "run.yaml"
    code = main(
        [
            "optimize",
            "--formula", str(EXAMPLES / "serum-niacinamide.yaml"),
            "--space", str(EXAMPLES / "optimization-space.yaml"),
            "--weights", str(EXAMPLES / "weights.yaml"),
            "--trials", "6",
            "--seed", "42",
            "--out", str(out),
        ]
    )
    assert code == 0
    assert out.exists()
    payload = yaml.safe_load(out.read_text(encoding="utf-8"))
    assert payload["seed"] == 42


def test_benchmark_both_engines(capsys) -> None:
    formula = str(EXAMPLES / "serum-niacinamide.yaml")
    assert main(["benchmark", "--formula", formula, "--against", "openmix"]) == 0
    capsys.readouterr()
    assert main(["benchmark", "--formula", formula, "--against", "skintwin"]) == 0


def test_hair_and_biosensor(capsys) -> None:
    assert main(["hair", "--history", str(DATA / "extras" / "history-example.yaml")]) == 0
    capsys.readouterr()
    assert main(["biosensor", "--color", "232,88,138", "--calibration", "phigment-unha-v1"]) == 0
    out = capsys.readouterr().out
    assert "pH estimado" in out and "Atencao" in out


def test_list_and_fixtures(capsys) -> None:
    assert main(["list", "rules"]) == 0
    capsys.readouterr()
    assert main(["list", "ingredients", "--query", "niacin"]) == 0
    capsys.readouterr()
    assert main(["fixtures"]) == 0


def test_error_paths(capsys, tmp_path: Path) -> None:
    bad = tmp_path / "bad.yaml"
    bad.write_text("components: [ {inci: Water", encoding="utf-8")
    assert main(["evaluate", "--formula", str(bad)]) == 2
    missing = tmp_path / "missing.yaml"
    assert main(["evaluate", "--formula", str(missing)]) == 2


def test_observe_condition_branches(db) -> None:
    from conftest import make_formula
    from xenoblx.models import Rule, Severity
    from xenoblx.observe import load_rules, observe_formula

    rules = {r.id: r for r in load_rules()}
    formula = make_formula(
        ("Water", 80.0, "water"),
        ("Sodium Lauryl Sulfate", 5.0, "water"),
        ("Cocamidopropyl Betaine", 5.0, "water"),
        ph=6.0,
    )
    assert observe_formula(formula, rules=[rules["SKIN-035"]], db=db) == []
    formula2 = make_formula(("Water", 80.0, "water"), ("Urea", 25.0, "water"), ph=6.0)
    assert any(o.rule_id == "SKIN-022" for o in observe_formula(formula2, db=db))

    ph_missing = Rule(id="T-PHM", severity=Severity.INFO, when={"kind": "ph_missing"}, message="m", source="s")
    obs = observe_formula(make_formula(("Water", 100.0, "water")), rules=[ph_missing], db=db)
    assert obs


def test_load_rules_from_single_path() -> None:
    from xenoblx.observe import load_rules

    rules = load_rules(DATA / "rules" / "haircare.yaml")
    assert rules

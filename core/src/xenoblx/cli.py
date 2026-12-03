"""xenoblx command line interface."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from .adapters.openmix import export_openmix_rules, import_openmix_rules
from .biosensor import read_biosensor_image
from .discourse import build_report
from .hair import HairHistory, simulate_hair
from .models import Formula, OptimizationWeights, Rule
from .observe import (
    load_rules,
    observe_formula,
    rule_usability_fixtures,
    suggest_probabilistic,
)
from .optimize import OptimizationSpace, optimize_formula, run_to_csv, run_to_yaml
from .predict import predict_stability
from .resolve import (
    descriptor_explanations,
    load_database,
    resolve_inci,
)


def _parse_formula(path: Path) -> Formula:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    return Formula.model_validate(raw)


def _json(data: object) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2, default=str))


def cmd_resolve(args: argparse.Namespace) -> int:
    ing = resolve_inci(
        args.inci,
        fallback=args.fallback,
        check_cosing=args.check_cosing,
    )
    if args.show_descriptors:
        print(f"{ing.inci} ({ing.canonical_name}) — fonte: {ing.source.value}")
        if ing.descriptors is None:
            print("  sem descritores (molecula indisponivel: mistura, polimero ou extrato)")
        else:
            d = ing.descriptors
            print(f"  MW={d.mw:.1f}  LogP={d.logp:.2f}  TPSA={d.tpsa:.1f}  HBD={d.hbd}  HBA={d.hba}")
            print(f"  carga={d.formal_charge}  aneis={d.ring_count}  aromaticos={d.aromatic_rings}")
            if args.explain_descriptors:
                for key, text in descriptor_explanations().items():
                    print(f"    {key}: {text}")
        if ing.hlb is not None:
            print(f"  HLB estimado: {ing.hlb}")
        if ing.cosing:
            print(f"  COSING: max {ing.cosing.get('max_pct')}% ({ing.cosing.get('scope')})")
    else:
        _json(ing.model_dump(mode="json"))
    return 0


def cmd_evaluate(args: argparse.Namespace) -> int:
    formula = _parse_formula(Path(args.formula))
    db = load_database()
    observations = observe_formula(formula, db=db)
    for obs in observations:
        print(f"[{obs.severity.value.upper():<10}] {obs.rule_id}: {obs.message}")
        if args.verbose:
            print(f"    Por que: {obs.rationale}")
            print(f"    Fonte: {obs.source} | confianca: {obs.confidence:.0%}")
            if obs.substructure_smiles:
                print(f"    Subestrutura: {obs.substructure_smiles}")
    if not observations:
        print("Nenhuma observacao: formula dentro das regras carregadas.")
    return 0


def cmd_predict(args: argparse.Namespace) -> int:
    formula = _parse_formula(Path(args.formula))
    db = load_database()
    stability = predict_stability(formula, db=db, heavy_sim=args.heavy_sim)
    if args.show_hsp:
        print(f"Modelo: {stability.model} v{stability.model_version} (confianca {stability.confidence:.0%})")
        for phase, hsp in stability.phases.items():
            print(f"  fase {phase}: d={hsp.d} p={hsp.p} h={hsp.h}")
        if stability.phase_distance is not None:
            print(f"  Ra entre fases: {stability.phase_distance} MPa^0.5")
        print(f"  risco: {stability.risk}")
        print(f"  {stability.explanation}")
        for lim in stability.limitations:
            print(f"  limitacao: {lim}")
        print(f"  {stability.disclaimer}")
    else:
        _json(stability.model_dump(mode="json"))
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    formula = _parse_formula(Path(args.formula))
    db = load_database()
    observations = observe_formula(formula, db=db)
    stability = predict_stability(formula, db=db)
    suggestions = suggest_probabilistic(formula, db=db) if args.probabilistic else []
    print(build_report(formula, observations, stability, suggestions, db=db))
    return 0


def cmd_suggest(args: argparse.Namespace) -> int:
    formula = _parse_formula(Path(args.formula))
    db = load_database()
    suggestions = suggest_probabilistic(formula, db=db)
    print("Sugestoes probabilisticas (baixa confianca; nao sao fatos auditaveis):")
    for s in suggestions:
        print(f"  ({s.confidence:.0%}) {s.about}: {s.suggestion}")
    if not suggestions:
        print("  nenhuma sugestao gerada.")
    return 0


def cmd_optimize(args: argparse.Namespace) -> int:
    formula = _parse_formula(Path(args.formula))
    weights_raw = yaml.safe_load(Path(args.weights).read_text(encoding="utf-8")) if args.weights else {}
    weights = OptimizationWeights.model_validate(weights_raw)
    space_raw = yaml.safe_load(Path(args.space).read_text(encoding="utf-8"))["space"]
    space = [OptimizationSpace(**{k: v for k, v in s.items()}) for s in space_raw]
    run = optimize_formula(
        formula,
        space,
        weights=weights,
        n_trials=args.trials,
        seed=args.seed,
        top_n=args.top,
    )
    out = Path(args.out) if args.out else Path(f"optimization-{args.seed}.yaml")
    out.write_text(run_to_yaml(run), encoding="utf-8")
    Path(str(out).replace(".yaml", ".csv")).write_text(run_to_csv(run), encoding="utf-8")
    print(f"Otimizacao concluida: seed={run.seed}, trials={run.n_trials}")
    print(f"Reproduza com: xenoblx optimize --formula {args.formula} --space {args.space} --seed {run.seed}")
    print(f"Exportado: {out} (+ .csv)")
    for rec in run.results:
        comp = ", ".join(f"{c.inci} {c.pct:g}%" for c in rec.formula.components)
        print(f"  #{rec.rank} objetivo={rec.objective} | {comp}")
    return 0


def cmd_benchmark(args: argparse.Namespace) -> int:
    formula = _parse_formula(Path(args.formula))
    db = load_database()
    observations = observe_formula(formula, db=db)
    if args.against == "openmix":
        print("Comparacao com OpenMix (adapter de regras):")
        rules = load_rules()
        exported = export_openmix_rules(rules)
        round_trip = import_openmix_rules_from_yaml(exported)
        re_obs = observe_formula(formula, rules=round_trip, db=db)
        ids_x = {o.rule_id for o in observations}
        ids_o = {o.rule_id for o in re_obs}
        print(f"  xenoblx: {len(observations)} observacoes | round-trip OpenMix: {len(re_obs)}")
        print(f"  concordancia: {len(ids_x & ids_o)} regras | so xenoblx: {len(ids_x - ids_o)}")
        for rid in sorted(ids_x - ids_o):
            print(f"    divergencia (so xenoblx): {rid}")
    else:
        print("SkinTwin nao tem API publica; o benchmark gera um template de comparacao:")
        print(f"  Cole a resposta do SkinTwin para a formula '{formula.name}' ao lado das")
        print(f"  {len(observations)} observacoes auditaveis do xenoblx (regras: "
              + ", ".join(o.rule_id for o in observations) + ").")
        print("  Criterio: a resposta aponta regra + fonte + confianca? Se nao, nao e auditavel.")
    return 0


def import_openmix_rules_from_yaml(text: str) -> list[Rule]:
    import tempfile

    with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as fh:
        fh.write(text)
        tmp = Path(fh.name)
    return import_openmix_rules(tmp)


def cmd_hair(args: argparse.Namespace) -> int:
    raw = yaml.safe_load(Path(args.history).read_text(encoding="utf-8"))
    raw.pop("name", None)
    history = HairHistory.model_validate(raw)
    report = simulate_hair(history)
    for line in report.timeline:
        print(f"  {line}")
    print(f"Integridade final: {report.fiber.integrity:.0%} | porosidade: {report.fiber.porosity:.0%}")
    print("Cronograma de reconstrucao:")
    for step in report.reconstruction_plan:
        print(f"  semana {step.week}: {step.action} — {step.rationale}")
    print(report.disclaimer)
    return 0


def cmd_biosensor(args: argparse.Namespace) -> int:
    channels = [int(v) for v in args.color.split(",")]
    color = (channels[0], channels[1], channels[2])
    reading = read_biosensor_image(color, args.calibration)
    print(f"pH estimado: {reading.estimated_ph} (confianca {reading.confidence:.0%})")
    if reading.warning:
        print(f"Atencao: {reading.warning}")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    if args.what == "ingredients":
        db = load_database()
        query = args.query or ""
        matches = db.search(query) if query else db.all()
        for ing in matches[: args.limit]:
            print(f"  {ing.inci:<50} {ing.category:<12} {ing.source.value}")
        print(f"  ({len(matches)} ingredientes)")
    else:
        for rule in load_rules():
            print(f"  {rule.id:<10} {rule.severity.value:<10} {rule.message[:70]}")
    return 0


def cmd_fixtures(args: argparse.Namespace) -> int:
    db = load_database()
    fixtures = rule_usability_fixtures(db=db)
    print(f"{len(fixtures)} regras com fixture demonstravel:")
    for rid, obs in sorted(fixtures.items()):
        print(f"  {rid}: {obs.message}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="xenoblx", description="Xenoblx: formulacao cosmestica auditavel.")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("resolve", help="Resolve INCI -> ingrediente com descritores")
    p.add_argument("inci")
    p.add_argument("--show-descriptors", action="store_true")
    p.add_argument("--explain-descriptors", action="store_true", help="Tooltips leigos para cada descritor")
    p.add_argument("--fallback", choices=["pubchem"], default=None)
    p.add_argument("--check-cosing", action="store_true")
    p.set_defaults(func=cmd_resolve)

    p = sub.add_parser("evaluate", help="Avalia formula contra as regras")
    p.add_argument("--formula", required=True)
    p.add_argument("-v", "--verbose", action="store_true")
    p.set_defaults(func=cmd_evaluate)

    p = sub.add_parser("predict", help="Estabilidade (HSP)")
    p.add_argument("--formula", required=True)
    p.add_argument("--show-hsp", action="store_true")
    p.add_argument("--heavy-sim", action="store_true", help="Simulacao pesada (PySFBox; na Fase 3)")
    p.set_defaults(func=cmd_predict)

    p = sub.add_parser("report", help="Relatorio visto/esperado/discordam")
    p.add_argument("--formula", required=True)
    p.add_argument("--probabilistic", action="store_true")
    p.set_defaults(func=cmd_report)

    p = sub.add_parser("suggest", help="Sugestoes probabilisticas (baixa confianca)")
    p.add_argument("--formula", required=True)
    p.set_defaults(func=cmd_suggest)

    p = sub.add_parser("optimize", help="Otimizacao reprodutivel (Optuna)")
    p.add_argument("--formula", required=True)
    p.add_argument("--space", required=True, help="YAML com espaco de busca")
    p.add_argument("--weights", default=None)
    p.add_argument("--trials", type=int, default=60)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--top", type=int, default=5)
    p.add_argument("--out", default=None)
    p.set_defaults(func=cmd_optimize)

    p = sub.add_parser("benchmark", help="Compara com OpenMix ou SkinTwin")
    p.add_argument("--formula", required=True)
    p.add_argument("--against", choices=["openmix", "skintwin"], required=True)
    p.set_defaults(func=cmd_benchmark)

    p = sub.add_parser("hair", help="Simulador capilar (Perm + GeomHair)")
    p.add_argument("--history", required=True)
    p.set_defaults(func=cmd_hair)

    p = sub.add_parser("biosensor", help="Leitura cor -> pH (BioCosMe + pHigment)")
    p.add_argument("--color", required=True, help="RGB separado por virgula")
    p.add_argument("--calibration", default="biocosme-v1")
    p.set_defaults(func=cmd_biosensor)

    p = sub.add_parser("list", help="Lista ingredientes ou regras")
    p.add_argument("what", choices=["ingredients", "rules"])
    p.add_argument("--query", default=None)
    p.add_argument("--limit", type=int, default=30)
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("fixtures", help="Fixtures de usabilidade por regra")
    p.set_defaults(func=cmd_fixtures)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except FileNotFoundError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 2
    except yaml.YAMLError as exc:
        print(f"YAML invalido: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

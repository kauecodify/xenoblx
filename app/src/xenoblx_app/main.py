"""xenoblx-app FastAPI backend."""

from __future__ import annotations

import os
import secrets
import threading
import time
from pathlib import Path
from typing import Any, Optional

import yaml
from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from xenoblx.adapters.openmix import export_openmix_rules, import_openmix_rules
from xenoblx.biosensor import color_to_ph, load_calibration
from xenoblx.discourse import build_report
from xenoblx.extras import (
    anvisa_export,
    compare_formulas,
    cost_quote,
    environmental_footprint,
    fetch_open_beauty_facts,
)
from xenoblx.hair import HairHistory, simulate_hair
from xenoblx.models import (
    Component,
    Formula,
    Observation,
    OptimizationWeights,
    Severity,
)
from xenoblx.observe import load_rules, load_rules_version, observe_formula, rule_usability_fixtures
from xenoblx.optimize import OptimizationSpace, optimize_formula, run_to_csv, run_to_yaml
from xenoblx.predict import predict_stability
from xenoblx.resolve import (
    IngredientDatabase,
    descriptor_explanations,
    load_database,
    resolve_inci,
)

API_VERSION = "1.0.0"
FEATURES = {
    "skin": os.environ.get("XENOBLX_ENABLE_SKIN", "0") == "1",
    "biosensor": os.environ.get("XENOBLX_ENABLE_BIOSENSOR", "1") == "1",
    "hair": os.environ.get("XENOBLX_ENABLE_HAIR", "1") == "1",
    "exosome": os.environ.get("XENOBLX_ENABLE_EXOSOME", "0") == "1",
    "benchmark": os.environ.get("XENOBLX_ENABLE_BENCHMARK", "1") == "1",
}
API_KEY = os.environ.get("XENOBLX_API_KEY", "xenoblx-local-key")
PUBLIC_RATE = int(os.environ.get("XENOBLX_PUBLIC_RATE_LIMIT", "60"))

app = FastAPI(
    title="xenoblx-app",
    version=API_VERSION,
    description="Auditable cosmetic formulation API. All physical inference declares model and limitations.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_DB: IngredientDatabase | None = None
_RATE_LOCK = threading.Lock()
_RATE_HITS: dict[str, list[float]] = {}


def get_db() -> IngredientDatabase:
    global _DB
    if _DB is None:
        _DB = load_database()
    return _DB


def require_api_key(x_api_key: str = Header(default="")) -> None:
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="API key invalida ou ausente (header X-API-Key).")


def public_rate_limit(x_forwarded_for: str = Header(default="local")) -> None:
    now = time.time()
    with _RATE_LOCK:
        hits = [t for t in _RATE_HITS.get(x_forwarded_for, []) if now - t < 60]
        if len(hits) >= PUBLIC_RATE:
            raise HTTPException(status_code=429, detail="Rate limit excedido (60 req/min).")
        hits.append(now)
        _RATE_HITS[x_forwarded_for] = hits


class FormulaIn(BaseModel):
    name: str = "formula"
    ph: Optional[float] = Field(default=None, ge=0, le=14)
    process: str = ""
    claim: str = ""
    components: list[dict[str, Any]]

    def to_formula(self) -> Formula:
        return Formula.model_validate(self.model_dump())


class OptimizeIn(BaseModel):
    formula: FormulaIn
    space: list[dict[str, Any]]
    weights: dict[str, float] = {}
    n_trials: int = 40
    seed: int = 42
    top_n: int = 5


class CompareIn(BaseModel):
    formula_a: FormulaIn
    formula_b: FormulaIn


class SkinRequest(BaseModel):
    metrics: dict[str, float]


class BiosensorIn(BaseModel):
    rgb: tuple[int, int, int]
    calibration: str = "biocosme-v1"


class HairIn(BaseModel):
    treatments: list[dict[str, Any]]
    baseline_porosity: float = 0.2


@app.get("/v1/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "version": API_VERSION,
        "features": FEATURES,
        "disclaimer": "Analise computacional auditavel; nao e prescricao medica nem garantia de seguranca.",
    }


@app.get("/v1/resolve")
def v1_resolve(
    inci: str,
    fallback: Optional[str] = Query(default=None),
    show_descriptors: bool = False,
    check_cosing: bool = False,
    _: None = Depends(public_rate_limit),
) -> dict[str, Any]:
    ing = resolve_inci(inci, fallback=fallback, check_cosing=check_cosing)
    payload: dict[str, Any] = ing.model_dump(mode="json")
    if show_descriptors:
        payload["descriptor_explanations"] = descriptor_explanations()
    return payload


@app.get("/v1/ingredients")
def v1_ingredients(
    q: str = "",
    limit: int = Query(default=50, le=500),
    _: None = Depends(public_rate_limit),
) -> dict[str, Any]:
    db = get_db()
    items = db.search(q) if q else db.all()
    return {
        "count": len(items),
        "version": db.version,
        "items": [i.model_dump(mode="json") for i in items[:limit]],
    }


@app.get("/v1/rules")
def v1_rules(_: None = Depends(public_rate_limit)) -> dict[str, Any]:
    rules = load_rules()
    return {"version": load_rules_version(), "count": len(rules), "rules": [r.model_dump(mode="json") for r in rules]}


@app.post("/v1/evaluate")
def v1_evaluate(formula_in: FormulaIn, include_stability: bool = True) -> dict[str, Any]:
    formula = formula_in.to_formula()
    db = get_db()
    observations: list[Observation] = observe_formula(formula, db=db)
    payload: dict[str, Any] = {
        "formula": formula.model_dump(mode="json"),
        "total_pct": formula.total_pct,
        "observations": [o.model_dump(mode="json") for o in observations],
        "disclaimer": "Observacoes auditaveis com regra, fonte e confianca; nao e prescricao.",
    }
    if include_stability:
        payload["stability"] = predict_stability(formula, db=db).model_dump(mode="json")
    return payload


@app.post("/v1/report", response_class=PlainTextResponse)
def v1_report(formula_in: FormulaIn, probabilistic: bool = False) -> str:
    formula = formula_in.to_formula()
    db = get_db()
    suggestions = []
    if probabilistic:
        from xenoblx.suggest import probabilistic_suggestions

        suggestions = probabilistic_suggestions(formula, db=db)
    return build_report(formula, suggestions=suggestions, db=db)


@app.post("/v1/optimize")
def v1_optimize(payload_in: OptimizeIn) -> dict[str, Any]:
    run = optimize_formula(
        payload_in.formula.to_formula(),
        [OptimizationSpace(**s) for s in payload_in.space],
        weights=OptimizationWeights.model_validate(payload_in.weights),
        n_trials=payload_in.n_trials,
        seed=payload_in.seed,
        top_n=payload_in.top_n,
    )
    return {
        "run": run.model_dump(mode="json"),
        "reproduce_yaml": run_to_yaml(run),
        "csv": run_to_csv(run),
    }


@app.post("/v1/suggest")
def v1_suggest(formula_in: FormulaIn) -> dict[str, Any]:
    from xenoblx.suggest import probabilistic_suggestions

    formula = formula_in.to_formula()
    suggestions = probabilistic_suggestions(formula, db=get_db())
    return {
        "suggestions": [s.model_dump(mode="json") for s in suggestions],
        "note": "Camada probabilistica separada das regras deterministicas; sempre baixa confianca.",
    }


@app.post("/v1/compare")
def v1_compare(payload: CompareIn) -> dict[str, Any]:
    return compare_formulas(payload.formula_a.to_formula(), payload.formula_b.to_formula(), db=get_db())


@app.post("/v1/cost")
def v1_cost(formula_in: FormulaIn, batch_kg: float = 1.0) -> dict[str, Any]:
    return cost_quote(formula_in.to_formula(), batch_kg=batch_kg, db=get_db())


@app.post("/v1/footprint")
def v1_footprint(formula_in: FormulaIn, batch_kg: float = 1.0) -> dict[str, Any]:
    return environmental_footprint(formula_in.to_formula(), batch_kg=batch_kg, db=get_db())


@app.post("/v1/anvisa")
def v1_anvisa(formula_in: FormulaIn) -> dict[str, Any]:
    return anvisa_export(formula_in.to_formula(), db=get_db())


@app.get("/v1/obf")
def v1_obf(query: str) -> dict[str, Any]:
    return fetch_open_beauty_facts(query)


@app.post("/v1/openmix/import")
def v1_openmix_import(payload: dict[str, Any]) -> dict[str, Any]:
    tmp = Path("/tmp") / f"openmix-{secrets.token_hex(4)}.yaml"
    tmp.write_text(yaml.safe_dump(payload), encoding="utf-8")
    rules = import_openmix_rules(tmp)
    tmp.unlink(missing_ok=True)
    return {"imported": len(rules), "rules": [r.model_dump(mode="json") for r in rules]}


@app.post("/v1/openmix/export")
def v1_openmix_export() -> dict[str, str]:
    return {"openmix_yaml": export_openmix_rules(load_rules())}


@app.post("/v1/benchmark")
def v1_benchmark(formula_in: FormulaIn, engine: str = "openmix") -> dict[str, Any]:
    if not FEATURES["benchmark"]:
        raise HTTPException(status_code=403, detail="Feature benchmark desabilitada.")
    formula = formula_in.to_formula()
    db = get_db()
    observations = observe_formula(formula, db=db)
    if engine == "openmix":
        exported = export_openmix_rules(load_rules())
        tmp = Path("/tmp") / f"bench-{secrets.token_hex(4)}.yaml"
        tmp.write_text(exported, encoding="utf-8")
        round_trip = import_openmix_rules(tmp)
        tmp.unlink(missing_ok=True)
        re_obs = observe_formula(formula, rules=round_trip, db=db)
        ids_x = {o.rule_id for o in observations}
        ids_o = {o.rule_id for o in re_obs}
        return {
            "engine": "openmix",
            "xenoblx_observations": len(observations),
            "roundtrip_observations": len(re_obs),
            "agreement": len(ids_x & ids_o),
            "only_xenoblx": sorted(ids_x - ids_o),
        }
    return {
        "engine": "skintwin",
        "template": (
            "SkinTwin nao tem API publica. Cole a resposta do chat ao lado das "
            f"{len(observations)} observacoes auditaveis (regras: "
            + ", ".join(o.rule_id for o in observations) + ")."
        ),
        "xenoblx_observations": [o.model_dump(mode="json") for o in observations],
    }


@app.post("/v1/biosensor")
def v1_biosensor(payload: BiosensorIn) -> dict[str, Any]:
    if not FEATURES["biosensor"]:
        raise HTTPException(status_code=403, detail="Feature biosensor desabilitada.")
    calibration = load_calibration(payload.calibration)
    reading = color_to_ph(payload.rgb, calibration)
    return reading.model_dump(mode="json")


@app.post("/v1/hair")
def v1_hair(payload: HairIn) -> dict[str, Any]:
    if not FEATURES["hair"]:
        raise HTTPException(status_code=403, detail="Feature hair desabilitada.")
    history = HairHistory.model_validate(payload.model_dump())
    report = simulate_hair(history)
    return report.model_dump(mode="json")


@app.post("/v1/skin")
def v1_skin(payload: SkinRequest, _: None = Depends(require_api_key)) -> dict[str, Any]:
    if not FEATURES["skin"]:
        raise HTTPException(
            status_code=501,
            detail="xenoblx-skin (SGA-U-Net + Skyntri) esta deferred: requer pesos ONNX. Veja USABILITY.md.",
        )
    return {"status": "ok", "metrics": payload.metrics}


@app.get("/v1/exosome")
def v1_exosome(_: None = Depends(require_api_key)) -> dict[str, Any]:
    if not FEATURES["exosome"]:
        raise HTTPException(
            status_code=501,
            detail="xenoblx-exosome (EV-Net + EVOmicsDB) esta deferred: pesquisa, curadoria pendente. Veja USABILITY.md.",
        )
    return {"annotations": []}


@app.get("/v1/usability-fixtures")
def v1_usability_fixtures(_: None = Depends(require_api_key)) -> dict[str, Any]:
    fixtures = rule_usability_fixtures()
    return {"count": len(fixtures), "fixtures": {k: v.model_dump(mode="json") for k, v in fixtures.items()}}


@app.get("/v1/rules/severity/{severity}")
def v1_rules_by_severity(severity: Severity) -> dict[str, Any]:
    rules = [r for r in load_rules() if r.severity == severity]
    return {"severity": severity.value, "count": len(rules), "rules": [r.model_dump(mode="json") for r in rules]}


FRONTEND_DIR = Path(os.environ.get("XENOBLX_FRONTEND_DIR", "")) if os.environ.get("XENOBLX_FRONTEND_DIR") else Path(__file__).resolve().parents[2] / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/ui", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="ui")


@app.get("/", response_class=HTMLResponse)
def root() -> HTMLResponse:
    return HTMLResponse(
        "<html><body><h1>xenoblx-app</h1><p>API docs: /docs | UI: /ui/</p>"
        "<p>Analise computacional auditavel; nao e prescricao medica.</p></body></html>"
    )

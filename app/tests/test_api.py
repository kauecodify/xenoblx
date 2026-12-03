from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from xenoblx_app.main import API_KEY, app


@pytest.fixture(scope="module")
def client() -> TestClient:
    return TestClient(app)


def test_health(client: TestClient) -> None:
    res = client.get("/v1/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_resolve(client: TestClient) -> None:
    res = client.get("/v1/resolve", params={"inci": "Niacinamide", "show_descriptors": True})
    assert res.status_code == 200
    data = res.json()
    assert data["inci"] == "Niacinamide"
    assert "descriptor_explanations" in data


def test_ingredients(client: TestClient) -> None:
    res = client.get("/v1/ingredients", params={"q": "niacin"})
    assert res.status_code == 200
    assert res.json()["count"] >= 1


def test_rules(client: TestClient) -> None:
    res = client.get("/v1/rules")
    assert res.status_code == 200
    assert res.json()["count"] >= 45


def test_evaluate_with_stability(client: TestClient) -> None:
    formula = {
        "name": "serum",
        "ph": 6.0,
        "components": [
            {"inci": "Water", "pct": 94.2, "phase": "water"},
            {"inci": "Niacinamide", "pct": 5.0, "phase": "water"},
            {"inci": "Phenoxyethanol", "pct": 0.8, "phase": "water"},
        ],
    }
    res = client.post("/v1/evaluate", json={"name": formula["name"], "ph": formula["ph"], "components": formula["components"]})
    assert res.status_code == 200
    data = res.json()
    assert "observations" in data and "stability" in data
    assert data["stability"]["model"]


def test_report_text(client: TestClient) -> None:
    res = client.post(
        "/v1/report",
        json={
            "name": "alerta",
            "ph": 6.0,
            "components": [
                {"inci": "Water", "pct": 94.2, "phase": "water"},
                {"inci": "Retinol", "pct": 0.3, "phase": "water"},
                {"inci": "Benzoyl Peroxide", "pct": 5.0, "phase": "water"},
                {"inci": "Phenoxyethanol", "pct": 0.5, "phase": "water"},
            ],
        },
    )
    assert res.status_code == 200
    assert "Onde discordam" in res.text


def test_optimize_reproducible(client: TestClient) -> None:
    payload = {
        "formula": {
            "name": "opt",
            "ph": 6.0,
            "components": [
                {"inci": "Water", "pct": 85.0, "phase": "water"},
                {"inci": "Phenoxyethanol", "pct": 0.8, "phase": "water"},
                {"inci": "Niacinamide", "pct": 5.0, "phase": "water"},
                {"inci": "Glycerin", "pct": 5.0, "phase": "water"},
                {"inci": "Panthenol", "pct": 1.0, "phase": "water"},
            ],
        },
        "space": [
            {"inci": "Niacinamide", "pct_min": 2.0, "pct_max": 8.0, "phase": "water"},
            {"inci": "Glycerin", "pct_min": 3.0, "pct_max": 8.0, "phase": "water"},
            {"inci": "Panthenol", "pct_min": 0.5, "pct_max": 2.0, "phase": "water"},
        ],
        "n_trials": 8,
        "seed": 42,
        "top_n": 3,
    }
    res_a = client.post("/v1/optimize", json=payload)
    res_b = client.post("/v1/optimize", json=payload)
    assert res_a.status_code == 200 and res_b.status_code == 200
    top_a = res_a.json()["run"]["results"][0]["formula"]
    top_b = res_b.json()["run"]["results"][0]["formula"]
    assert top_a == top_b
    assert "seed" in res_a.json()["reproduce_yaml"]


def test_compare_cost_footprint_anvisa(client: TestClient) -> None:
    formula = {
        "name": "f",
        "ph": 6.0,
        "components": [
            {"inci": "Water", "pct": 90.0, "phase": "water"},
            {"inci": "Niacinamide", "pct": 5.0, "phase": "water"},
            {"inci": "Glycerin", "pct": 4.5, "phase": "water"},
            {"inci": "Phenoxyethanol", "pct": 0.5, "phase": "water"},
        ],
    }
    assert client.post("/v1/cost", json=formula).status_code == 200
    fp = client.post("/v1/footprint", json=formula).json()
    assert fp["co2e_kg"] > 0
    an = client.post("/v1/anvisa", json=formula).json()
    assert an["documento"] == "export-anvisa-v1"
    cmp = client.post("/v1/compare", json={"formula_a": formula, "formula_b": formula}).json()
    assert cmp["only_in_a"] == [] and cmp["only_in_b"] == []


def test_biosensor_and_hair(client: TestClient) -> None:
    res = client.post("/v1/biosensor", json={"rgb": [232, 88, 138], "calibration": "biocosme-v1"})
    assert res.status_code == 200
    assert res.json()["estimated_ph"]
    res = client.post(
        "/v1/hair",
        json={"treatments": [{"kind": "bleach", "date_offset_weeks": 8, "intensity": 1.5}], "baseline_porosity": 0.2},
    )
    assert res.status_code == 200
    assert res.json()["fiber"]["integrity"] < 1.0


def test_skin_deferred(client: TestClient) -> None:
    res = client.post("/v1/skin", json={"metrics": {"hydration": 0.5}}, headers={"X-API-Key": API_KEY})
    assert res.status_code == 501
    assert "USABILITY" in res.json()["detail"]


def test_skin_requires_api_key(client: TestClient) -> None:
    res = client.post("/v1/skin", json={"metrics": {}})
    assert res.status_code == 401


def test_rate_limit(client: TestClient) -> None:
    codes = []
    for _ in range(65):
        res = client.get("/v1/ingredients", params={"limit": 1}, headers={"X-Forwarded-For": "rate-test-client"})
        codes.append(res.status_code)
    assert 429 in codes


def test_benchmark_openmix(client: TestClient) -> None:
    res = client.post(
        "/v1/benchmark?engine=openmix",
        json={
            "name": "f",
            "ph": 6.0,
            "components": [{"inci": "Water", "pct": 99.0, "phase": "water"}],
        },
    )
    assert res.status_code == 200
    assert res.json()["engine"] == "openmix"


def test_openmix_roundtrip(client: TestClient) -> None:
    res = client.post("/v1/openmix/export")
    assert res.status_code == 200
    exported = res.json()["openmix_yaml"]
    import yaml

    payload = yaml.safe_load(exported)
    res = client.post("/v1/openmix/import", json=payload)
    assert res.status_code == 200
    assert res.json()["imported"] >= 45


def test_obf_graceful(client: TestClient) -> None:
    res = client.get("/v1/obf", params={"query": "shampoo"})
    assert res.status_code == 200

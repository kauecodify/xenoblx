from __future__ import annotations

from rdkit import Chem

from xenoblx.observe import load_rules
from xenoblx.resolve import load_database


def test_ingredient_base_has_at_least_300_entries() -> None:
    db = load_database()
    assert len(db) >= 300


def test_mostly_curated_with_verified_smiles() -> None:
    db = load_database()
    molecular = [ing for ing in db.all() if ing.smiles]
    assert len(molecular) >= 140


def test_every_smiles_parses_with_rdkit() -> None:
    db = load_database()
    for ing in db.all():
        if ing.smiles:
            assert Chem.MolFromSmiles(ing.smiles) is not None, f"invalid SMILES for {ing.inci}"


def test_known_molecular_weights() -> None:
    db = load_database()
    niacinamide = db.get("Niacinamide")
    assert niacinamide is not None and niacinamide.descriptors is not None
    assert 122.0 < niacinamide.descriptors.mw < 124.5
    water = db.get("Water")
    assert water is not None and water.descriptors is not None
    assert 17.5 < water.descriptors.mw < 18.5
    salicylic = db.get("Salicylic Acid")
    assert salicylic is not None and salicylic.descriptors is not None
    assert 137.5 < salicylic.descriptors.mw < 139.0


def test_at_least_40_skincare_rules() -> None:
    rules = [r for r in load_rules() if r.category == "skincare"]
    assert len(rules) >= 40


def test_at_least_5_haircare_rules() -> None:
    rules = [r for r in load_rules() if r.category == "haircare"]
    assert len(rules) >= 5


def test_rules_have_source_and_rationale() -> None:
    for rule in load_rules():
        assert rule.message.strip(), rule.id
        assert rule.source.strip(), rule.id
        assert rule.rationale.strip(), rule.id
        assert 0.0 <= rule.confidence <= 1.0

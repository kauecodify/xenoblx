from __future__ import annotations

from xenoblx.models import IngredientSource
from xenoblx.resolve import descriptor_explanations, estimate_hlb, estimate_hsp, resolve_inci


def test_resolve_by_inci_name(db) -> None:
    ing = resolve_inci("Niacinamide", db=db)
    assert ing.inci == "Niacinamide"
    assert ing.smiles is not None
    assert ing.descriptors is not None
    assert ing.descriptors.mw > 100
    assert ing.source == IngredientSource.CURATED


def test_resolve_by_synonym(db) -> None:
    ing = resolve_inci("Vitamina B3", db=db)
    assert ing.inci == "Niacinamide"


def test_resolve_case_and_whitespace_insensitive(db) -> None:
    ing = resolve_inci("  nIaCiNaMiDe  ", db=db)
    assert ing.inci == "Niacinamide"


def test_unresolved_without_fallback() -> None:
    ing = resolve_inci("Ingrediente Inexistente XYZ")
    assert ing.source == IngredientSource.UNRESOLVED
    assert "fallback" in ing.notes.lower()


def test_pubchem_fallback_offline_graceful() -> None:
    ing = resolve_inci("Ingrediente Inexistente XYZ", fallback="pubchem")
    assert ing.source in {IngredientSource.PUBCHEM, IngredientSource.UNRESOLVED}


def test_hlb_and_hsp_estimates(db) -> None:
    glycerin = resolve_inci("Glycerin", db=db)
    assert 5.0 <= glycerin.hlb <= 15.0
    hsp = estimate_hsp(glycerin)
    assert 10 <= hsp.d <= 22
    assert 5 <= hsp.p <= 20
    assert 20 <= hsp.h <= 40


def test_hlb_for_molecule_without_descriptors(db) -> None:
    ing = resolve_inci("Xanthan Gum", db=db)
    assert ing.hlb == 10.0 or ing.hlb is not None


def test_estimate_hlb_range(db) -> None:
    for inci in ["Water", "Cetyl Alcohol", "Sodium Lauryl Sulfate"]:
        ing = resolve_inci(inci, db=db)
        assert 0.5 <= estimate_hlb(ing) <= 19.0


def test_cosing_restriction(db) -> None:
    ing = resolve_inci("Salicylic Acid", db=db, check_cosing=True)
    assert ing.cosing is not None
    assert ing.cosing["max_pct"] == 2.0
    ing2 = resolve_inci("Glycerin", db=db, check_cosing=True)
    assert ing2.cosing is None


def test_descriptor_explanations_plain_language() -> None:
    pt = descriptor_explanations("pt-BR")
    en = descriptor_explanations("en-US")
    assert set(pt) == set(en)
    for text in pt.values():
        assert len(text) > 20

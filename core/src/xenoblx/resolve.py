"""`resolve` layer: INCI -> Ingredient with descriptors, HLB and fallbacks."""

from __future__ import annotations

import json
import logging
import urllib.parse
import urllib.request
from functools import lru_cache
from importlib import resources
from pathlib import Path

import yaml
from rdkit import Chem
from rdkit.Chem import Crippen, Lipinski, rdMolDescriptors
from rdkit.Chem import Descriptors as RDDescriptors

from .models import Descriptors, HspValues, Ingredient, IngredientSource

log = logging.getLogger(__name__)

INGREDIENTS_VERSION = "2026.02.1"

_CATEGORY_HSP: dict[str, HspValues] = {
    "water": HspValues(d=15.6, p=16.0, h=42.3),
    "humectant": HspValues(d=16.0, p=14.0, h=30.0),
    "emollient": HspValues(d=16.0, p=1.0, h=3.0),
    "oil": HspValues(d=16.0, p=1.0, h=3.0),
    "surfactant": HspValues(d=16.0, p=8.0, h=12.0),
    "emulsifier": HspValues(d=16.0, p=8.0, h=12.0),
    "solvent": HspValues(d=16.0, p=10.0, h=16.0),
    "active": HspValues(d=17.0, p=10.0, h=16.0),
    "preservative": HspValues(d=17.0, p=9.0, h=13.0),
    "thickener": HspValues(d=17.0, p=8.0, h=18.0),
    "uv_filter": HspValues(d=18.0, p=6.0, h=8.0),
    "antioxidant": HspValues(d=17.5, p=9.0, h=16.0),
    "colorant": HspValues(d=17.0, p=10.0, h=14.0),
    "fragrance": HspValues(d=17.0, p=4.0, h=6.0),
    "extract": HspValues(d=17.0, p=9.0, h=18.0),
    "polymer": HspValues(d=17.0, p=8.0, h=10.0),
    "other": HspValues(d=17.0, p=8.0, h=14.0),
}

_DESCRIPTOR_EXPLANATIONS_PT = {
    "mw": "Peso molecular: tamanho da molecula. Moleculas grandes (>500 Da) penetram menos na pele.",
        "logp": (
        "LogP: afinidade por oleo vs agua. Acima de ~5 tende a ficar na superficie; "
        "abaixo de ~1 dissolve bem em agua."
    ),
    "tpsa": "TPSA: area polar total. Altamente polar (acima de ~120 A^2) atravessa a pele com dificuldade.",
    "hbd": "HBD: numero de doadores de ligacao de hidrogenio (hidrogenios ligados a O/N).",
    "hba": "HBA: numero de receptores de ligacao de hidrogenio (O/N disponiveis).",
    "formal_charge": "Carga formal: moleculas carregadas (iones) tem difusao limitada pela pele.",
    "ring_count": "Numero de aneis na estrutura.",
    "aromatic_rings": "Numero de aneis aromaticos, relevantes para absorcao de UV e cor.",
}

_DESCRIPTOR_EXPLANATIONS_EN = {
    "mw": "Molecular weight: molecule size. Large molecules (>500 Da) penetrate skin poorly.",
    "logp": "LogP: oil vs water affinity. Above ~5 tends to stay on the surface; below ~1 dissolves well in water.",
    "tpsa": "TPSA: total polar surface area. Highly polar (>120 A^2) crosses skin with difficulty.",
    "hbd": "HBD: number of hydrogen bond donors (hydrogens on O/N).",
    "hba": "HBA: number of hydrogen bond acceptors (available O/N).",
    "formal_charge": "Formal charge: charged molecules (ions) have limited skin diffusion.",
    "ring_count": "Number of rings in the structure.",
    "aromatic_rings": "Number of aromatic rings, relevant for UV absorption and color.",
}


def descriptor_explanations(lang: str = "pt-BR") -> dict[str, str]:
    if lang.startswith("en"):
        return dict(_DESCRIPTOR_EXPLANATIONS_EN)
    return dict(_DESCRIPTOR_EXPLANATIONS_PT)


def compute_descriptors(smiles: str) -> Descriptors | None:
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    mw = float(getattr(RDDescriptors, "MolWt")(mol))
    logp = float(getattr(Crippen, "MolLogP")(mol))
    tpsa = float(rdMolDescriptors.CalcTPSA(mol))
    hbd = int(getattr(Lipinski, "NumHDonors")(mol))
    hba = int(getattr(Lipinski, "NumHAcceptors")(mol))
    return Descriptors(
        mw=mw,
        logp=logp,
        tpsa=tpsa,
        hbd=hbd,
        hba=hba,
        formal_charge=int(Chem.GetFormalCharge(mol)),
        ring_count=int(rdMolDescriptors.CalcNumRings(mol)),
        aromatic_rings=int(rdMolDescriptors.CalcNumAromaticRings(mol)),
    )


def estimate_hlb(ingredient: Ingredient) -> float:
    """Rough HLB estimate from descriptors (Davies-like additive scheme)."""
    d = ingredient.descriptors
    if d is None:
        return 10.0
    value = 7.0
    value += 2.1 * min(d.hba, 12)
    value += 0.5 * min(d.hbd, 6)
    value -= 0.475 * max(0.0, (d.mw - 40.0) / 14.0)
    return round(min(max(value, 0.5), 19.0), 1)


def estimate_hsp(ingredient: Ingredient) -> HspValues:
    if ingredient.hsp is not None:
        return ingredient.hsp
    base = _CATEGORY_HSP.get(ingredient.category, _CATEGORY_HSP["other"])
    d = ingredient.descriptors
    if d is None:
        return base
    polar_shift = min(6.0, d.tpsa / 30.0) if d.tpsa is not None else 0.0
    hb_shift = min(8.0, 1.5 * (d.hbd + d.hba) / 2.0)
    dispersion_shift = min(3.0, max(0.0, (d.mw - 100.0) / 90.0))
    if d.logp is not None and d.logp > 3.0:
        hb_shift = max(0.0, hb_shift - 2.0)
        polar_shift = max(0.0, polar_shift - 2.0)
    return HspValues(
        d=round(base.d + dispersion_shift, 1),
        p=round(base.p + polar_shift, 1),
        h=round(base.h + hb_shift, 1),
    )


class IngredientDatabase:
    def __init__(self, data_path: Path | None = None) -> None:
        if data_path is None:
            data_path = Path(str(resources.files("xenoblx").joinpath("data/ingredients.yaml")))
        self.data_path = data_path
        raw = yaml.safe_load(data_path.read_text(encoding="utf-8"))
        self._by_key: dict[str, Ingredient] = {}
        for entry in raw["ingredients"]:
            ing = Ingredient.model_validate(entry)
            if ing.descriptors is None and ing.smiles:
                ing.descriptors = compute_descriptors(ing.smiles)
            if ing.hlb is None:
                ing.hlb = estimate_hlb(ing)
            self._by_key[ing.inci.casefold()] = ing
            self._by_key.setdefault(ing.canonical_name.casefold(), ing)
            for syn in ing.synonyms:
                self._by_key.setdefault(syn.casefold(), ing)

    def __len__(self) -> int:
        return len({ing.inci for ing in self._by_key.values()})

    @property
    def version(self) -> str:
        return INGREDIENTS_VERSION

    def all(self) -> list[Ingredient]:
        seen: dict[str, Ingredient] = {}
        for ing in self._by_key.values():
            seen.setdefault(ing.inci, ing)
        return list(seen.values())

    def get(self, inci: str) -> Ingredient | None:
        return self._by_key.get(inci.strip().casefold())

    def search(self, query: str) -> list[Ingredient]:
        q = query.strip().casefold()
        return [
            ing
            for ing in self.all()
            if q in ing.inci.casefold()
            or q in ing.canonical_name.casefold()
            or any(q in s.casefold() for s in ing.synonyms)
        ]


@lru_cache(maxsize=1)
def load_database() -> IngredientDatabase:
    return IngredientDatabase()


def _pubchem_lookup(name: str) -> dict[str, object] | None:
    """Query PubChem PUG REST for a compound by name. Network required."""
    url = (
        "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/"
        + urllib.parse.quote(name)
        + "/property/CanonicalSMILES,MolecularFormula/JSON"
    )
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        props: dict[str, object] = payload["PropertyTable"]["Properties"][0]
        smiles = props.get("ConnectivitySMILES") or props.get("SMILES") or props.get("CanonicalSMILES")
        return {"smiles": smiles, "formula": props.get("MolecularFormula")}
    except Exception as exc:
        log.warning("PubChem lookup failed for %s: %s", name, exc)
        return None


def resolve_inci(
    inci: str,
    *,
    db: IngredientDatabase | None = None,
    fallback: str | None = None,
    check_cosing: bool = False,
) -> Ingredient:
    """Resolve an INCI name (or synonym) to an Ingredient.

    Order: curated base -> (optional) PubChem fallback. The result always
    carries its data source so downstream surfaces can badge it.
    """
    database = db or load_database()
    found = database.get(inci)
    if found is not None:
        result = found.model_copy(deep=True)
    elif fallback == "pubchem":
        hit = _pubchem_lookup(inci)
        if hit and hit.get("smiles"):
            smiles = str(hit["smiles"])
            result = Ingredient(
                inci=inci.strip(),
                canonical_name=inci.strip(),
                smiles=smiles,
                category="other",
                notes=f"Resolvido via PubChem (formula {hit.get('formula')}). Nao curado.",
                source=IngredientSource.PUBCHEM,
            )
        else:
            result = Ingredient(
                inci=inci.strip(),
                canonical_name=inci.strip(),
                category="other",
                notes="Nao encontrado na base curada nem no fallback externo.",
                source=IngredientSource.UNRESOLVED,
            )
    else:
        result = Ingredient(
            inci=inci.strip(),
            canonical_name=inci.strip(),
            category="other",
            notes="Nao encontrado na base curada. Use --fallback pubchem para resolucao externa.",
            source=IngredientSource.UNRESOLVED,
        )

    if result.descriptors is None and result.smiles:
        result.descriptors = compute_descriptors(result.smiles)
    if result.hlb is None and result.descriptors is not None:
        result.hlb = estimate_hlb(result)
    if result.hsp is None:
        result.hsp = estimate_hsp(result)
    if check_cosing:
        result.cosing = get_cosing_restriction(result.inci)
    return result


_COSING_PATH = Path(str(resources.files("xenoblx").joinpath("data/cosing_restrictions.yaml")))


def get_cosing_restriction(inci: str) -> dict[str, object] | None:
    if not _COSING_PATH.exists():
        return None
    raw = yaml.safe_load(_COSING_PATH.read_text(encoding="utf-8"))
    for entry in raw.get("restrictions", []):
        names = [entry["inci"].casefold()] + [s.casefold() for s in entry.get("synonyms", [])]
        if inci.strip().casefold() in names:
            result: dict[str, object] = dict(entry)
            return result
    return None

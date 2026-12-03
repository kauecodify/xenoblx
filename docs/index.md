# xenoblx — quickstart

xenoblx e um framework de formulacao cosmestica computacional auditavel:
quimica molecular (RDKit) + regras fisico-quimicas em YAML + termodinamica
de misturas (HSP) + otimizacao multiobjetivo (Optuna) + relatorio de
discurso transparente. Nao e prescricao medica.

## Instalacao

```bash
pip install xenoblx-core          # framework
pip install "xenoblx-core[dev]"   # + pytest, mypy, ruff
```

Ou do codigo-fonte:

```bash
git clone https://github.com/kauecodify/xenoblx.git
cd xenoblx/core && pip install -e .
```

## 3 comandos para resolver um ingrediente

```bash
xenoblx resolve "Niacinamide"                 # nome canonico, SMILES, categoria
xenoblx resolve "Niacinamide" --show-descriptors   # + MW, LogP, TPSA, HBD/HBA
xenoblx resolve "Ingrediente Desconhecido" --fallback pubchem  # nunca fica bloqueado
```

Cada descritor vem com explicacao em linguagem leiga.

## Avaliar uma formula

```bash
xenoblx evaluate --formula docs/examples/serum-niacinamide.yaml
xenoblx report   --formula docs/examples/serum-niacinamide.yaml   # relatorio de discurso
xenoblx predict  --formula docs/examples/serum-niacinamide.yaml --show-hsp  # estabilidade HSP
xenoblx optimize --formula docs/examples/serum-niacinamide.yaml --space docs/examples/optimization-space.yaml --weights docs/examples/weights.yaml
```

## App web (mesa de formulacao, esfera HSP 3D, molecula 3D)

```bash
cd ../app
pip install -e .
PYTHONPATH=src:../core/src uvicorn xenoblx_app.main:app
# UI: http://127.0.0.1:8000/ui/   API docs: http://127.0.0.1:8000/docs
```

Ou com Docker (um comando):

```bash
docker compose up --build
```

## Arquitetura em camadas

| Camada | Entrada | Saida | Garantia |
|---|---|---|---|
| `resolve` | INCI | Ingredient (SMILES, descritores RDKit, HLB, HSP) | fonte declarada (curado/PubChem/COSING) |
| `observe` | Formula | Observation[] (nunca score unico) | regra + fonte + confianca + subestrutura |
| `predict` | Formula | StabilityReport | modelo declarado + limitacoes + disclaimer |
| `optimize` | Formula + espaco | OptimizationRun | seed + pesos + versoes (reproduzivel) |
| `discourse` | tudo acima | relatorio Markdown | secoes visto/esperado/discordam |

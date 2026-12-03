# CONTRIBUTING.md

Contribuir para o Xenoblx não exige programar: a maioria das extensões
(ingredientes, regras, calibrações de biossensor, pautas do CédulaViva)
é feita editando arquivos YAML e abrindo um Pull Request.

## Regras de ouro

1. Nunca apresentar output como prescrição médica ou garantia de
   segurança. Toda inferência leva disclaimer + confiança.
2. Código em inglês, sem comentários; documentação e UI em pt-BR e
   en-US.
3. Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `chore:`).
4. Toda observação aponta para regra + fonte. Regra sem fonte não entra.
5. Dados pessoais nunca saem do dispositivo (LGPD): o CédulaViva usa
   apenas localStorage.

## Ambiente de desenvolvimento

```bash
git clone https://github.com/kauecodify/xenoblx.git
cd xenoblx/core
pip install -e ".[dev]"
pytest
mypy src/xenoblx
ruff check src/xenoblx tests
```

Para o app:

```bash
cd ../app
pip install -e .
PYTHONPATH=src:../core/src pytest
```

Para o app web local:

```bash
cd ../app
PYTHONPATH=src:../core/src uvicorn xenoblx_app.main:app --reload
# UI em http://127.0.0.1:8000/ui/  |  API docs em /docs
```

## Contribuir com um INGREDIENTE (YAML, sem código)

Edite `core/src/xenoblx/data/ingredients.yaml`:

```yaml
- inci: Meu Ingrediente
  canonical_name: Meu Ingrediente
  synonyms: ["nome popular"]
  smiles: "CCO"            # opcional, mas desejado
  category: emollient
  typical_use_pct_min: 0.5
  typical_use_pct_max: 10.0
  ph_stability_range: [4.0, 8.0]
  incompatibilities: ["strong oxidizers"]
  cost_per_kg: 42.0
  notes: "Explicacao em uma linha para leigos."
```

Checklist do PR de ingrediente:

- [ ] `inci` em caixa padrão INCI (inglês).
- [ ] Se houver SMILES, valide em PubChem e cite a URL nos notes.
- [ ] `category` usa uma categoria já existente (veja `xenoblx list`).
- [ ] `notes` explica em linguagem leiga.

O CI valida o schema e roda os testes de integridade da base
(`tests/test_data_integrity.py`).

## Contribuir com uma REGRA (YAML, sem código)

Edite `core/src/xenoblx/data/rules/skincare.yaml` (ou `haircare.yaml`):

```yaml
- id: SKIN-055
  severity: medium
  when:
    kind: pct_above
    ingredient: Retinol
    value: 1.0
  message: "Retinol acima de 1%: risco de irritacao para uso diario."
  message_en: "Retinol above 1%: daily-use irritation risk."
  rationale: "Retinoides em alta concentracao causam descamacao; fonte declara faixa segura de 0.1-1%."
  confidence: 0.7
  source: "Monografia de retinoides topicos (referencia aberta)"
  category: skincare
```

Kinds de condição suportados pelo motor: `ingredient`,
`ingredient_any`, `ingredient_absent`, `ingredient_count_above`,
`pct_above`, `pct_above_any`, `pct_below`, `sum_pct_above`,
`category_sum_pct_above`, `category_absent`, `category`, `ph_outside`,
`ph_below`, `ph_above`, `ph_missing`, `total_pct_above`.

Checklist do PR de regra:

- [ ] `id` único, prefixo SKIN-/HAIR-.
- [ ] `source` cita a referência (monografia, regulamento, COSING).
- [ ] `rationale` explica em linguagem leiga (é o que o usuário lê ao
      expandir "Por que isso dispara?").
- [ ] `confidence` declarado honestamente (0.5 quando em dúvida).
- [ ] Adicione um fixture de usabilidade se a condição for nova
      (`observe.rule_usability_fixtures` gera automaticamente para
      condições conhecidas).

## Contribuir com calibração de biossensor (YAML)

Crie `core/src/xenoblx/data/calibrations/meu-substrato-v1.yaml` com pares
RGB → pH e `validated: false` até validação laboratorial independente.
Substratos não validados exibem aviso automático de confiança reduzida.

## Contribuir com pauta no CédulaViva

Edite o array `DEMANDS` em `cedulaviva/app.js` (ou abra issue sugerindo
a pauta + fonte legal). Toda pauta cita a fonte (lei, decreto, programa).

## Revisão

- Mantenedores revisam schema, fonte e linguagem leiga.
- CI verde é obrigatório (lint, mypy strict, testes, cobertura ≥ 80%).
- PRs de dados (YAML) têm prioridade de revisão.

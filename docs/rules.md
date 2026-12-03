# Guia de contribuicao de regras (YAML, sem codigo)

As regras do motor `observe` vivem em:

- `core/src/xenoblx/data/rules/skincare.yaml`
- `core/src/xenoblx/data/rules/haircare.yaml`

Cada regra e um documento YAML validado pelo schema Pydantic `Rule`:

```yaml
- id: SKIN-055
  severity: medium          # info | low | medium | high | critical | regulatory
  when:
    kind: pct_above
    ingredient: Retinol
    value: 1.0
  message: "Retinol acima de 1%: risco de irritacao para uso diario."
  message_en: "Retinol above 1%: daily-use irritation risk."
  rationale: "Retinoides em alta concentracao causam descamacao."
  confidence: 0.7
  source: "Monografia de retinoides topicos"
  category: skincare
  substructure_smarts: "CC(=O)O"   # opcional: desenha a subestrutura no painel
```

## Condicoes disponiveis

| kind | campos | dispara quando |
|---|---|---|
| `ingredient` | ingredient | o componente esta na formula |
| `ingredient_any` | ingredients | qualquer um esta |
| `ingredient_absent` | ingredient | o componente NAO esta (ex.: falta conservante) |
| `ingredient_count_above` | category, value | mais de N componentes da categoria |
| `pct_above` | ingredient, value | % do componente acima do valor |
| `pct_above_any` | ingredients, value | qualquer % acima |
| `pct_below` | ingredient, value | % abaixo do valor |
| `sum_pct_above` | ingredients, value | soma dos % acima |
| `category_sum_pct_above` | category, value | soma da categoria acima |
| `category_absent` | category | nenhuma componente da categoria |
| `category` | category | ha ao menos uma da categoria |
| `ph_outside` | value, tolerance | pH fora de value +/- tolerance |
| `ph_below` / `ph_above` | value | pH abaixo/acima |
| `ph_missing` | - | pH nao informado |
| `total_pct_above` | value | soma total dos % acima |

## Regras de qualidade

1. `source` obrigatorio: monografia, regulamento ou COSING.
2. `rationale` em linguagem leiga — e o que o usuario le ao expandir
   "Por que isso dispara?".
3. `confidence` honesto; 0.5 quando em duvida.
4. Toda regra nova precisa passar no CI, que roda os fixtures de
   usabilidade (`xenoblx fixtures` demonstra cada regra disparando).

## Testando localmente

```bash
cd core
xenoblx fixtures            # mostra a formula que dispara cada regra
pytest tests/test_observe.py
```

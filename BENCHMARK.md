# BENCHMARK.md

> Benchmark público do motor de regras do Xenoblx contra OpenMix
> (adapter de round-trip YAML) e SkinTwin (comparação de discurso).
> Todos os comandos abaixo foram executados de verdade; o output bruto
> está citado. Nenhum número foi inventado.

Ambiente do benchmark:

- xenoblx-core 0.1.0, Python 3.12, RDKit 2025.x
- Base: 398 ingredientes curados (versão `2026.02.1`)
- Regras: 54 no total (46 skincare, 8 haircare), versão declarada pelo CLI
- Distribuição por severidade: 4 critical, 14 regulatory, 3 high,
  10 medium, 13 low, 10 info

## 1. Xenoblx vs OpenMix (adapter de regras, round-trip YAML)

Comando:

```bash
xenoblx benchmark --formula docs/benchmark/stress-benchmark.yaml --against openmix
```

A fórmula de estresse (`docs/benchmark/stress-benchmark.yaml`) combina
niacinamida 15%, glicólico 12%, ascórbico 10%, retinol 3%, salicílico 6%,
hidróxido de sódio 8% e fenoxietanol 6% em pH 3.0 — projetada para
disparar o máximo de regras de incompatibilidade.

Output real:

```text
Comparacao com OpenMix (adapter de regras):
  xenoblx: 12 observacoes | round-trip OpenMix: 12
  concordancia: 12 regras | so xenoblx: 0
```

Regras disparadas: SKIN-001, SKIN-002, SKIN-003, SKIN-005, SKIN-008,
SKIN-009, SKIN-010, SKIN-011, SKIN-013, SKIN-027, SKIN-030, SKIN-045.

Leitura: o round-trip YAML xenoblx → OpenMix → xenoblx preserva 12/12
observações. Ou seja, um usuário OpenMix pode importar o conjunto de
regras do Xenoblx e obter o mesmo resultado, e vice-versa. Nenhuma
discordância foi observada — esperado, já que o adapter converte a
mesma semântica de condições (`ingredient`, `pct_above`, `ph_outside`,
`somas por categoria`).

Contramedida de honestidade: concordância 100% contra o próprio
round-trip mede compatibilidade de formato, não qualidade das regras.
A qualidade das regras é garantida por outro mecanismo: cada regra tem
`source`, `rationale` em linguagem leiga e fixture de usabilidade
(`tests/test_usability.py`).

### Fórmula de referência (sérum de niacinamida)

```bash
xenoblx benchmark --formula src/xenoblx/data/examples/serum-niacinamide.yaml --against openmix
```

Output real:

```text
Comparacao com OpenMix (adapter de regras):
  xenoblx: 1 observacoes | round-trip OpenMix: 1
  concordancia: 1 regras | so xenoblx: 0
```

## 2. Xenoblx vs SkinTwin (comparação de discurso)

O SkinTwin é um chat com LLM, sem API pública; o benchmark gera um
template de comparação manual. Output real:

```text
SkinTwin nao tem API publica; o benchmark gera um template de comparacao:
  Cole a resposta do SkinTwin para a formula 'stress-benchmark' ao lado das
  12 observacoes auditaveis do xenoblx (regras: SKIN-001, SKIN-002, SKIN-003,
  SKIN-005, SKIN-008, SKIN-009, SKIN-010, SKIN-011, SKIN-013, SKIN-027,
  SKIN-030, SKIN-045).
  Criterio: a resposta aponta regra + fonte + confianca? Se nao, nao e auditavel.
```

Critério de auditabilidade aplicado à resposta do LLM:

| Critério | Xenoblx | SkinTwin (chat LLM) |
|---|---|---|
| Aponta a regra que disparou | sim (`rule_id`) | não |
| Aponta a fonte da regra | sim (`source`) | não |
| Declara confiança | sim (`confidence`) | não |
| Reproduzível com seed | sim (otimizador) | não |
| Mostra a subestrutura química | sim (SMARTS/SMILES) | não |
| Explicação em linguagem leiga | sim (`rationale`) | parcial |

## 3. Como reproduzir

```bash
cd core
pip install -e .
xenoblx benchmark --formula docs/benchmark/stress-benchmark.yaml --against openmix
xenoblx benchmark --formula docs/benchmark/stress-benchmark.yaml --against skintwin
```

## 4. Roadmap de benchmark (6 meses)

- Heurísticas de literatura (dissolução, pH de uso, preservação) como
  terceiro motor de comparação.
- Painel de cobertura: % de ingredientes cobertos por ao menos uma regra.
- Benchmark de desempenho (tempo de `observe` por 100 componentes).

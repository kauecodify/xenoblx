# API (xenoblx-app)

Base local: `http://127.0.0.1:8000` — OpenAPI interativo em `/docs`.

Autenticação: header `X-API-Key: xenoblx-local-key` (configurável via
env `XENOBLX_API_KEY`). Endpoints de leitura usam rate limit público
(60 req/min por IP, configurável via `XENOBLX_PUBLIC_RATE_LIMIT`).

## Endpoints principais

| Método | Rota | Descrição |
|---|---|---|
| GET | `/v1/health` | status, versão, feature flags, disclaimer |
| GET | `/v1/resolve?inci=Niacinamide&show_descriptors=true&check_cosing=true` | resolve INCI → ingrediente completo |
| GET | `/v1/ingredients?q=niac&limit=50` | busca na base curada |
| GET | `/v1/rules` | todas as regras com fonte e confiança |
| GET | `/v1/rules/severity/{severity}` | filtra por severidade |
| POST | `/v1/evaluate` | observações + estabilidade HSP |
| POST | `/v1/report` | relatório de discurso (Markdown) |
| POST | `/v1/optimize` | otimização multiobjetivo + YAML/CSV reproduzíveis |
| POST | `/v1/suggest` | sugestões probabilísticas (sempre baixa confiança) |
| POST | `/v1/compare` | comparador lado a lado de fórmulas |
| POST | `/v1/cost` | calculadora de custo/kg |
| POST | `/v1/footprint` | pegada ambiental CO2/água |
| POST | `/v1/anvisa` | export para formulários ANVISA |
| GET | `/v1/obf?query=...` | Open Beauty Facts como fonte |
| POST | `/v1/openmix/import` / `/v1/openmix/export` | adapter OpenMix bidirecional |
| POST | `/v1/benchmark?engine=openmix|skintwin` | benchmark |
| GET | `/v1/usability-fixtures` | fixture que dispara cada regra |

## Extras sob feature flag

| Rota | Flag | Estado |
|---|---|---|
| POST `/v1/biosensor` | `XENOBLX_ENABLE_BIOSENSOR` | implementado (cor → pH com calibração por substrato) |
| POST `/v1/hair` | `XENOBLX_ENABLE_HAIR` | implementado (histórico → integridade da fibra) |
| POST `/v1/skin` | `XENOBLX_ENABLE_SKIN` | 501 deferred (requer pesos ONNX) |
| GET `/v1/exosome` | `XENOBLX_ENABLE_EXOSOME` | 501 deferred (pesquisa/curadoria) |

## Exemplo

```bash
curl -X POST http://127.0.0.1:8000/v1/evaluate \
  -H "Content-Type: application/json" \
  -H "X-API-Key: xenoblx-local-key" \
  -d '{"name":"serum","ph":5.5,"components":[{"inci":"Niacinamide","pct":5,"phase":"active"},{"inci":"Water","pct":95,"phase":"water"}]}'
```

Resposta (resumida): `formula`, `total_pct`, `observations[]` (cada uma
com `rule_id`, `severity`, `message`, `rationale`, `confidence`,
`source`, `matched_components`, `substructure_smiles`), `stability`
(modelo, risco, limitações, disclaimer) e `disclaimer` global.

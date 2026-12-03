# xenoblx

Framework de formulação cosmética computacional auditável, com aplicação
web completa e o CédulaViva 3D, uma cédula estudantil digital auditável.
Unido por um mesmo princípio: nenhuma inferência sem modelo declarado,
fonte citada e nível de confiança. Este projeto não é prescrição médica
nem garantia de segurança; toda saída carrega disclaimer explícito.

- **xenoblx-core** (Python, AGPL-3.0): quimioinformática + motor de regras
  + física de misturas + otimização multiobjetivo + relatório de discurso.
- **xenoblx-app** (FastAPI + PWA, MIT): mesa de formulação, painel de
  observações, esfera HSP 3D interativa, molécula 3D, otimizador,
  biblioteca, benchmark, biossensor e simulador capilar.
- **CédulaViva** (PWA standalone, MIT): cédula estudantil em 3D real com
  histórico de modificações campo a campo e mural de demandas comunitárias.

---

## Por que este projeto existe

As ferramentas atuais têm lacunas claras:

- RDKit resolve moléculas isoladas, mas não misturas.
- OpenMix é a referência mais próxima, porém recente (v0.3.x), focado em
  skincare, com UI mínima e sem física termodinâmica integrada.
- SkinTwin é um chat com LLM: criativo, mas não auditável nem reprodutível.
- HSPiT e PySFBox resolvem física de misturas, mas não falam a linguagem
  do formulador (INCI, concentração, pH, processo).

O xenoblx une esses mundos: rigor molecular (RDKit) + regras
físico-químicas auditáveis + termodinâmica de mistura (HSP) + otimização
multiobjetivo reproduzível + discurso transparente + interface acessível
a formuladores não programadores.

## Arquitetura em camadas (xenoblx-core)

| Camada | Entrada | Saída | Garantia ao usuário |
|---|---|---|---|
| `resolve` | nome INCI | nome canônico, SMILES, descritores RDKit (MW, LogP, TPSA, HBD, HBA, carga, anéis, aromaticidade), HLB estimado, HSP, categoria funcional | fonte declarada: curado, PubChem ou COSING |
| `observe` | fórmula | `Observation[]` (nunca um score único) | cada observação aponta regra + fonte + confiança + subestrutura RDKit que a acionou |
| `predict` | fórmula | `StabilityReport` (HSPiT sempre; PySFBox sob flag deferred) | modelo declarado, limitações listadas, confiança e disclaimer |
| `optimize` | fórmula + espaço + pesos | `OptimizationRun` (Optuna, TPE seeded) | seed + pesos + versão das regras + versão dos ingredientes exportados em YAML e CSV |
| `discourse` | tudo acima | relatório Markdown | seções "O que foi visto", "O que esperávamos", "Onde discordam", "Limitações" |

Extras do core: adapter OpenMix bidirecional (import/export de regras em
YAML), biossensor cor→pH (BioCosMe e pHigment, com calibração por
substrato), simulador capilar (histórico de tratamentos → integridade da
fibra + cronograma de reconstrução), Open Beauty Facts, export ANVISA,
pegada ambiental (CO2/água), cotação de custo com fornecedores,
comparador lado a lado e carregamento de plugins de regras.

### Base de dados

- `core/src/xenoblx/data/ingredients.yaml`: 398 ingredientes INCI com
  sinônimos, SMILES, categoria, faixa de uso, faixa de pH, incompatíveis,
  custo por kg e notas; 162 com SMILES verificados no PubChem.
- `core/src/xenoblx/data/rules/skincare.yaml`: 46 regras auditáveis.
- `core/src/xenoblx/data/rules/haircare.yaml`: 8 regras auditáveis.
- `core/src/xenoblx/data/cosing_restrictions.yaml`: restrições
  regulatórias da UE (COSING) consultadas pela camada resolve.
- `core/src/xenoblx/data/calibrations/`: perfis BioCosMe (batom) e
  pHigment (unha, tatuagem).
- `core/src/xenoblx/data/examples/`: sérum de niacinamida, hidratante,
  protetor solar, espaço de otimização e pesos.

Distribuição das 54 regras por severidade: 4 critical, 14 regulatory,
3 high, 10 medium, 13 low, 10 info.

## Aplicação web (xenoblx-app)

Backend FastAPI com endpoints `/v1/*`, autenticação por API key local
(header `X-API-Key`, padrão `xenoblx-local-key`), rate limit público
(60 req/min por IP) e feature flags por ambiente:

| Flag | Controla |
|---|---|
| `XENOBLX_ENABLE_BIOSENSOR` | endpoint `/v1/biosensor` (padrão ligado) |
| `XENOBLX_ENABLE_HAIR` | endpoint `/v1/hair` (padrão ligado) |
| `XENOBLX_ENABLE_BENCHMARK` | endpoint `/v1/benchmark` (padrão ligado) |
| `XENOBLX_ENABLE_SKIN` | `/v1/skin` — deferred, responde 501 (requer pesos ONNX) |
| `XENOBLX_ENABLE_EXOSOME` | `/v1/exosome` — deferred, responde 501 (pesquisa) |

Frontend PWA (HTML/CSS/JS puro, sem build step), servido em `/ui/`:

1. **Mesa de Formulação** — adicionar componentes em %, total sempre
   visível com aviso quando diferente de 100%, avaliação em tempo real.
2. **Painel de Observações** — agrupado por severidade, cada observação
   expansível com rationale em linguagem leiga e o desenho 2D da
   subestrutura RDKit que acionou a regra.
3. **Relatório** — discurso visto/esperado/discordâncias em Markdown,
   com download.
4. **Otimizador** — sliders de peso (custo, estabilidade, eficácia,
   aderência a regras), top-N com seed e versões, botão "abrir na mesa".
5. **Biblioteca** — busca de ingredientes com badge de fonte
   (curado / PubChem / COSING), descritores com tooltips leigos,
   molecula 3D via 3Dmol.js (SDF 3D do PubChem).
6. **Estabilidade** — esfera HSP 3D interativa (Three.js), arraste para
   rotacionar, pontos por fase, distância Ra e barra de risco.
7. **Benchmark** — comparação com OpenMix (round-trip de regras) e
   template de discurso para SkinTwin.
8. **Biossensor** — RGB → pH com calibração por substrato e aviso de
   confiança em substratos não validados.
9. **Simulador capilar** — timeline de tratamentos, integridade da fibra
   e cronograma de reconstrução.
10. **Configurações** — tema claro/escuro, idioma, modo aprendiz,
    disclaimers.

Transversal: i18n pt-BR/en-US, tema claro/escuro, atalhos de teclado
(`Ctrl+S` avalia; `/` foca a busca), modo aprendiz com tooltips extras,
persistência da fórmula em localStorage, manifest + service worker
(offline-first do app shell), WCAG AA (contraste, foco visível, aria-labels).

Visualização 3D obrigatória implementada: esfera HSP (Three.js) na aba
Estabilidade e molécula 3D (3Dmol.js) no card de ingrediente.

## CédulaViva 3D

Diretório `cedulaviva/`. Cédula estudantil digital auditável, sem
backend, dados apenas no dispositivo (LGPD). Design preto e branco; o
único acento de cor é o logotipo "CedulaViva" em ciano `#22d3ee`.

- **Cédula em 3D real**: perspectiva, rotação por arraste de mouse/toque,
  flip frente/verso, flutuação idle e brilho holográfico que segue o
  ângulo do ponteiro.
- **Frente**: foto (câmera ou upload, comprimida a 256px, um único
  botão — critério: atualizar em menos de 15 segundos), nome, matrícula,
  curso, instituição, validade, badge de versão `vN` e QR verificável
  (CDN com fallback determinístico offline).
- **Verso**: regras de uso, assinatura desenhada em canvas e observações
  (alergias/condições).
- **Histórico auditável**: cada salvamento cria uma versão com diff
  campo a campo (antes → depois) legível sem abrir código; cada campo
  alterado tem botão "restaurar", que cria uma nova versão — nada é
  apagado.
- **Compartilhamento**: link com hash base64url; importação só após
  confirmação explícita.
- **PWA**: manifest + service worker (instalável e offline), print-mode
  para a versão física em papel, tema claro/escuro, i18n pt-BR/en-US.
- **Comunidade**: mural com 12 demandas mapeadas com fonte legal
  (PNAES, Lei 12.933/2013, ID Jovem, Lei de Cotas, LBI, PROIES), voto
  local e anônimo por padrão. Integrações institucionais (validação por
  API da universidade, gov.br/ID Jovem, mural geolocalizado, export de
  pauta em PDF para DCE/CA, notificações push, modo assembleia, timeline
  de conquistas) estão mapeadas em `USABILITY.md` seção 1.5 como fases
  seguintes.

```bash
python -m http.server -d cedulaviva 8080
# http://localhost:8080
```

## Início rápido

### Framework (CLI)

```bash
cd core
pip install -e .

xenoblx resolve "Niacinamide" --show-descriptors
xenoblx evaluate  --formula src/xenoblx/data/examples/serum-niacinamide.yaml
xenoblx report    --formula src/xenoblx/data/examples/serum-niacinamide.yaml
xenoblx predict   --formula src/xenoblx/data/examples/serum-niacinamide.yaml --show-hsp
xenoblx optimize  --formula src/xenoblx/data/examples/serum-niacinamide.yaml \
                  --space src/xenoblx/data/examples/optimization-space.yaml \
                  --weights src/xenoblx/data/examples/weights.yaml
xenoblx benchmark --formula src/xenoblx/data/examples/serum-niacinamide.yaml --against openmix
xenoblx fixtures
```

### Aplicação web

```bash
docker compose up --build
# UI em http://localhost:8000/ui/  |  API docs em http://localhost:8000/docs
```

Ou em modo desenvolvimento:

```bash
cd app
pip install -e "../core" -e .
PYTHONPATH=src uvicorn xenoblx_app.main:app --reload
```

### Documentação do framework

```bash
pip install mkdocs && mkdocs serve
```

## Benchmark

Resultado real (fórmula de estresse com 12 incompatibilidades
propositalmente combinadas; detalhes em `BENCHMARK.md`):

```text
Comparacao com OpenMix (adapter de regras):
  xenoblx: 12 observacoes | round-trip OpenMix: 12
  concordancia: 12 regras | so xenoblx: 0
```

Contra SkinTwin (chat LLM sem API pública), o benchmark entrega um
template de comparação de discurso com o critério de auditabilidade:
a resposta aponta regra + fonte + confiança? Se não, não é auditável.

## Qualidade

- Testes: `pytest` no core (85+ testes, incluindo um teste de
  usabilidade por camada) e na app (15 testes de API + 9 specs E2E
  Playwright).
- Cobertura do core: 94% (meta ≥ 80%).
- Tipagem: `mypy --strict` verde.
- Lint: `ruff check` verde (line-length 120).
- CI GitHub Actions: lint + type + testes + cobertura no core, testes na
  app, E2E com chromium, build Docker e build MkDocs
  (`.github/workflows/ci.yml`).
- Playwright E2E cobre: carregar exemplo e avaliar, adicionar componente,
  trocar abas, busca na biblioteca, otimizador com sliders, leitura de
  biossensor, simulação capilar, persistência de tema e geração de
  relatório.

## Estrutura do repositório

```text
core/      xenoblx-core (AGPL-3.0) — camadas resolve/observe/predict/optimize/discourse
app/       xenoblx-app (MIT) — FastAPI + frontend PWA
cedulaviva/ CédulaViva 3D (MIT) — cédula estudantil auditável standalone
docs/      ADR, MkDocs (quickstart, regras, API, CédulaViva), DEMO
USABILITY.md  matriz de usabilidade: 17 sistemas + 8 módulos do CédulaViva
BENCHMARK.md  benchmark público com output real
ROADMAP.md    plano de 6 meses
STATUS.md     estado por fase (feito, faltante, riscos)
CONTRIBUTING.md  como contribuir com ingredientes/regras em YAML
```

## Contribuir

A maioria das contribuições não exige código: ingredientes, regras,
calibrações de biossensor e pautas comunitárias entram via YAML. O guia
completo, com schema de cada arquivo e checklist de PR, está em
[CONTRIBUTING.md](CONTRIBUTING.md). Regras de ouro: toda regra cita
fonte; todo rationale é escrito em linguagem leiga; código em inglês sem
comentários; documentação e UI em pt-BR e en-US; Conventional Commits.

## Princípios

1. Nunca apresentar output como prescrição médica ou garantia de
   segurança. Sempre disclaimer + nível de confiança.
2. Toda inferência física declara o modelo usado e suas limitações.
3. Fato auditável e sugestão probabilística vivem em listas separadas,
   nunca misturados.
4. Dados pessoais nunca saem do dispositivo (LGPD).
5. Usabilidade é mensurável: cada superfície tem critério verificável em
   `USABILITY.md`.

## Licenças

- `core/` — AGPL-3.0 (o ADR registra a transição da licença BSD-3 do
  commit inicial).
- `app/` e `cedulaviva/` — MIT.

## Documentação

- ADR: [docs/adr/ADR-001-arquitetura-e-stack.md](docs/adr/ADR-001-arquitetura-e-stack.md)
- Matriz de usabilidade: [USABILITY.md](USABILITY.md)
- Benchmark: [BENCHMARK.md](BENCHMARK.md)
- Status por fase: [STATUS.md](STATUS.md) · Roadmap: [ROADMAP.md](ROADMAP.md)
- Demo: [docs/DEMO.md](docs/DEMO.md) (roteiro do GIF)
- MkDocs: `mkdocs serve` após `pip install mkdocs`

---

## English summary

xenoblx is an auditable computational cosmetic formulation framework
(AGPL-3.0 Python core) plus a full web application (MIT, FastAPI + PWA)
and CedulaViva 3D (MIT), an auditable digital student card.

Core layers: `resolve` (INCI to SMILES with RDKit descriptors, curated
398-ingredient database with PubChem/COSING fallback), `observe`
(YAML rules engine returning `Observation[]` with rule, source,
confidence and the RDKit substructure that triggered it; 46 skincare +
8 haircare rules), `predict` (Hansen Solubility Parameters phase
separation risk, model and limitations always declared), `optimize`
(Optuna multiobjective with reproducible seed/weights/versions export),
`discourse` (Markdown report: seen / expected / disagreements /
limitations).

The web app provides a formulation bench, severity-grouped observations
with 2D substructure drawings, an interactive Three.js HSP sphere, a
3Dmol.js molecule viewer, a reproducible optimizer, an ingredient
library with source badges, OpenMix/SkinTwin benchmark, a color-to-pH
biosensor with per-substrate calibration and a hair damage simulator.
PWA, offline-first shell, pt-BR/en-US, light/dark themes, keyboard
shortcuts and WCAG AA.

CedulaViva is a backend-free student card in real 3D (drag rotation,
flip, idle float, holographic shine), with a field-by-field audit
history (readable diffs and restore), camera/upload photo compressed to
256px, QR verification, canvas signature, print mode, share-via-link,
black and white design with a single cyan `#22d3ee` logo accent, and
full LGPD compliance: everything stays in localStorage.

Quick start:

```bash
docker compose up --build        # app at http://localhost:8000/ui/
cd core && pip install -e . && xenoblx resolve "Niacinamide" --show-descriptors
```

Not medical prescription. Every inference carries a disclaimer, a
declared model and a confidence level.

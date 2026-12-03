# ADR-001: Arquitetura e Stack do Xenoblx

- **Status:** Aceito
- **Data:** 2026-02-14
- **Fase:** 0 (Pesquisa e decisões de arquitetura)
- **Decisores:** manutenção do projeto xenoblx

## 1. Contexto

Ferramentas existentes de formulação cosmética computacional resolvem
problemas parciais e incompatíveis entre si:

- **RDKit** resolve moléculas isoladas com rigor (descritores, subestruturas,
  desenho 2D), mas não tem noção de mistura, concentração, pH ou processo.
- **OpenMix** (v0.3.x) é a referência mais próxima: motor de regras para
  skincare com formato declarativo, porém recente, focado em skincare,
  com UI mínima e sem camada de física termodinâmica integrada.
- **SkinTwin** é um chat com LLM: criativo e acessível, mas não auditável
  nem reprodutível (não se sabe qual regra ou fonte gerou a resposta).
- **HSPiT** e **PySFBox** resolvem física de misturas (Parâmetros de
  Solubilidade de Hansen, diagramas de fase), mas não falam a linguagem do
  formulador (INCI, concentração, pH, processo).
- **coscheminformatics** oferece raciocínio probabilístico sobre
  compatibilidade de ingredientes, sem garantia determinística.

O Xenoblx deve unir esses mundos: rigor molecular (RDKit) + regras
físico-químicas auditáveis + termodinâmica de mistura (HSP/PySFBox) +
otimização multiobjetivo + discurso transparente + UI acessível a
formuladores não programadores.

## 2. Comparativo técnico

| Critério | RDKit | OpenMix | HSPiT | PySFBox | coscheminformatics | SkinTwin | **Xenoblx** |
|---|---|---|---|---|---|---|---|
| Unidade de análise | Molécula isolada | Formulação (skincare) | Mistura | Mistura (fase) | Pares de ingredientes | Livre (chat) | Formulação completa |
| Linguagem do formulador | Não (SMILES/InChI) | Sim (INCI, %, pH) | Parcial | Não | Parcial | Sim (em texto) | Sim (INCI, %, pH, processo) |
| Regras auditáveis | Não (é biblioteca) | Sim (YAML) | Não | Não | Não (modelo) | Não (LLM) | Sim (YAML + schema + fonte) |
| Termodinâmica de mistura | Não | Não | Sim (HSP) | Sim (fase) | Não | Não | Sim (HSP sempre; fase sob flag) |
| Descritores moleculares | Sim (referência) | Não | Não | Não | Parcial | Não | Sim (via RDKit) |
| Otimização multiobjetivo | Não | Não | Não | Não | Não | Não | Sim (Optuna, reprodutível) |
| Reprodutibilidade | N/A | Parcial | N/A | N/A | Não | Não | Sim (seed + pesos + versão de regras) |
| UI para não programadores | Não | Mínima | Sim (desktop) | Sim (desktop) | Não | Sim (chat) | Sim (PWA offline-first) |
| Licença | BSD-3 | MIT | Proprietária (grátis) | LGPL | MIT | Fechado | AGPL-3.0 (core) / MIT (UI) |
| Lacuna principal | Não modela misturas | Sem física, sem otimização | Sem INCI/UX | Sem INCI/UX | Não determinístico | Não auditável | — |

**Conclusão:** nenhum sistema cobre o ciclo completo
`resolver → observar → prever → otimizar → explicar`. O Xenoblx não
substitui essas ferramentas: **orquestra** RDKit como motor molecular,
adopta o formato declarativo de regras como padrão (com adapter OpenMix
para compatibilidade), integra HSP como física padrão e PySFBox como
simulação pesada opcional, e mantém raciocínio probabilístico
(coscheminformatics) separado e rotulado como baixa confiança.

## 3. Decisões

### 3.1 Stack do framework (`xenoblx-core`)

| Camada | Escolha | Justificativa |
|---|---|---|
| Linguagem | Python 3.11+ | Ecossistema quimioinformático dominante |
| Modelos / validação | Pydantic v2 | Schemas de regras e ingredientes com validação estrita |
| Química | RDKit | Referência para descritores e subestruturas; BSD-3 |
| Dados | PyYAML + `data/*.yaml` | Regras contribuíveis sem código; diffável em Git |
| Números | NumPy / SciPy | Cálculo de HLB, mistura de HSP, distância Ra |
| Otimização | Optuna | Multiobjetivo (NSGA-II), estudos reproduzíveis com seed; MIT |
| Persistência | SQLite (padrão) / Postgres (opcional) | Zero-config local; migração simples |
| API | FastAPI | OpenAPI automático, async, tipado |
| CLI | argparse (stdlib) | Sem dependência extra; `xenoblx <comando>` |
| Qualidade | pytest, pytest-cov, mypy strict, ruff | Cobertura >= 80%, tipos estritos, lint único |

### 3.2 Stack da aplicação (`xenoblx-app`)

- Backend: FastAPI consumindo `xenoblx-core`, auth por API key local.
- Frontend: React + Vite + Tailwind, PWA via Workbox (esta entrega inclui
  um frontend PWA funcional em HTML/JS puro consumindo a API; a migração
  para React + Vite está no ROADMAP — ver `STATUS.md`, riscos).
- Offline-first: service worker + IndexedDB/localStorage; nenhuma imagem
  de pele sai do dispositivo por padrão (ONNX Runtime Web quando o módulo
  `xenoblx-skin` estiver habilitado).
- Empacotamento: Dockerfile multi-stage + docker-compose com um comando.

### 3.3 Persistência

- **Padrão:** SQLite local (arquivo `xenoblx.db`), zero configuração.
- **Opcional:** Postgres via `DATABASE_URL` (mesmo schema SQLModel).
- Dados curados (ingredientes e regras) vivem em YAML versionado no Git,
  não no banco; o banco guarda sessões, resultados de otimização e
  confirmações locais de ingredientes resolvidos via fallback externo.

### 3.4 Estratégia de dados: INCI → SMILES

1. **Base curada** (`core/src/xenoblx/data/ingredients.yaml`): fonte
   primária, revisada por humanos, com synonyms, categoria, faixa de uso,
   faixa de pH, incompatibilidades e custo.
2. **Fallback PubChem/COSING:** quando o INCI não está na base, consulta
   externa opcional (`--fallback pubchem`); o resultado vem sempre com
   badge de origem "não curado" e botão/comando para confirmar e promover
   à base local.
3. **Validação manual:** toda entrada promovida passa por revisão (PR em
   YAML); moléculas sem SMILES único (polímeros, extratos, misturas)
   ficam com `smiles: null` e `resolution: mixture_or_polymer`.
4. Ingredientes curados nunca são sobrescritos pelo fallback.

### 3.5 Licenças

- **`xenoblx-core` (framework):** AGPL-3.0 — copyleft de rede garante que
  melhorias no motor de regras voltem para a comunidade.
- **`xenoblx-app` (UI/aplicação):** MIT — máxima adoção e integração.
- **Nota:** o arquivo `LICENSE` raiz atual do repositório é BSD-3
  (commit inicial). A transição para o modelo dual (AGPL-3.0 no core,
  MIT na UI) está registrada como tarefa no `STATUS.md` e exige decisão
  explícita da manutenção antes do primeiro release público.

### 3.6 Princípios não negociáveis

1. Nunca apresentar output como prescrição médica ou garantia de
   segurança; sempre disclaimer + nível de confiança.
2. Toda inferência física declara modelo usado, limitações e confiança.
3. Observações, nunca scores únicos: o motor retorna `Observation[]` com
   regra, fonte, rationale e confiança.
4. Código em inglês; documentação e UI em pt-BR e en-US.
5. Conventional Commits.

## 4. Consequências

- Positivas: um único pipeline auditável; contribuição de regras sem
  código; física presente por padrão; resultados de otimização reproduzíveis.
- Negativas/custos: dependência de RDKit (pesada, ~100 MB); YAML como
  formato de regras exige schema e CI para evitar drift; o adapter OpenMix
  precisa acompanhar evoluções do formato upstream (v0.3.x).
- Reversão: as camadas são contratos Pydantic independentes; trocar
  RDKit por outra lib afetaria apenas `resolve` e `observe`.

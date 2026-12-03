# STATUS.md

> Estado por fase: feito, faltante e riscos. Atualizado ao final de cada fase.

## Fase 0 — ADR

- Feito: `docs/adr/ADR-001-arquitetura-e-stack.md` com comparativo
  RDKit / OpenMix / HSPiT / PySFBox / coscheminformatics, escolha de stack,
  persistência, estratégia INCI→SMILES e licenças.
- Faltante: nada.
- Riscos: LICENSE raiz ainda é BSD-3-Clause (commit inicial); o ADR registra
  a transição para AGPL-3.0 (core) / MIT (app, UI, CédulaViva). A troca do
  arquivo LICENSE na raiz é tarefa pendente do mantenedor (`low risk`).

## Fase 0.5 — Matriz de usabilidade

- Feito: `USABILITY.md` com 17 sistemas + 8 módulos do CédulaViva
  (colunas Sistema | Integração | Superfície UX | Usuário vê/faz/recebe),
  checkpoints por fase e critérios de aceitação. Nenhuma linha vazia;
  não integrados marcados `deferred` com justificativa e fase prevista.
- Faltante: revisão pós-feedback da comunidade.
- Riscos: linhas `deferred` (PySFBox, skin, exosome, integrações
  institucionais do CédulaViva) dependem de fatores externos.

## Fase 1 — xenoblx-core

- Feito: camadas `resolve`, `observe`, `predict`, `optimize`, `discourse`;
  CLI `xenoblx` completa; base de 398 ingredientes (162 com SMILES
  verificados no PubChem); 54 regras (46 skincare + 8 haircare); adapters
  OpenMix; biosensor (BioCosMe/pHigment); hair; extras (Open Beauty Facts,
  ANVISA, pegada ambiental, cotação, comparador, plugins); testes
  unitários + testes de usabilidade por camada; mypy strict; ruff;
  cobertura 94% (meta ≥ 80%).
- Faltante: nada bloqueante.
- Riscos: PubChem pode renomear campos (já aconteceu:
  `CanonicalSMILES` → `ConnectivitySMILES`); o fallback é tolerante.

## Fase 2 — xenoblx-app

- Feito: FastAPI com todos os endpoints `/v1/*`, rate limit público,
  API key local, feature flags; frontend PWA vanilla (index/styles/app.js)
  com Mesa, Observações (SmilesDrawer), Relatório, Otimizador (sliders +
  top-N + abrir na mesa), Biblioteca com badges de fonte, Estabilidade com
  esfera HSP 3D (Three.js), Benchmark, Biossensor, Simulador capilar,
  Configurações; i18n pt-BR/en-US; tema claro/escuro; atalhos Ctrl+S e "/";
  modo aprendiz; persistência em localStorage; manifest + service worker;
  15 testes de API; 9 specs Playwright E2E.
- Faltante: React + Vite + Tailwind (decisão pragmática: PWA vanilla
  entrega os mesmos critérios de usabilidade com zero build step; migração
  React registrada como tarefa futura); ESLint/Prettier/TS strict (não se
  aplicam ao JS vanilla; aplicam-se pós-migração).
- Riscos: Playwright chromium não roda no sandbox de desenvolvimento
  (faltam libs de sistema); os specs E2E viram skip local e rodam no CI
  (job dedicado com `npx playwright install --with-deps chromium`).

## Fase 3 — Diferenciais

- Feito: auditabilidade total (toda observação aponta regra + fonte +
  confiança); regras contribuível sem código (YAML + schema + fixture
  automático); física por padrão (HSP sempre, PySFBox sob flag deferred);
  otimização reprodutível (seed, pesos, versões em CSV+YAML); discurso
  multi-perspectiva; Open Beauty Facts; export ANVISA; pegada ambiental
  CO2/água; cotação de fornecedores; tooltips leigos; atalhos; modo
  aprendiz; comparador lado a lado; CédulaViva: voto anônimo local, mural
  de 12 pautas com fonte, notificações locais no service worker.
- Faltante: API pública hospedada (código e rate limit prontos; publicar
  é decisão de infra do mantenedor); marketplace de plugins (engine de
  `load_plugin_rules` pronta; UI de instalação é fase seguinte);
  integrações institucionais do CédulaViva (validação universidade,
  gov.br/ID Jovem, geo-mural, PDF de pauta, modo assembleia, timeline).
- Riscos: integrações externas dependem de credenciamento (gov.br) e
  acordos (universidades); nenhuma bloqueia o escopo offline atual.

## Fase 4 — CédulaViva 3D

- Feito: `cedulaviva/` modularizado (index.html + app.js + styles.css +
  manifest + sw.js); cédula em 3D real (perspectiva, rotação por arraste,
  flip frente/verso, flutuação idle, brilho holográfico que segue o
  ângulo); frente com foto (upload ou câmera, comprimida a 256px, um
  único botão), nome, matrícula, curso, instituição, validade, badge vN,
  QR (CDN com fallback determinístico offline); verso com regras de uso,
  assinatura em canvas, observações; histórico auditável campo a campo
  com diff legível e restore; compartilhamento por link com hash;
  print-mode; PWA; tema claro/escuro; i18n; design P&B com único acento
  no logo #22d3ee; LGPD (tudo em localStorage).
- Faltante: validação institucional e demais módulos remotos (ver Fase 3).
- Riscos: `confirm()` do compartilhamento usa dialog nativo (aceitável
  para o critério de simplicidade).

## Fase 5 — Entregáveis finais

- Feito: README detalhado (pt-BR + en-US, sem emoji); USABILITY.md
  revisado com CédulaViva; ADR; BENCHMARK.md com output real do CLI;
  CONTRIBUTING.md (regras e ingredientes em YAML); ROADMAP.md (6 meses);
  docs MkDocs (quickstart, guia de regras, API, CédulaViva); CI GitHub
  Actions (lint + type + testes + cobertura + E2E + build Docker);
  docs/DEMO.md com roteiro de gravação do GIF; Docker multi-stage +
  docker-compose.
- Faltante: GIF gravado (não é possível gravar vídeo no ambiente;
  `docs/DEMO.md` traz o roteiro pronto + script de captura); publicação
  no PyPI.
- Riscos: manter 54 regras exigirá curadoria contínua; CONTRIBUTING.md
  prevê o fluxo de PR por YAML.

## Dívidas técnicas conhecidas

- Migração do frontend vanilla para React + Vite + Tailwind (ADR registra
  a decisão de adiar).
- LICENSE raiz BSD-3 → AGPL-3.0.
- E2E no CI precisa de runner com suporte a chromium headless.
- `xenoblx-skin` e `xenoblx-exosome` seguem 501 até haver pesos ONNX e
  curadoria científica.

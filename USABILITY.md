# USABILITY.md — Matriz de Usabilidade e Integração (Fase 0.5)

> Artefato vivo. Revisado ao final de cada fase. Nenhuma linha pode ficar
> vazia; sistemas não integrados em uma fase são marcados como `deferred`
> com justificativa e fase prevista.

Legenda de estado: `planned` (mapeado, não implementado) · `implemented`
(entregue na fase indicada) · `deferred` (postergado com justificativa).

Superfícies de UX: `CLI` (comando `xenoblx`), `API` (FastAPI `/v1/*`),
`UI` (frontend PWA `xenoblx-app`).

## 1. Matriz principal

| # | Sistema | Ponto de integração no Xenoblx | Superfície de UX | O que o usuário final vê, faz e recebe |
|---|---|---|---|---|
| 1 | **RDKit** | Camada `resolve` (SMILES + descritores MW, LogP, TPSA, HBD, HBA, carga, anéis, aromaticidade) e camada `observe` (SMARTS de subestruturas para disparo de regras). **Estado:** `implemented` (Fase 1) | UI: card do ingrediente com MW, LogP, TPSA, HBD/HBA e tooltips em linguagem leiga; painel de observações desenha a subestrutura disparadora (MolDraw2D). CLI: `xenoblx resolve "Niacinamide" --show-descriptors`. API: `GET /v1/resolve?inci=...&show_descriptors=true` | **Vê:** descritores explicados em linguagem leiga, com o significado prático de cada um. **Faz:** resolve qualquer INCI da base em <= 3 comandos; inspeciona a subestrutura que acionou cada regra. **Recebe:** entendimento do POR QUÊ a regra disparou, não só de que disparou. |
| 2 | **OpenMix** | Adapter opcional `xenoblx.adapters.openmix` em `xenoblx-core`: importa/exporta YAML de regras no formato OpenMix (bidirecional) e script de benchmark. **Estado:** `implemented` (Fase 1, adapter; Fase 3, benchmark) | UI: botão "Comparar com OpenMix" na tela de fórmula. CLI: `xenoblx benchmark --against openmix`. API: `POST /v1/benchmark` com `engine=openmix` | **Vê:** relatório lado a lado indicando onde os dois motores concordam e discordam, com a regra responsável por cada diferença. **Faz:** importa regras próprias do OpenMix sem reescrever nada. **Recebe:** garantia de compatibilidade bidirecional com o ecossistema OpenMix. |
| 3 | **HSPiT** | Camada `predict`: Parâmetros de Solubilidade de Hansen estimados por grupos contributivos (implementação própria inspirada na metodologia HSPiT), risco de separação de fases via distância Ra entre fases. **Estado:** `implemented` (Fase 1) | UI: aba "Estabilidade" com esfera HSP 3D interativa (Three.js) e barra de risco. CLI: `xenoblx predict --formula f.yaml --show-hsp`. API: `POST /v1/evaluate?include_stability=true` | **Vê:** risco estimado de separação, valores HSPD por fase e a explicação do modelo. **Faz:** compara fases e entende qual ingrediente puxa a mistura para fora da esfera. **Recebe:** disclaimer explícito de que é estimativa (modelo declarado, limitações e nível de confiança). |
| 4 | **PySFBox** | Camada `predict`, atrás de flag `--heavy-sim`; integração via adapter (não é dependência padrão do core). **Estado:** `deferred` — justificativa: PySFBox não possui API estável publicada no PyPI no momento da Fase 1; o contrato `HeavySimResult` já existe e o adapter entra na Fase 3 quando a dependência madura for confirmada | UI: toggle "Simulação de fase (lento)" na aba Estabilidade, barra de progresso com estimativa de tempo, resultado em diagrama de fases. CLI: `xenoblx predict --heavy-sim`. API: `POST /v1/evaluate?heavy_sim=true` (responde 501 enquanto `deferred`) | **Vê (quando implementado):** diagrama de fases da formulação. **Faz:** escolhe conscientemente o custo computacional antes de rodar. **Recebe:** estimativa de tempo antes da execução e resultado em diagrama, além do relatório textual. |
| 5 | **coscheminformatics** | Camada `observe` como raciocínio opcional: sugestões probabilísticas de compatibilidade, sempre separadas das regras determinísticas e rotuladas. **Estado:** `implemented` (Fase 1, camada `suggest` com heurística probabilística declarada; adapter direto ao projeto upstream na Fase 3) | UI: painel "Sugestões probabilísticas" visualmente separado das regras, sempre marcado "baixa confiança". CLI: `xenoblx suggest --formula f.yaml --probabilistic`. API: `POST /v1/suggest` | **Vê:** sugestões de compatibilidade com score de confiança e fonte do modelo. **Faz:** distingue fato auditável (regra determinística) de sugestão especulativa. **Recebe:** duas listas nunca misturadas — observações (fatos) e sugestões (probabilidades). |
| 6 | **SkinTwin** | Apenas benchmark e comparação de discurso (não há integração em runtime). **Estado:** `implemented` (Fase 3, seção comparativa em `BENCHMARK.md`; sem chamada automática — o chat é fechado e sem API pública) | UI: página "Comparar com SkinTwin" mostrando resposta do chat ao lado da observação auditável do Xenoblx (colagem manual). CLI: `xenoblx benchmark --against skintwin` (gera template de comparação). API: nenhuma | **Vê:** a resposta do LLM ao lado da observação rastreável, com regra, fonte e confiança. **Faz:** julga a diferença entre "opinião criativa" e "observação rastreável". **Recebe:** critério explícito de auditabilidade para comparar os dois discursos. |
| 7 | **SGA-U-Net** | Módulo opcional `xenoblx-skin` (extra do core) para métricas de qualidade de pele (hidratação, brilho, sebo, elasticidade) a partir de foto; inferência no navegador via ONNX Runtime Web. **Estado:** `deferred` — justificativa: requer pesos do modelo e pipeline ONNX; feature flag `XENOBLX_ENABLE_SKIN`, previsto para a Fase 3 | UI: aba "Minha pele" com upload de foto padronizada, gráfico de evolução semanal e métricas com intervalo de confiança. CLI: `xenoblx skin --image foto.jpg`. API: `POST /v1/skin` (feature flag) | **Vê:** métricas de pele ao longo do tempo com intervalo de confiança. **Faz:** acompanha a própria pele semanalmente, processando tudo localmente no dispositivo. **Recebe:** sugestões de ingredientes compatíveis com o perfil observado, sem que nenhuma imagem saia do aparelho por padrão. |
| 8 | **Skyntri** | Mesmo módulo `xenoblx-skin`: detecção de preocupações visíveis (acne, cravos, manchas, olheiras). **Estado:** `deferred` — mesma justificativa e flag de SGA-U-Net | UI: cards de preocupação com severidade e botão "sugerir rotina" que abre a mesa de formulação pré-preenchida. CLI: `xenoblx skin --image foto.jpg`. API: `POST /v1/skin` (feature flag) | **Vê:** preocupações detectadas com severidade. **Faz:** passa da foto para uma fórmula inicial em dois cliques. **Recebe:** fórmula pré-preenchida na mesa, com todas as observações de regra visíveis desde o primeiro clique. |
| 9 | **BioCosMe** | Módulo `xenoblx-biosensor`: converte cor capturada em pH usando curva de calibração aberta (`calibrations/biocosme-v1.yaml`). **Estado:** `implemented` (Fase 2, engine cor→pH + perfil de calibração; captura por câmera na Fase 3) | UI: aba "Ler biossensor" com câmera do celular, guia de enquadramento, leitura em tempo real, histórico e alerta de variação. CLI: `xenoblx biosensor --image batom.jpg --calibration biocosme-v1`. API: `POST /v1/biosensor` (feature flag) | **Vê:** leitura de pH estimada com intervalo de confiança da calibração e histórico das medições. **Faz:** mede pH salivar sem equipamento laboratorial, usando a câmera do celular. **Recebe:** alerta quando a variação entre leituras sai da faixa esperada, dentro do mesmo app das fórmulas. |
| 10 | **pHigment** | Mesma engine de cor→pH do `xenoblx-biosensor`, com perfis de calibração por substrato (batom, tatuagem, adesivo, unha). **Estado:** `implemented` (Fase 2, perfis por substrato) | UI: seletor de substrato antes da leitura; aviso de confiança menor em substratos não validados. CLI: `xenoblx biosensor --image x.jpg --calibration phigment-unha-v1`. API: `POST /v1/biosensor` (feature flag) | **Vê:** qual perfil de calibração está ativo e o nível de confiança dele. **Faz:** escolhe o substrato antes de ler. **Recebe:** a leitura acompanhada da declaração exata de confiança para o substrato escolhido. |
| 11 | **Perm** | Módulo `xenoblx-hair` (extra do core): simulação de dano capilar acumulado a partir de histórico de tratamentos (descoloração, progressiva, calor). **Estado:** `implemented` (Fase 2, motor de histórico + cronograma de reconstrução) | UI: aba "Simulador capilar" com timeline de tratamentos, estimativa de integridade da fibra e cronograma de reconstrução. CLI: `xenoblx hair --history history.yaml`. API: `POST /v1/hair` (feature flag) | **Vê:** integridade estimada da fibra capilar após cada tratamento da timeline. **Faz:** registra o histórico de tratamentos e simula cenários futuros. **Recebe:** cronograma de reconstrução sugerido, baseado nas regras de haircare auditáveis. |
| 12 | **GeomHair** | Mesmo módulo `xenoblx-hair`: componente geométrico/estrutural do dano (porosidade, cutícula, diâmetro da fibra). **Estado:** `implemented` (Fase 2, fator estrutural no cálculo de integridade) | UI: mesmo painel do simulador capilar, com detalhes estruturais por tratamento. CLI: `xenoblx hair --history history.yaml --show-structure`. API: `POST /v1/hair` (feature flag) | **Vê:** como cada tratamento afeta a estrutura da fibra (porosidade e cutícula). **Faz:** ajusta o plano de reconstrução conforme o dano estrutural estimado. **Recebe:** explicação de qual tratamento pesou mais na integridade e por quê. |
| 13 | **EV-Net** | Módulo `xenoblx-exosome` em modo pesquisa (feature flag `XENOBLX_ENABLE_EXOSOME`): anotação de exossomos ligados a endpoints cosméticos (colágeno, elastina, pigmentação). **Estado:** `deferred` — justificativa: escopo de pesquisa, exige curadoria científica dedicada e revisão por pares da base de anotações; previsto para a Fase 3 | UI: aba "Biblioteca de exossomos" (research mode) com curadoria aberta, links para estudos e pipeline reprodutível de anotação. CLI: `xenoblx exosome --annotate ev.yaml`. API: `POST /v1/exosome` (feature flag) | **Vê:** exossomos anotados por endpoint cosmético, com links de evidência. **Faz:** consulta evidências e contribui com anotações via PR em YAML. **Recebe:** pipeline reprodutível — cada anotação carrega fonte, método e versão. |
| 14 | **EVOmicsDB** | Fonte de dados do módulo `xenoblx-exosome`: base omica de referência para as anotações. **Estado:** `deferred` — mesma justificativa de EV-Net; o schema de anotação YAML já reserva o campo `evidence.evo_db_id` | UI: mesma biblioteca, com badge indicando a entrada EVOmicsDB de cada evidência. CLI: mesmo comando, com `--source evomicsdb`. API: `GET /v1/exosome/annotations` (feature flag) | **Vê:** cada anotação ligada ao seu registro de origem em EVOmicsDB. **Faz:** rastreia a evidência até a base omica. **Recebe:** rastreabilidade completa evidência → base → estudo. |
| 15 | **Optuna** | Camada `optimize`: otimização multiobjetivo (custo, estabilidade, eficácia, aderência a regras) com pesos configuráveis. **Estado:** `implemented` (Fase 1) | UI: sliders de peso, tabela de top-N fórmulas com botão "abrir na mesa", exportação com seed e versões. CLI: `xenoblx optimize --weights w.yaml`. API: `POST /v1/optimize` | **Vê:** top-N fórmulas com os pesos e versões que geraram cada resultado. **Faz:** ajusta pesos, abre qualquer resultado na mesa de formulação, exporta o YAML de reprodução. **Recebe:** sugestões reproduzíveis — qualquer pessoa reproduz o resultado a partir do YAML exportado em <= 2 comandos. |
| 16 | **PubChem** | Fallback de resolução INCI→SMILES quando o ingrediente não está na base curada. **Estado:** `implemented` (Fase 1, cliente de fallback com cache local; requisição de rede só sob `--fallback pubchem`) | UI: badge "Resolvido via PubChem" no card do ingrediente, com botão "confirmar e adicionar à base local". CLI: `xenoblx resolve "X" --fallback pubchem`. API: `GET /v1/resolve?inci=X&fallback=pubchem` | **Vê:** o dado resolvido marcado como fonte externa não curada. **Faz:** confirma e promove o ingrediente à base local (PR em YAML). **Recebe:** nunca fica bloqueado por ingrediente ausente, mas sempre sabe quando o dado veio de fonte externa. |
| 17 | **COSING** | Segunda fonte de fallback (referência regulatória da UE para INCI e restrições de uso). **Estado:** `implemented` (Fase 1, tabela de restrições curada a partir de COSING em `data/cosing_restrictions.yaml`; sincronização automática completa na Fase 3) | UI: badge "Restrição COSING" quando o uso excede o limite regulatório; badge de origem nos cards. CLI: `xenoblx resolve "X" --check-cosing`. API: campo `cosing` no payload de `/v1/resolve` e `/v1/ingredients` | **Vê:** restrições regulatórias (função permitida, concentração máxima) junto ao ingrediente. **Faz:** verifica se o % usado respeita o limite COSING antes de formular. **Recebe:** observação de severidade `regulatory` quando excede, com citação da fonte. |

## 2. Checkpoints de usabilidade dentro das fases

### Fase 1 — `xenoblx-core`

| Checkpoint | Critério verificável | Teste |
|---|---|---|
| Camada `resolve` | Um formulador obtem descritores legíveis de qualquer INCI da base em <= 3 comandos, entendendo o que cada descritor significa (explicação via `--explain-descriptors`) | `tests/test_usability.py::test_resolve_usability_three_commands` |
| Camada `observe` | Para cada regra existe um fixture que demonstra a observação gerada e a explicação em linguagem leiga exibida | `tests/test_usability.py::test_every_rule_has_friendly_message` |
| Camada `predict` | O relatório declara modelo usado, limitações e nível de confiança em linguagem acessível | `tests/test_usability.py::test_stability_report_declares_model_and_limits` |
| Camada `optimize` | Qualquer pessoa reproduz o resultado a partir do YAML exportado em <= 2 comandos | `tests/test_usability.py::test_optimization_reproducible_from_export` |
| Camada `discourse` | Um não-especialista lê o relatório e consegue explicar em 1 frase por que uma fórmula tem alerta (seções "O que foi visto", "O que esperávamos", "Onde discordam") | `tests/test_usability.py::test_report_has_three_plain_sections` |

### Fase 2 — `xenoblx-app`

| Checkpoint | Critério verificável |
|---|---|
| Mesa de Formulação | Montar uma fórmula simples em < 60 s sem tutorial; total de % sempre visível |
| Painel de Observações | Agrupado por severidade, expansível com rationale e subestrutura destacada; usuário explica o alerta sem abrir documentação externa |
| Relatório | Autoexplicativo (visto/esperado/discordâncias) + exportação Markdown |
| Otimizador | Sugestão reproduzível via YAML exportado (seed, pesos, versão das regras) |
| Biblioteca | Busca, detalhe com descritores e badge de fonte (curado / PubChem / COSING) |
| Configurações | Tema, idioma (pt-BR/en-US), modo offline |

### Fases 3–4

| Checkpoint | Critério verificável |
|---|---|
| Benchmark público | OpenMix + SkinTwin + heurísticas de literatura publicados em `BENCHMARK.md` |
| Usabilidade mensurável | Cada sistema integrado tem teste de usabilidade validado no CI (snapshot de relatório + tempo de tarefa) |
| Demo | Fluxo completo demonstrável: fórmula → observações → otimização → relatório |

## 3. Critérios de aceitação da matriz

- Toda linha tem superfície de UX concreta (tela, comando ou endpoint).
- Nenhum sistema é "mencionado" sem ponto de integração definido.
- Sistemas opcionais ficam atrás de feature flag e são documentados como
  extras (`xenoblx-skin`, `xenoblx-hair`, `xenoblx-biosensor`,
  `xenoblx-exosome`).
- A matriz é revisada ao final de cada fase e atualizada neste arquivo.

## 4. Histórico de revisão

| Fase | Data | Mudanças |
|---|---|---|
| 0.5 | 2026-02-14 | Matriz inicial criada: 17 sistemas mapeados |
| 1 | 2026-02-14 | RDKit, OpenMix (adapter), HSPiT, coscheminformatics, Optuna, PubChem e COSING marcados `implemented`; PySFBox, SGA-U-Net, Skyntri, EV-Net, EVOmicsDB marcados `deferred` com justificativa |
| 2 | 2026-02-14 | BioCosMe, pHigment, Perm, GeomHair marcados `implemented` (motor + calibração + histórico); endpoints feature-flag adicionados |

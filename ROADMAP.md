# ROADMAP.md — 6 meses

Ciclos de 2 semanas. Cada item cita a superfície de UX afetada
(CLI / API / UI / CédulaViva) e o checkpoint de usabilidade associado.

## Mês 1 — Consolidação do motor de regras

- Skincare: 46 → 80 regras (coloração, suncare, ácidos por pH real da
  fórmula). CLI `xenoblx list --category suncare`; UI Biblioteca filtra
  por categoria.
- Cobertura por categoria: skincare, haircare, color, suncare
  (Fase 3, item 7 do prompt-mestre).
- Novos fixtures de usabilidade automáticos por regra.
- Checkpoint: toda regra nova entra com fixture + rationale em leigo.

## Mês 2 — Biosensores e calibrações

- Captura de cor pela câmera do navegador na aba "Ler biossensor"
  (guia de enquadramento, leitura em tempo real, histórico, alerta de
  variação). UI + API `/v1/biosensor`.
- Calibrações adicionais de biossensor: adesivo, saliva validada,
  primeira calibração comunitária via PR em YAML.
- Checkpoint: medir pH com o celular em < 30 s e ver a confiança do
  substrato escolhido.

## Mês 3 — Open Beauty Facts e API pública

- Open Beauty Facts como fonte de dados de produto (importar composição
  por código de barras para a mesa). UI Biblioteca + API `/v1/obf`.
- API pública hospedada com rate limit (código já pronto), docs
  OpenAPI e chave gratuita.
- Checkpoint: importar um produto real do OBF e gerar o relatório
  auditável em < 2 minutos.

## Mês 4 — Marketplace de plugins de regras

- UI de instalação de pacotes de regras YAML (engine `load_plugin_rules`
  já existe no core). UI Configurações + CLI `xenoblx plugins install`.
- Assinatura/verificação de procedência do pacote (hash).
- Checkpoint: instalar um plugin de regras sem tocar no core e ver as
  observações novas na mesa.

## Mês 5 — CédulaViva institucional

- Validação institucional via API da universidade (pilot: uma
  instituição por tipo — federal, estadual, IF, particular).
- gov.br / ID Jovem (credenciamento + selo de elegibilidade).
- Mural geolocalizado por campus e export de pauta em PDF para DCE/CA.
- Checkpoint: cédula validada pela instituição em < 1 minuto, sem
  enviar dados para terceiros.

## Mês 6 — Modo assembleia e timeline

- Modo assembleia (projeção + contagem ao vivo + ata exportável).
- Timeline de conquistas da comunidade.
- Push notifications com VAPID (service worker já preparado).
- Benchmark público anual: heurísticas de literatura como terceiro motor.
- Checkpoint: assembleia com 50 participantes sem servidor próprio
  (rede local), ata exportada.

## Pós-roadmap (registrado, sem data)

- `xenoblx-skin` (SGA-U-Net + Skyntri) quando houver pesos ONNX
  publicados com licença compatível.
- `xenoblx-exosome` (EV-Net + EVOmicsDB) com curadoria científica
  dedicada.
- PySFBox adapter quando a API estiver estável no PyPI.
- Migração do frontend para React + Vite + Tailwind.

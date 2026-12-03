# CédulaViva 3D

Cédula estudantil digital com histórico auditável, entregue em
`cedulaviva/`. Compartilha com o Xenoblx os princípios de auditabilidade,
offline-first, i18n pt-BR/en-US e dados sob controle do usuário (LGPD).

## Rodar

```bash
python -m http.server -d cedulaviva 8080
# http://localhost:8080
```

Não há backend: tudo roda no navegador (localStorage).

## Cédula em 3D

- Perspectiva real e rotação por arraste (mouse/toque).
- Flip frente/verso com botão (ou arraste horizontal).
- Flutuação idle e brilho holográfico que segue o ângulo do ponteiro.
- Frente: foto (câmera ou upload, comprimida a 256px), nome, matrícula,
  curso, instituição, validade, badge de versão `vN`, QR (CDN com
  fallback determinístico offline).
- Verso: regras de uso, assinatura desenhada em canvas, observações
  (alergias/condições).

Critério de usabilidade: atualizar a foto em < 15 s com um único botão.

## Histórico auditável

Cada salvamento cria uma versão com timestamp e diff campo a campo
(antes → depois). A aba "Modificações" lista todas as versões; cada
campo alterado tem botão "restaurar", que aplica o valor anterior e cria
uma nova versão — nada é apagado. Critério: ler o diff sem abrir código.

## Comunidade

Aba com 12 demandas mapeadas com fonte legal (PNAES, Lei 12.933/2013,
ID Jovem, Lei de Cotas, LBI, PROIES). Voto local e anônimo por padrão.
Integrações institucionais (validação por API da universidade, gov.br/
ID Jovem, mural geolocalizado, PDF de pauta para DCE/CA, push, modo
assembleia, timeline de conquistas) estão mapeadas em `USABILITY.md`
(seção 1.5) como fases seguintes.

## Privacidade (LGPD)

Foto, assinatura, observações e votos ficam apenas em `localStorage`.
O link de compartilhamento codifica os dados na própria URL (base64url)
e só é importado após confirmação explícita.

## Design

Preto e branco (tema claro/escuro); único acento de cor: o logotipo
"CedulaViva" em ciano `#22d3ee`. Print-mode reproduz a frente da cédula
em papel (a rotação e o brilho são desativados via `@media print`).

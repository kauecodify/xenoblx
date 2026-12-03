# DEMO.md — Roteiro do GIF de demonstração

O ambiente de desenvolvimento do projeto não permite gravação de tela,
então o GIF ainda não existe no repositório. Este roteiro permite
gravar a demo em ~90 segundos com qualquer capturador (Peek, ScreenToGif,
Kap, `wcraft` ou o gravador do sistema). O resultado vai para
`docs/demo.gif` e é embutido no README.

## Pré-requisitos

```bash
docker compose up -d          # app em http://localhost:8000
# ou
cd app && PYTHONPATH=src:../core/src uvicorn xenoblx_app.main:app
```

## Cena 1 — Fórmula → Observações (~25 s)

1. Abrir `http://localhost:8000/ui/`.
2. Clicar "Carregar exemplo" (sérum de niacinamida). Mostrar o total de
   % na barra.
3. Clicar "Avaliar (Ctrl+S)". O painel de observações aparece com
   severidades coloridas.
4. Expandir "Por que isso dispara?" de uma regra com subestrutura — o
   desenho 2D da subestrutura (RDKit) aparece dentro do details.

## Cena 2 — Otimização (~20 s)

5. Ir para a aba "Otimizador". Mover dois sliders.
6. Clicar "Otimizar". Mostrar o top-5 com seed e versões.
7. Clicar "abrir na mesa" no resultado #1.

## Cena 3 — Estabilidade 3D (~15 s)

8. Ir para a aba "Estabilidade". Arrastar a esfera HSP (Three.js)
   mostrando as fases da fórmula como pontos 3D.

## Cena 4 — Relatório (~10 s)

9. Voltar à Mesa e clicar "Gerar relatório". Rolar o Markdown com as
   seções "O que foi visto / O que esperávamos / Onde discordam".

## Cena 5 — CédulaViva 3D (~20 s)

10. Servir `cedulaviva/` (`python -m http.server -d cedulaviva 8080`) e
    abrir `http://localhost:8080`.
11. Arrastar a cédula (rotação 3D), clicar "Virar carta".
12. Clicar "Atualizar foto", escolher uma imagem — a foto aparece na
    cédula em segundos (critério < 15 s).
13. Ir para "Modificações" e mostrar o diff campo a campo (antes →
    depois) e um botão "restaurar".

## Captura

```bash
# exemplo com ffmpeg (X11):
ffmpeg -f x11grab -framerate 12 -video_size 1280x800 -i :0.0 -vf "fps=12,scale=960:-1:flags=lanczos" -t 90 demo-raw.mp4
# converter para GIF:
ffmpeg -i demo-raw.mp4 -loop 0 docs/demo.gif
```

Depois de gravar, descomente a linha do GIF no README.md:

```markdown
![demo do fluxo completo](docs/demo.gif)
```

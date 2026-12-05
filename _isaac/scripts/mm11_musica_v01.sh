#!/bin/bash
# MM-11 · Luz do Mundo · clipe da música (ENSAIO, sem áudio, D-54). Conceito visual = PROPOSTA; tempos PROVISÓRIOS.
# Uso: bash _isaac/scripts/mm11_musica_v01.sh main <saida.mp4> [t0 t1]   (trecho opcional, em segundos)
#      bash _isaac/scripts/mm11_musica_v01.sh --bases <pasta> main <saida.mp4> [t0 t1]   (outra pasta de imagens)
# Sem loop: ao fim da música a operação volta à cozinha V03-01 (o último quadro já escurece para o brilho da lâmpada).
# PC de 16 GB: no máximo 3 renders ao mesmo tempo. Vídeo fica fora do Git (_isaac/out/ e Drive).
cd "$(dirname "$0")/../.." || exit 1
FONT=_isaac/fonts/CinzelDecorative-Bold.ttf
PRE=()
if [ "$1" = "--bases" ]; then PRE=(--bases "$2"); shift 2; fi
MODE="$1"; OUT="$2"; shift 2
python _isaac/scripts/mm11_musica_v01.py "${PRE[@]}" "$MODE" "$@" 2>/dev/null | ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 30 -i - \
  -vf "drawtext=fontfile=$FONT:text='ENSAIO':x=w-tw-36:y=h-th-30:fontsize=24:fontcolor=white@0.55:box=1:boxcolor=black@0.35:boxborderw=10" \
  -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -r 30 -movflags +faststart "$OUT"

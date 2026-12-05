#!/bin/bash
# MM-04 · Há Muito Tempo Atrás · clipe da música (ENSAIO, sem áudio, D-54).
# Uso: bash _isaac/scripts/mm04_musica_v01.sh main <saida.mp4> [t0 t1]   (trecho opcional, em segundos)
#      bash _isaac/scripts/mm04_musica_v01.sh loop <saida.mp4>
# PC de 16 GB: no máximo 3 renders ao mesmo tempo. Vídeo fica fora do Git (_isaac/out/ e Drive).
cd "$(dirname "$0")/../.." || exit 1
FONT=_isaac/fonts/CinzelDecorative-Bold.ttf
MODE="$1"; OUT="$2"; shift 2
python _isaac/scripts/mm04_musica_v01.py "$MODE" "$@" 2>/dev/null | ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 30 -i - \
  -vf "drawtext=fontfile=$FONT:text='ENSAIO':x=w-tw-36:y=h-th-30:fontsize=24:fontcolor=white@0.55:box=1:boxcolor=black@0.35:boxborderw=10" \
  -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -r 30 -movflags +faststart "$OUT"

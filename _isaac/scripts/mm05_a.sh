#!/bin/bash
# Uso: bash _isaac/scripts/mm05_a.sh main|loop <largura> <saida.mp4>   (ex.: 1920 ou 960 para prévia)
cd "$(dirname "$0")/../.." || exit 1
W=$2; H=$((W*9/16)); FONT=_isaac/fonts/CinzelDecorative-Bold.ttf
python _isaac/scripts/mm05_a.py "$1" "$W" | ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s ${W}x${H} -r 30 -i - \
  -vf "drawtext=fontfile=$FONT:text='ENSAIO':x=w-tw-36:y=h-th-30:fontsize=$((W/80)):fontcolor=white@0.55:box=1:boxcolor=black@0.35:boxborderw=10" \
  -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -r 30 -movflags +faststart "$3"

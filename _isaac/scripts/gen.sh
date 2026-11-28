#!/bin/bash
# Uso: bash _isaac/scripts/gen.sh <peça> <main|loop> <saida.mp4>   (peças: mm09, mm10, cozinha)
cd "$(dirname "$0")/../.." || exit 1
FONT=_isaac/fonts/CinzelDecorative-Bold.ttf
python _isaac/scripts/gen.py "$1" "$2" 2>/dev/null | ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 30 -i - \
  -vf "drawtext=fontfile=$FONT:text='ENSAIO':x=w-tw-36:y=h-th-30:fontsize=24:fontcolor=white@0.55:box=1:boxcolor=black@0.35:boxborderw=10" \
  -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -r 30 -movflags +faststart "$3"

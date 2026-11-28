#!/bin/bash
# Uso (a partir de qualquer lugar): bash _isaac/scripts/render.sh <peça> "<rótulo>" <saída.mp4>
# Peças: ver SPECS em montage.py. Saída 1920x1080@30 H.264 com selo no canto.
cd "$(dirname "$0")/../.." || exit 1
FONT=_isaac/fonts/CinzelDecorative-Bold.ttf
python3 _isaac/scripts/montage.py "$1" | ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 30 -i - \
  -vf "drawtext=fontfile=$FONT:text='$2':x=w-tw-36:y=h-th-30:fontsize=24:fontcolor=white@0.55:box=1:boxcolor=black@0.35:boxborderw=10" \
  -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -r 30 -movflags +faststart "$3"

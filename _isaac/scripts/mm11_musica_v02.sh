#!/bin/bash
# MM-11 · Luz do Mundo · v02 (letra completa no refrão, câmera dinâmica) · COM ÁUDIO (corte local de 3m38s) · ENSAIO.
# Uso: bash _isaac/scripts/mm11_musica_v02.sh main <saida.mp4> [t0 t1]
cd "$(dirname "$0")/../.." || exit 1
FONT=_isaac/fonts/CinzelDecorative-Bold.ttf
AUD=_isaac/audio/Luz-do-Mundo_cortada-3m38s-fade.mp3
MODE="$1"; OUT="$2"; shift 2
if [ -n "$2" ]; then AIN=(-ss "$1" -t "$(python -c "print($2-$1)")" -i "$AUD"); else AIN=(-i "$AUD"); fi
python _isaac/scripts/mm11_musica_v02.py "$MODE" "$@" 2>/dev/null | ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 30 -i - "${AIN[@]}" \
  -vf "drawtext=fontfile=$FONT:text='ENSAIO v02':x=w-tw-36:y=h-th-30:fontsize=24:fontcolor=white@0.55:box=1:boxcolor=black@0.35:boxborderw=10" \
  -map 0:v -map 1:a -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -r 30 -c:a aac -b:a 256k -shortest -movflags +faststart "$OUT"

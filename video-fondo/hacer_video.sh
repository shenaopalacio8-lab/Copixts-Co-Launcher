#!/bin/bash
# uso: ./hacer_video.sh skin.rgba salida.mp4 [slim]
SKIN=${1:-skin.rgba}; OUT=${2:-fondo.mp4}; SLIM=${3:-0}
./render 1920 1080 30 24 4 "$SKIN" 0 720 "$SLIM" 2>render.log | \
ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 30 -i - \
  -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -profile:v high -movflags +faststart "$OUT"
echo TERMINADO >> render.log

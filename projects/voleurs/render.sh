#!/usr/bin/env bash
# Render 3D segments, then encode each to public/seg/<shot>.mp4.
#   ./render.sh                       previz: every 2nd frame, 33 %, 8 samples (all shots)
#   SHOTS="lips" ./render.sh          one shot only (delete frames/<shot> first to render it again)
#   STEP=1 PCT=100 SAMPLES=28 TEX=1 ./render.sh   final quality
set -e
cd "$(dirname "$0")"
PY=${PY:-/home/user/bv/bin/python}
SHOTS=${SHOTS:-"vault glove heist uncap twist lips evidence endcard"}
STEP=${STEP:-2}; PCT=${PCT:-33}; SAMPLES=${SAMPLES:-8}
mkdir -p public/seg
for s in $SHOTS; do
  $PY 3d/scene.py -- --shot $s --step $STEP --pct $PCT --samples $SAMPLES --out frames/$s 2>&1 | grep -v CUEW
  if [ "$s" = endcard ]; then cp frames/endcard/f0000.png public/seg/endcard.png; continue; fi
  # frames hold every STEP-th frame: play them at 30/STEP fps, output 30 fps (each frame held STEP times)
  ffmpeg -loglevel error -y -framerate $((30 / STEP)) -pattern_type glob -i "frames/$s/f*.png" \
    -vf "fps=30,scale=1080:1920:flags=lanczos,format=yuv420p" -c:v libx264 -crf 16 public/seg/$s.mp4
  echo "encoded $s"
done

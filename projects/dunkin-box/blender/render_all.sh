#!/usr/bin/env bash
# Renders all 3D frames (resumes: frames that exist are skipped), then encodes transparent WebM files to public/.
set -e
cd "$(dirname "$0")/.."
B=${BPY:-bv/bin/python}
S=${SAMPLES:-24}
for d in 0 1 2 3 4 5; do
  $B blender/scene.py -- --shot spin --donut $d --start 0 --end 44 --samples $S --out frames/spin$d 2>&1 | grep -E "^frame|Error" || true
done
for d in 0 1 2 3 4 5; do
  $B blender/scene.py -- --shot rest --donut $d --start 0 --end 0 --samples 48 --out frames/rest$d 2>&1 | grep -E "^frame|Error" || true
done
$B blender/scene.py -- --shot box --start 0 --end 134 --samples $S --out frames/box 2>&1 | grep -E "^frame|Error" || true
mkdir -p public/spin
for d in 0 1 2 3 4 5; do
  ffmpeg -loglevel error -y -framerate 30 -i frames/spin$d/f%04d.png -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 22 public/spin/donut$d.webm
  cp frames/rest$d/f0000.png public/spin/rest$d.png
done
ffmpeg -loglevel error -y -framerate 30 -i frames/box/f%04d.png -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 24 public/box.webm
echo DONE

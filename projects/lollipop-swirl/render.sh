#!/bin/bash
# Render all 3D segments (resumes: frames that exist are skipped), then encode one file for the edit.
# Re-render one segment: rm -rf frames/spin  (or frames/sky), then run this again.
set -e
cd "$(dirname "$0")"
PY=${PY:-/home/user/bv/bin/python}
$PY blender/scene.py -- --start 0 --end 179 --samples 32 --out frames/spin
$PY blender/scene.py -- --start 180 --end 239 --samples 32 --out frames/sky
mkdir -p frames/all
(cd frames/all && for f in ../spin/f*.png ../sky/f*.png; do ln -sf "$f" .; done)
ffmpeg -y -loglevel error -framerate 30 -i frames/all/f%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p public/lollipop.mp4
ffprobe -v error -count_frames -show_entries stream=nb_read_frames -of csv=p=0 public/lollipop.mp4

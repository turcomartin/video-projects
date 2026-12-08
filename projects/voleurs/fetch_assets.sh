#!/usr/bin/env bash
# Download the CC0 Poly Haven assets used by 3d/scene.py into assets/ (not committed).
set -e; cd "$(dirname "$0")"; mkdir -p assets
get(){ curl -sf -A "video-projects-asset-fetch" "$@"; }
for a in velour_velvet marble_01 crepe_satin; do
  mkdir -p assets/$a
  for m in diff nor_gl rough; do
    get -o assets/$a/${a}_${m}_2k.jpg https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/$a/${a}_${m}_2k.jpg
  done
done
get -o assets/photo_studio_01_2k.hdr https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/photo_studio_01_2k.hdr
echo done

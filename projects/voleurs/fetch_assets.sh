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
# Blender Studio "Human Base Meshes" v1.4.1 (CC0): realistic head for the lips shot (3d/head.py)
mkdir -p assets/hbm
curl -sfL -o assets/hbm/hbm.zip https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip
python3 -c "import zipfile; zipfile.ZipFile('assets/hbm/hbm.zip').extractall('assets/hbm')"
echo done hbm

# Stock rigged hand (WebXR Input Profiles 'generic-hand', MIT, from npm) -> black leather glove (3d/hand.py)
mkdir -p assets/hand && T=$(mktemp -d) && (cd "$T" && npm pack @webxr-input-profiles/assets@1.0.20 --silent >/dev/null && tar -xzf webxr-input-profiles-assets-1.0.20.tgz) \
  && cp "$T/package/dist/profiles/generic-hand/right.glb" assets/hand/ && cp "$T/package/LICENSE.md" assets/hand/LICENSE-webxr-input-profiles.md && rm -rf "$T"

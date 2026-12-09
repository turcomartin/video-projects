#!/usr/bin/env bash
# Version 1: every shot at final settings, then the edit -> out/voleurs-v1.mp4
cd "$(dirname "$0")"
FRAMES=frames_v1 STEP=1 PCT=67 SAMPLES=12 TEX=1 SHOTS="${SHOTS:-vault glove heist uncap twist lips evidence endcard}" ./render.sh || exit 1
B=$(find /opt/pw-browsers -name chrome-headless-shell -type f | head -1)
npx remotion render src/index.ts Reel out/voleurs-${VER:-v1}.mp4 --browser-executable=$B --log=error && echo ${VER:-v1}_DONE

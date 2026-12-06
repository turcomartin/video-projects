#!/usr/bin/env bash
# Contact sheet of one end-card alternative: frames at 0, 0.33, 0.67, 1.0, 1.5, 3.2 s and the final frame.
# Usage: scripts/alt_sheet.sh <v> <outdir>
set -e
cd "$(dirname "$0")/.."
V=$1; D=$2; mkdir -p "$D"
B=$(find /opt/pw-browsers -name chrome-headless-shell -type f | head -1)
FR="0 10 20 30 45 132 160"
for fr in $FR; do
  npx remotion still src/index.ts EndAlt "$D/v${V}_$fr.png" --props="{\"v\":$V}" --frame=$fr --browser-executable=$B --log=error --scale=0.5
done
cp "$D/v${V}_160.png" "$D/v${V}_final.png"
ffmpeg -loglevel error -y $(for fr in $FR; do echo -i "$D/v${V}_$fr.png"; done) -filter_complex hstack=7 "$D/v${V}_sheet.png"
echo "$D/v${V}_sheet.png"

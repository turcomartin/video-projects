#!/usr/bin/env bash
# Key stills for critique rounds: one or two frames per shot at 50 %, then a grid.  OUT=dir ./keystills.sh
cd "$(dirname "$0")"; OUT=${OUT:-/tmp/keystills}; mkdir -p $OUT
PY=${PY:-/home/user/bv/bin/python}
for sf in ${KEYS:-vault:75 glove:60 heist:48 heist:80 uncap:40 twist:60 twist:119 lips:40 lips:134 evidence:45 endcard:0}; do
  s=${sf%:*}; f=${sf#*:}
  rm -f $OUT/$s/f$(printf %04d $f).png
  TEX=1 $PY 3d/scene.py -- --shot $s --start $f --end $f --pct 50 --samples 12 --out $OUT/$s 2>&1 | grep -E "Traceback|Error:" 
  cp $OUT/$s/f$(printf %04d $f).png $OUT/${s}_$f.png
done
cp $OUT/endcard_0.png public/seg/endcard.png
B=$(find /opt/pw-browsers -name chrome-headless-shell -type f | head -1)
npx remotion still src/index.ts Reel $OUT/endcard_layout.png --frame=740 --browser-executable=$B --log=error
npx remotion still src/index.ts Reel $OUT/alarm_hit.png --frame=262 --browser-executable=$B --log=error

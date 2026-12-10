# Turkish Airlines: "The world is closer" (spec ad)

Instagram Reel / TikTok / Shorts, 1080 × 1920, 30 fps, 20 s. Director's card: [DIRECTOR.md](DIRECTOR.md) (approved 2026-12-10).

Status: **previz**.

## Shot list

| ID and time | Story beat | Camera | Light | Transition | Source | Music / SFX | Feeling |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `earth` 0–5 s | Night Earth from space. City lights. Istanbul turns into view. | A: close on Europe and Anatolia, slow drift. B: whole globe, slow spin. | Night side only, warm city lights, blue rim of air | Fade up from black, content by 0.4 s | `globe/globe.py` frames | Soft air (filtered noise), no music | Calm |
| `routes` 5–15 s | 5.0 s: Istanbul lights up red. Red routes leave Istanbul, one by one, then faster, to cities on every continent. | A: pull back from Europe to the full globe. B: full globe, spins east to west with the routes. | Same; red route glow adds light | Continuous | `globe/globe.py` frames | 5.0 s soft pulse (detail). Engines start at 5.0 s and build (rumble, roar, turbine whine) to a peak at 14.95 s | Wonder growing to wanderlust |
| `cut` 15.0 s | Hard cut to empty navy. | — | — | Hard cut | comp | **Silence** | Held breath |
| `logo` 15.5–20 s | White logo appears. 16.3 s "Widen Your World". 17.0 s turkishairlines.com | Slow push-in (1.00 to 1.04) | Navy gradient, soft vignette | Blur to sharp | comp (`public/logo-vertical-white.png`) | 15.5 s **one soft chime** (hit), tail to 20 s | Calm, premium |

Option B for the end: the logo over the A350 photo above Istanbul (darkened).

## Assets and licenses

| File | Source | License |
| --- | --- | --- |
| `assets/source/logo-*.png` | Turkish Airlines media kit, given by the user | Turkish Airlines trademark |
| `public/logo-*-white.png` | One-color white version of the given logo (shape not changed) | same |
| `assets/source/a350-istanbul.jpg` | Turkish Airlines media kit, given by the user | Turkish Airlines |
| `assets/earth/*` | NASA Blue Marble / Black Marble, from the `three-globe` npm package examples | NASA, public domain |

## Segments and commands

| Segment | Command (from this folder) | Time | Output |
| --- | --- | --- | --- |
| Globe A / B (0–15 s) | `cd globe && npm i && npm run build && cd .. && node globe/render.cjs A 0.5` (B the same) | ~2 min each at 50 % size | `frames/globe_A_0.5/` |
| Globe encode + route glow | `ffmpeg ... format=gbrp,split,gblur=14,blend=screen` (see git history / below) | 20 s | `public/globe_A.mp4` |
| Sound | `python3 sound/soundtrack.py` (from the repo root: `projects/turkish-airlines/sound/soundtrack.py`) | 5 s | `public/music.wav` |
| Edit | `npx remotion render src/index.ts PrevizA out/previz_A.mp4 --browser-executable=$B` | ~1 min | `out/previz_A.mp4` |

Globe: [three-globe](https://github.com/vasturiano/three-globe) (MIT) in headless Chromium, driven frame by frame (`globe/src/main.js`). Texture: NASA night lights, graded to navy + gold in `globe/tex/earth-night-grade.jpg`.
Route glow: `ffmpeg -framerate 30 -i frames/globe_A_0.5/f%04d.png -filter_complex "[0]scale=1080:1920:flags=lanczos,format=gbrp,split[a][b];[b]gblur=sigma=14[g];[a][g]blend=all_mode=screen:all_opacity=0.55,format=yuv420p" -c:v libx264 -crf 18 public/globe_A.mp4`. The blend must run in RGB (`gbrp`): in YUV it turns the globe purple.

## Checks (previz)

| Check | Result |
| --- | --- |
| Audio: -14 LUFS, true peak, hit at 15.5 s | PASS (-14.0 LUFS, -1.2 dBTP, chime 0.3 frame from cue, +14 dB) |
| Loudness range | 15.5 LU (target 15): planned engine roar to silence, from the Director's card |
| Hole before the chime | 0.5 s silence: planned (card) |
| Globe exposure | p99 113–129: a dark night look. Lift the city lights in look development. |

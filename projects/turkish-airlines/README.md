# Turkish Airlines: "The world is closer" (spec ad)

Instagram Reel / TikTok / Shorts, 1080 × 1920, 30 fps, 20 s. Director's card: [DIRECTOR.md](DIRECTOR.md) (approved 2026-12-10).

Status: **final render v1** (card v3.1: boarding pass intro). Video: [docs/turkish-airlines.mp4](docs/turkish-airlines.mp4), 1080 × 1920, 30 fps, 15.0 s, 13.6 MB.

## Shot list (card v3)

| ID and time | Story beat | Camera | Transition | Source | Music / SFX | Feeling |
| --- | --- | --- | --- | --- | --- | --- |
| `pass` 0–1.2 s | Boarding pass on red: real logo, FROM IST Istanbul, PASSENGER YOU, TO: split-flap codes of the 15 hero cities | Slide up | Content on frame 1 | comp (`BoardingPass` in `src/Reel.tsx`) | Split-flap clatter | Curious: to where? |
| `dive` 1.2–2 s | Camera dives into the IST dot; it becomes Istanbul on the globe. "FROM ISTANBUL" | Card scales 1 to 9 around the dot; globe pulls back over IST | Fly-through + blur | comp + globe | Cabin "ding" 1.2 s, dive whoosh | Lift-off |
| `eu` 2–4 s | London, Paris, Rome (named) | Europe | Continuous | globe | Piano motif alone + bass pulse | Energy starts |
| `as` 4–6 s | Dubai, Tokyo, Singapore, Sydney | Wide, east | Swell into 4 s | globe | + kick, strings, 16th arpeggios | Growing |
| `af` 6–8 s | Cairo, Lagos, Nairobi, Cape Town | South | Swell into 6 s | globe | + claps, bass 16ths | Growing |
| `am` 8–10 s | New York, Mexico City, Los Angeles, Sao Paulo | West, wide | Swell into 8 s | globe | + hats, tom fill, riser, breath | Peak build |
| `full` 10–11 s | All 15 routes flare. "TO THE WORLD" | Pull back to the full globe | White flash | globe + comp | **Big hit 10.0 s** | Excitement |
| `logo` 11–15 s | Red card, white logo, "Widen Your World", turkishairlines.com | Slow push-in | Cut on the downbeat | comp | Piano motif once more, D major add9, shimmer | Excitement, open |

Routes (v3): 15 hero cities, all on the real list. The list: 244 active international passenger destinations from Wikipedia "List of Turkish Airlines destinations" (read 2026-12-10), airport coordinates from `airportsdata` (PyPI, MIT). Domestic routes, terminated, suspended, cargo-only and future routes are left out. Order: by continent, then nearest city first. Data: `globe/src/destinations.json`.

## Assets and licenses

| File | Source | License |
| --- | --- | --- |
| `assets/source/logo-*.png` | Turkish Airlines media kit, given by the user | Turkish Airlines trademark |
| `public/logo-*-white.png` | One-color white version of the given logo (shape not changed) | same |
| `assets/source/a350-istanbul.jpg` | Turkish Airlines media kit, given by the user | Turkish Airlines |
| `assets/earth/*` | NASA Blue Marble / Black Marble (v1 only), from the `three-globe` npm package examples | NASA, public domain |
| Country shapes | `world-atlas` countries-110m (Natural Earth) | ISC / public domain |
| Route list | Wikipedia, List of Turkish Airlines destinations | CC BY-SA 4.0 (facts) |
| Score | Original, `sound/soundtrack.py`, FluidR3_GM sound bank | MIT |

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

## Final delivery checks (v1)

| Check | Result |
| --- | --- |
| ffprobe | h264 1080 × 1920, 30 fps, 450 frames, 15.0 s, AAC audio |
| Audio | PASS: -14.1 LUFS, -1.5 dBTP, hit at 10.0 s (0.5 frame, +3.6 dB). WARN: 0.24 s breath before the hit (planned on the card) |
| Exposure | White land and the white card are pure white on purpose (flat graphics). Red end card p99 243–252. |
| Contact sheet | No black or empty frames at the cuts. City names checked against the continent names. |
| Not done | Separate critique round (video-critique) and a real Instagram upload test. |

Commands for the final: `node globe/render.cjs A 1 36 329` (about 9 min), merge `frames/globe3_A/*.json` into `public/labels.json`, encode `public/globe3.mp4` (`-start_number 36`), `python3 sound/soundtrack.py`, then `npx remotion render src/index.ts Previz out/turkish-airlines-final.mp4 --crf=16`.

## Critique scores

| Round | Creative dir. | Continuity | Scroll viewer | Sound | Colorist | Brand | CG |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 (final v1) | 6.5 / 8 | 6 / 8 | 6 / 8 | 7 / 8.5 | 7 / 8.5 | 7 / 8.5 | 6 / 8.5 |
| 2 (final v2) | 6 / 8 | 7 / 8.5 | 6.5 / 8 | - | - | - | - |
| 3 (final v4) | 6.5 / 8 | 7 / 8.5 | 6.5 / 8 | 7 / 8.5 | - | - | - |
| v5 | round 3 fixes: routes grow from IST again, thicker; no scaled plate at 10 s, globe pulls back and turns; phone-audible hit; logo on the cut |  |  |  |  |  |  |  |
| v4 | globe re-render: low great-circle routes, far-side routes hidden, Asia and Africa cameras, thicker routes | | | | | | |

Score / ceiling score. Round 2 edit fixes in final v3: logo pure white (the alpha was 91 %), AFRICA title back at the bottom, card slides in, stronger flash and pull-back at 10 s, "FROM ISTANBUL" earlier.
Done in final v4 (globe re-render): route knots, Sydney, Africa camera.

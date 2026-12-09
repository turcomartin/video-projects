# Lollipop swirl (8 s Short)

A hypnotic 8-second YouTube Short (1080 × 1920, 30 fps). A rainbow swirl lollipop spins against a bright sky, then a pop reveals it with the sun behind it.

Director's card: [`DIRECTOR.md`](DIRECTOR.md) (approved by the user, 2026-12-09).

## Shot list

| ID, time | Story beat | Camera | Light | Transition | Source | Music | SFX | Feeling |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `spin`, 0–6 s (f 0–179) | The lollipop pops in (scale 0.2 → 1.08 → 1, 0–0.33 s) and spins. The spin speeds up. The spiral grows until it fills the frame. | A: frontal push-in, 85 mm, from full lollipop to the spiral at 120 % frame width. B: slow orbit 35° → 0° with a push-in. | Bright sky (world), soft front key, sun rim from behind. | In: first frame has content. Out: hard cut on the pop with a white flash (comp). | 3D `scene.py` | Music box (GM 10) waltz arpeggio from 0.3 s. Notes get faster at 3 s. Halo pad swell 3–5.75 s. | Soft pop at 0.1 s (hook). Reverse swell into 5.75 s, breath 5.75–6.0 s. | 0–1 s hook, 1–6 s pulled in |
| `sky`, 6–8 s (f 180–239) | The lollipop against a bright blue sky. The sun glows through the candy. It turns slowly. | A: low angle (up 20°), slow push-in. B: fast pull-back from a macro, ease-out. | Sun lamp behind the disc, sun disc emitter, sky world, low front fill. | In: cut on the pop. Out: hold, music fade. | 3D `scene.py` | Music box resolves, held major chord, fade from 7.4 s. | **Bright pop at 6.0 s (the hit)**, shimmer from 6.0 s. | hypnotized, calm |

Comp (Remotion): grade, sun bloom, white flash on the cut, light vignette, grain. No text (card: no text clutter).

## Segments

| Segment | Command | Output |
| --- | --- | --- |
| spin | `bv/bin/python blender/scene.py -- --start 0 --end 179 --out frames/spin` | `public/spin.mp4` |
| sky | `bv/bin/python blender/scene.py -- --start 180 --end 239 --out frames/sky` | `public/sky.mp4` |

Blender: bpy 5.3.1 (Cycles, CPU).

## Status

- Previz (low detail, 25 % size, every 2nd frame): `out/previz_A.mp4`, `out/previz_B.mp4` (not committed). Rebuild: `CAM_SPIN=A CAM_SKY=A bv/bin/python blender/scene.py -- --start 0 --end 239 --step 2 --pct 25 --samples 8 --previz --out previz/A`, encode to `public/previz_A.mp4`, then `npx remotion render src/index.ts PrevizA out/previz_A.mp4`.
- Sound: `python3 sound/soundtrack.py` writes `public/music.wav` (about 4 s). Analyzer: 0 FAIL (-13.9 LUFS, -1.45 dBTP, pop at 6.0 s rises 3.5 dB).

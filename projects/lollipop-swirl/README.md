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

![Four frames: pop-in, spin, only colour before the cut, sky reveal](docs/preview.jpg)

Final video: [`docs/lollipop-swirl.mp4`](docs/lollipop-swirl.mp4). Picked cameras: spin B (orbit), sky A (low angle).

## Commands

```sh
python3 -m venv /home/user/bv && /home/user/bv/bin/pip install bpy==5.3.1 numpy pillow
./render.sh                      # all 3D segments (resumes), then public/lollipop.mp4. About 1.5 h on 4 CPU cores
python3 sound/soundtrack.py      # public/music.wav, about 4 s (needs fluidsynth, fluid-soundfont-gm, pedalboard, pyloudnorm)
npm install && npx remotion render src/index.ts Reel out/reel.mp4 --browser-executable=<chrome-headless-shell>
```

Render time: spin 5-50 s per frame (heaviest at the end: close-up and motion blur), sky about 15 s per frame.

## Checks (final video)

| Check | Result |
| --- | --- |
| Format | h264 1080 × 1920, 240 frames, 8.0 s, AAC audio |
| Clip / p99 | Under 2.5 % (except the white flash at 6.0 s and the sun disc), p99 178-232 |
| Saturation | Spin 0.66, sky 0.80 (graded +25 % on purpose: "vivid candy") |
| Audio | -14.0 LUFS, -2.1 dBTP, pop at 6.0 s: onset 0.5 frame, rise 3.4 dB. 0 FAIL |
| Critique round 1 | 6/10. Comp fixes done: zoom to "only colour" 4.5-6 s, 2-frame flash + punch on the cut, sky grade and bloom, push-in on the hold, soft vignette |

## Open items (3D, one re-render of about 1.5 h)

- The outer end of the candy rope sticks out of the round shape.
- The spiral centre has a small hole where the white stick shows.
- The sun only peeks out next to the candy: put it right behind the disc so it shines through.

## v2: hero stills, animated in the edit (current)

Final video: [`docs/lollipop-swirl-v2.mp4`](docs/lollipop-swirl-v2.mp4). Preview: `docs/preview-v2.jpg`.

Why: the candy is a flat disc that faces the camera, so its spin is a 2D rotation of one picture. The 3D light is symmetric around the spin axis (a ring light in front; the sun right behind the centre), so a rotated still is physically correct. One still can use many samples: no noise and no 1.5 h render.

| Step | Command | Time |
| --- | --- | --- |
| Stills (front 2400 px, back 1600 px, stick) | `bv/bin/python blender/stills.py -- --which stick,back,front --samples 128 --out public/stills` | about 12 min |
| Edit (spin, orbit tilt, zoom, motion blur, sun halo, flash) | `npx remotion render src/index.ts ReelV2 out/reel_v2.mp4 --browser-executable=<chrome-headless-shell>` | about 5 min |

v2 fixes from critique round 2: closed candy centre (solid dome), the rope end turns into the rim, the sun shines through the candy (translucent candy, halo, light wrap), full "only colour" at 6 s, bigger pop-in with a rainbow burst, a warm 2-frame flash. Checks: 240 frames, h264 + AAC, audio 0 FAIL, no white clipping (saturated reds and blues reach 255 in one channel on 2.4 % of the pixels).

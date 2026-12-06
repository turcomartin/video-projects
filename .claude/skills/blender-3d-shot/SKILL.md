---
name: blender-3d-shot
description: Make a realistic 3D product shot with Blender (bpy as a Python module, Cycles, in a cloud container) for a video edit, and decide what to model in 3D versus what to do in compositing (Remotion/ffmpeg). Use when a video needs a photoreal product (bottle, can, device, package), a 3D camera move, glass, liquid or reflections, or when an existing 3D render must change. Optimized for reliable renders and cheap changes after feedback.
---

# Blender 3D shot (model what light touches, comp the rest)

Working example: `projects/coke-reintro/` (`blender/scene.py`, `blender/glow.py`, `blender/patch.py`). 10 s glass bottle shot, front view → crane → cap top.
Templates: `templates/scene.py` (skeleton with all run modes), `templates/patch.py`.
Logos on 3D objects: also read the `logo-write-on` skill.

## 1. The main decision: 3D or comp?

A 3D change costs minutes to hours of render. A comp change costs seconds. Feedback WILL come. So:

| Put in **3D** (Blender) | Put in **comp** (Remotion / ffmpeg) |
| --- | --- |
| Shape of the product, measured from a reference photo | All text: captions, labels, slogans, end card |
| Materials that light passes through or reflects: glass, liquid, painted metal | Glows, flares, glints, "ting" sparkles |
| Light, shadows, reflections, refraction | 2D logo animations |
| Printed graphics that must bend with the surface (label, cap logo) | Color grade, vignette, contrast (small changes only) |
| Condensation drops, surface detail | Timing, cuts, speed, transitions |
| Camera move (parallax and perspective must be real) | Backgrounds behind a transparent render, blur |

Rules:
- If it does not interact with light, it goes in comp.
- If the user is likely to change it (copy, color of text, timing), it goes in comp.
- If it must follow the 3D object exactly (glow around a contour), render a **mask pass** in Blender and build the effect in comp from the mask. Coke: the cap glow uses a silhouette pass (`--mask`), so the glow can change without a 3D render.
- Never put text on the product that the real product does not have. Captions go in comp.
- Do not grade brand colors in comp. A `saturate()` filter turned the red cap orange. Fix the color in the 3D material and view transform.

## 2. Setup (cloud container)

```sh
python3 -m venv bv && bv/bin/pip install bpy==5.3.0 numpy fonttools   # bpy wheel = Blender as a module
bv/bin/python blender/scene.py -- --start 0 --end 0 --samples 16 --pct 50 --out preview
```

- CPU only. "CUEW initialization failed" in the log is normal.
- Use a tracked background task (`run_in_background`) for long renders. Do not use `setsid`/`nohup`: the container restarts when idle and kills detached processes. Background tasks stop after 2 hours.
- `scene.py` skips frames that exist, so a killed render resumes when you run the same command again.

## 3. Scene as code (one file, reproducible)

Copy `templates/scene.py`. Keep this structure:

1. **Arguments:** `--start --end --samples --pct --out --save --mask --region`.
2. **PARAMETERS block** at the top: colors, exposure, sizes. Change the look here, not deep in the code.
3. **Materials → model → light → camera → render settings → render loop.**
4. **Camera = `shot(f)`**, a pure function of the frame. All motion lives there. Write the frame-to-edit mapping in the docstring (Coke: frame 0 = 9.0 s in the reel).
5. **Fixed seed** (`use_animated_seed = False`): same noise every run, so patches blend in.
6. `--save x.blend` only to inspect. The `.py` is the source of truth. Do not commit `.blend` files or raw frames.

## 4. Look: what worked and what failed (Coke)

- **Shape:** measure the profile from a straight-on reference photo (radius at each height), then lathe it. Do not guess.
- **Glass:** Solidify for real thickness. Liquid = transmission + Volume Absorption (cola: color (0.74, 0.24, 0.06), density 600). Without volume absorption, the liquid looked black and light did not come through.
- **Brand red:** Standard view transform + exposure. AgX/Filmic turned the red to salmon.
- **Reflections:** large gradient softboxes (emission planes seen only in reflections). Thin strip lights gave hard, cheap streaks. Sharp flutes gave noisy lines: round them.
- **Back light** behind glass blew the neck out to white. Removed it.
- **Floor and backdrop:** use light linking so the studio lights do not light the floor. Then floor and backdrop colors stay exactly as set.
- **Painted metal** (crown cap): metallic about 0.1, roughness 0.4, clear coat 0.8. Full metallic looked like chrome.
- **Caustics:** keep them subtle or off. Strong caustics looked fake.
- **Brand mood:** use brand colors in the set (Coke: red and cream). A "cold" blue backdrop was off-brand.

## 5. Render workflow

1. **Stills first:** 4-6 key frames at `--pct 50 --samples 16` (about 15 s each). Tile them with ffmpeg and look. Send one to the user as a preview.
2. **Compare with the reference photos** side by side before the full render.
3. **Full render:** `--samples 28 --pct 100`, adaptive 0.02, OIDN denoise. Coke: about 30 s per frame on 4 cores, 300 frames = 2.5 h.
4. **Parallel:** split the range (`--start/--end`) across extra cloud sessions (create_session). Each session pushes its chunk (encoded mp4) to its own branch. Join the chunks with the ffmpeg concat demuxer. Coke: 4 chunks.
5. **Encode:** `ffmpeg -framerate 30 -i f%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p bottle.mp4`. Check the frame count with ffprobe.
6. Commit the encoded result (`public/bottle.mp4`), stills used in comp, and mask-derived assets. Not the raw frames.

## 6. Changes after feedback (cheapest first)

1. **Comp only** (text, glow, timing, grade): edit Remotion, re-export (about 15 min).
2. **Small part of the frame changed** (a logo, a label, a sticker): region re-render. `--region Name1,Name2` renders only a box around those objects (bounding box projected to the camera + 60 px). Then `patch.py base.mp4 regions out/` blends the boxes into the old frames with a feathered edge. Coke logo fix: 4-6 s per frame instead of 30 s.
   - Check: the edge ring of the box must match the old frame (mean difference < 3 of 255).
   - Keep `film_transparent` OFF for region renders. It removed the backdrop (difference 28).
   - Pick the objects per frame: an object that the camera cannot see (cap top seen from below) only makes the box bigger.
3. **Light, material or camera changed:** full re-render. Do stills first, then parallel chunks.

## 7. Review by a separate critique agent (required)

After the full render, start a NEW agent (Agent tool, general-purpose). Give it the reference photos, 6 stills (start, middle and end of each camera move) and these checks. Do not give it your opinion. It must answer PASS or FAIL with evidence for each:

1. Shape and proportions match the reference photo.
2. Materials read correctly: glass is clear, light passes through the liquid, paint is not chrome.
3. Brand colors are correct (sample pixel values and compare with the brand hex).
4. Reflections are soft and clean. No hard streaks, fireflies or noise.
5. Logos match the official logo and the holes are open (run `compare_logo.py` from `logo-write-on`).
6. Nothing is added to the product that the real product does not have.
7. Camera motion is smooth, with no pops between chunks.
8. Safe zones: hero and text clear of the top 220 px, bottom 420 px and right 120 px (1080 × 1920).

Fix every FAIL, then run the critique again.

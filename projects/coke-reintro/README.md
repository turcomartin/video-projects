# Re-introducing Coca-Cola (satire reel)

A 22-second parody Instagram Reel (1080 × 1920, 30 fps) in the keynote-reveal style. A brand that changed nothing, "re-introduced".

**Parody. Not affiliated with The Coca-Cola Company.**

![Six frames from the reel: intro, logo write-on, bottle front, crane, cap top view, end card](docs/preview.jpg)

Final video: [`docs/coke-reintro.mp4`](docs/coke-reintro.mp4)

## How it is made

- **3D shot (9–19 s):** Blender 5.3 (Cycles, CPU) as a Python module, `blender/scene.py`. Bottle profile measured from a reference photo; glass, cola volume, condensation drops, painted crown cap with 21 crimps, gradient softboxes. Output: `public/bottle.mp4`.
- **Cap glow:** `blender/glow.py` builds per-frame contour glow and masks (`public/glow/`) from cap silhouette renders (`scene.py --mask`).
- **Edit, text, effects:** Remotion (`src/`).
- **End card:** slogan mash-up of real past slogans: "It's the Real Thing" (1969), "Always" (1993). Set in Playfair Display (OFL, `public/fonts/PlayfairDisplay-OFL.txt`).
- **Music:** `music/compose.py`, original, made with code. No third-party audio.
- **Logo:** the official vector logo, `public/logo-source.svg` (Wikimedia Commons "Coca-Cola_logo.svg"; trademark of The Coca-Cola Company). Paths made with the `logo-write-on` skill (`src/logoPath.ts`, `src/WritingLogo.tsx`). The 3D bottle and cap use the same SVG (`logo_mesh()` in `blender/scene.py`). An earlier version used a fan-made logo font; it failed the compare (IoU 0.59) and was replaced.

## Commands

```sh
npm install
npm run studio                 # preview and edit
npm run render                 # writes out/reel.mp4 (offline: add --browser-executable=<chrome-headless-shell>)
python3 music/compose.py       # rebuilds public/music.wav (needs numpy)

# 3D (needs: python3 -m venv bv && bv/bin/pip install bpy==5.3.0)
bv/bin/python blender/scene.py -- --start 0 --end 299 --samples 28 --pct 100 --out frames
ffmpeg -framerate 30 -i frames/f%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p public/bottle.mp4
bv/bin/python blender/scene.py -- --start 225 --end 299 --pct 75 --mask --out masks
bv/bin/python blender/glow.py masks public/glow 225 299

# Logo fix without a full re-render: render only the logo box, then blend it in
bv/bin/python blender/scene.py -- --start 0 --end 299 --samples 28 --out regions --logo-region
python3 blender/patch.py public/bottle.mp4 regions patched   # needs numpy + pillow; then encode patched/ to bottle.mp4
```

Full quality is about 30 s per frame on 4 CPU cores. The frame range can be split across machines (`--start/--end`); the script skips frames that exist.

## Timeline

Music is 120 BPM. One beat is 15 frames.

| Time | Scene |
| --- | --- |
| 0–2.5 s | "Introducing." → "Re-introducing." |
| 2.5–6 s | Logo writes itself |
| 6–9 s | "We changed nothing." |
| 9–15 s | 3D bottle, front view, light reveal (big hit at 9 s) |
| 15–16.5 s | Camera cranes up to the cap |
| 16.5–19 s | Cap top view: contour glow, glint, "ting" |
| 19–22 s | End card: "It’s the Real Thing. Always was." |

If you change a time in `src/theme.ts` (`T`), change the matching time in `music/compose.py` and the camera keys in `blender/scene.py`.

# Dunkin' half-dozen reveal

A 22.5-second vertical video (1080 × 1920, 30 fps), cinematic cut. Lights come up on a white box on a dark table. The lid opens and the camera cranes into the box. Each of the 6 donuts does one 360° turn in front of the logo, each with its own camera move and entrance. At the end, the logo is on top, and the open box and a short text are below it.

**Spec work. Not made by or for Dunkin' Brands.**

Final video: [`docs/dunkin-box.mp4`](docs/dunkin-box.mp4). End card text: `END_TEXT` in `src/theme.ts` (placeholder "The world…" until the client sends the full line).

## Timeline (120 BPM, 1 beat = 15 frames)

| Time | Scene | Music |
| --- | --- | --- |
| 0–1.4 s | Lights come up on the box (3D, dark glossy table) | Swell, riser |
| 1.8–3.2 s | Lid opens on the long side | Plucks, shimmer at 2.6 s |
| 2.4–5 s | Camera cranes up and into the box, focus moves to the donuts | Riser |
| 5–17 s | 6 donuts, 2 s each, one 360° turn, logo wall behind, name label | Groove, hit and "ding" on each cut |
| 17–22.5 s | Logo on top; open box (left) and text (right) on a pink panel | Big hit, 2 plucks |

Each donut has its own camera move (`blender/scene.py`, shot `spin`) and entrance (`LOOK` in `src/Reel.tsx`):

| Donut | Camera | Entrance |
| --- | --- | --- |
| Strawberry Frosted | Hero push-in | Light sweep |
| Chocolate Frosted | Low-angle orbit | Whip pan |
| Glazed | Crane down, moving key light | Zoom from blur |
| Boston Kreme | Tumble, side camera | Wipe up |
| Vanilla Frosted | Dutch angle, drop-in, coin spin | Flash |
| Chocolate Sprinkles | Macro pull-out | Iris |

If you change a time in `src/theme.ts` (`T`), change the same time in `music/compose.py` and in `blender/scene.py` (box shot).

## How it is made

- **3D (Blender 5.3, Cycles CPU, `blender/scene.py`)**: box, liner and donuts are built in code. All renders except the box shot are transparent, with a shadow catcher floor.
  - `--shot box`: frames 0–149, dark table, lights from black → `public/box.mp4`.
  - `--shot spin --donut N`: 60 frames per donut, transparent → `public/spin/donutN.webm`.
  - `--shot boxend`: open box still, own shadow → `public/box-open.png` (end card).
  - `--shot rest --donut N`: one still per donut, 3/4 view → `public/spin/restN.png` (used by the end card alternatives).
- **Box design**: based on a 2025 photo of a Dunkin' box (white box, lid hinged on the long side, pink and orange printed liner): [Wikimedia Commons, Caixa Dunkin Donuts.jpg](https://commons.wikimedia.org/wiki/File:Caixa_Dunkin_Donuts.jpg). The liner print is a simple stripe pattern, not a copy of the real print.
- **Edit, text, logo wall, end card**: Remotion (`src/`).
- **Music**: `music/compose.py`. Original, made with code. No third-party audio.
- **Font**: Work Sans (OFL, `public/fonts/OFL-Work-Sans.txt`).
- **Logo**: `public/logo-source.svg`, the 2022 Dunkin' wordmark from [Wikimedia Commons, Dunkin' 2022.svg](https://commons.wikimedia.org/wiki/File:Dunkin%27_2022.svg) (marked public domain as a text logo; it is a trademark of Dunkin' Donuts, LLC). Used unchanged. The logo wall uses the same shapes in one flat color (white). `public/logo-2400.png` is a raster of the same file for the box lid (`scripts/raster_logo.cjs`).

## Commands

```sh
npm install
npm run studio                      # preview and edit
python3 music/compose.py            # rebuilds public/music.wav (needs numpy)

# 3D (needs: python3 -m venv bv && bv/bin/pip install bpy==5.3.0 numpy)
SAMPLES=20 ./blender/render_all.sh   # all frames + WebM files; resumes if stopped

B=$(find /opt/pw-browsers -name chrome-headless-shell -type f | head -1)
npx remotion render src/index.ts Reel out/reel.mp4 --browser-executable=$B
```

Render time on 4 CPU cores: about 10 s per donut frame, about 40 s per box frame (about 2.5 hours in total).

## End card alternatives from the first cut (`src/EndAlts.tsx`, composition `EndAlt`)

6 versions. Each one changes from the one before, after a separate critique agent reviewed it (score 1–10). `scripts/alt_sheet.sh <v> <dir>` renders a contact sheet.

![Final frames of v1 to v6](docs/end-alternatives.png)

| Version | Change from the critique | Final ranking |
| --- | --- | --- |
| v1 | Solid brand colors, no glow, logo pop-in, donuts drop with squash | 3/10 |
| v2 | Orange top + white logo (same as the spins), pink table, tagline | 5/10 |
| v3 | Logo grows from 0.55×, logo wall behind, centered row, zig-zag | 6/10 |
| v4 | Big overlapping donuts, logo up, wave beat (critique: crowded, outside safe area) | 6/10 |
| v5 | Back to v3, tabletop band, separate donuts, final beat | 4/10 |
| v6 | Straight row of 175 px donuts, centered, deeper table, bigger tagline, stronger final beat | **8/10** |

The tagline "America Runs on Dunkin'" is the brand's own slogan. Remove it if the client does not want it.

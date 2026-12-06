# Dunkin' half-dozen reveal

A 19-second vertical video (1080 × 1920, 30 fps). A box drops in and opens to show 6 donuts. Each donut does one 360° turn in front of the logo. At the end, the logo grows and the 6 donuts line up below it.

**Spec work. Not made by or for Dunkin' Brands.**

## Timeline (120 BPM, 1 beat = 15 frames)

| Time | Scene | Music |
| --- | --- | --- |
| 0–1 s | Box drops in (3D) | Drone, riser |
| 1 s | Box lands | Thump |
| 1.5–2.5 s | Lid opens on the long side, light flash at 2 s | Plucks, hit, shimmer |
| 2.5–4.5 s | Camera pushes in on the 6 donuts | Pad, riser |
| 4.5–13.5 s | 6 donuts, 1.5 s each, one 360° turn, logo wall behind, name label | Groove, "ding" on each cut |
| 13.5–19 s | Logo grows, donuts pop in one by one below it | Big hit, one pluck per donut |

If you change a time in `src/theme.ts` (`T`), change the same time in `music/compose.py` and in `blender/scene.py` (box shot).

## How it is made

- **3D (Blender 5.3, Cycles CPU, `blender/scene.py`)**: box, liner and donuts are built in code. All renders are transparent. The floor is a shadow catcher, so the box keeps its shadow on any background.
  - `--shot box`: frames 0–134 → `public/box.webm`.
  - `--shot spin --donut N`: 45 frames per donut → `public/spin/donutN.webm`.
  - `--shot rest --donut N`: one still per donut, on a table, 3/4 view, own shadow → `public/spin/restN.png` (end card row).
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

Render time on 4 CPU cores: about 5 s per donut frame, about 45 s per box frame (about 2 hours in total).

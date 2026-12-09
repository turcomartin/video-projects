# VOLEURS — "Rouge Voleuse" (lipstick heist)

Fictional brand. 25 s, 1080 × 1920, 30 fps, vertical (Reels / TikTok / Shorts).
Story: a gloved thief slips through a laser vault and steals a lipstick. The lipstick opens, the bullet twists up, the color goes onto stylized lips, and a kiss print on the empty pedestal is the only evidence. End card: **VOLEURS — Rouge Voleuse — "Steal the night."**

Status: **previz** (low detail: blockout glove, plain materials, 33 % size, every 2nd frame).

## Shot list

| ID | Time | Story beat | Camera | Light | In / out | Source | Music cue |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `vault` | 0–3 s | Dark vault, red laser grid, lipstick stands free on a pedestal, backlit (rim + glow behind). Caption "02:47 — PARIS". | Slow dolly in, 50 mm, f/5.6 | Museum top spot, red rims, dark velvet | Opens on content / cut | 3D | Drone, laser hum, heartbeat |
| `glove` | 3–6.5 s | A black satin glove slips between the beams toward the lipstick. | From the left, the arm crosses the frame, 60 mm, f/2.8, focus on the fingers | Same as vault | Cut / cut | 3D | Ticking clock, heartbeat, riser |
| `heist` | 6.5–9.5 s | A gloved hand comes in from the right, pinches the lipstick cap (index finger + thumb) and lifts it out. Alarm starts at 8.7 s. | Front, slow push, 55 mm | Same + alarm pulse (comp) | Cut / red light leak | 3D + comp alarm | Hit 6.5 s, alarm 8.7 s, silence |
| `uncap` | 9.5–12 s | The glove pinches the base; the cap comes off. | Macro orbit, 70 mm, f/2.8 | Warm key, red rims, reflection strip | Leak / cut | 3D + comp alarm | Cap "click" 9.97 s, bass returns |
| `twist` | 12–16 s | Hero: the base twists, the bullet rises. | Crane up with the bullet, 100 mm, f/3.2 | Same | Cut / leak | 3D | Sub hit 12 s, slow groove |
| `lips` | 16–20.5 s | Realistic woman's lips, slightly parted. The bullet paints the lower lip (left to right), then the upper lip (right to left). | 3/4 left, slow push, 90 mm, f/4 | Soft key, red rims | Leak / cut | 3D (paint = animated shader mask) | Groove, shimmer |
| `evidence` | 20.5–22.5 s | The pedestal is empty. A red kiss print on the pedestal top. | Push to the print, 70 mm, f/4 | Vault light + weak alarm (comp) | Cut / leak | 3D | Drop to heartbeat, riser |
| `endcard` | 22.5–25 s | VOLEURS wordmark, shade name, open lipstick, "Steal the night." | Slow push-in (comp) | — | Leak / end | 3D still + comp | Final hit and chord |

Times are in one place: `src/theme.ts` (`T`). `3d/scene.py` (`SHOTS`) and `music/compose.py` use the same times.

## Segments (render again only what changed)

| Segment | Command | Previz time | Output |
| --- | --- | --- | --- |
| all | `./render.sh` | about 20 min | `public/seg/*.mp4`, `public/seg/endcard.png` |
| one shot | `rm -rf frames/lips && SHOTS=lips ./render.sh` | 1–4 min | `public/seg/lips.mp4` |
| final quality | `STEP=1 PCT=100 SAMPLES=28 TEX=1 ./render.sh` | not measured yet | same |

Tuning without code edits (environment variables): `EXP` (exposure), `KEY` (key light), `WASH` (red light on the curtain), `LASER` (laser glow), `HDRI` (reflections), `TEX=1` (Poly Haven textures).

Assets: `./fetch_assets.sh` (Poly Haven, CC0; not committed).

Edit: `npm install`, then
```sh
python3 music/compose.py
B=$(find /opt/pw-browsers -name chrome-headless-shell -type f | head -1)
npx remotion render src/index.ts Reel out/voleurs.mp4 --browser-executable=$B --log=error
```

Tools: bpy 5.3.1 (Blender as a Python module, Cycles CPU), Remotion 4, ffmpeg.

## Assets and licenses

| Asset | Source | License | Use |
| --- | --- | --- | --- |
| `velour_velvet` | Poly Haven | CC0 | Curtain (final pass, `TEX=1`) |
| `marble_01` | Poly Haven | CC0 | Pedestal, tinted dark wine |
| `crepe_satin` | Poly Haven | CC0 | Glove satin |
| `photo_studio_01` HDRI | Poly Haven | CC0 | Reflections only (camera sees black) |
| Human Base Meshes v1.4.1 (realistic head) | Blender Studio (download.blender.org) | CC0 | Head for the lips shot; lips grafted from `3d/lips.py` (`3d/head.py`) |
| Bodoni Moda, Jost | Fontsource (npm) | OFL 1.1 | Wordmark, captions |
| Music | `music/compose.py` (original, numpy) | Own | Soundtrack |
| Gloved hand | WebXR Input Profiles `generic-hand` (npm `@webxr-input-profiles/assets`) | MIT | `fetch_assets.sh` |
| Lipstick, pedestal, lasers, glove, lips, kiss print | Made in code (`3d/scene.py`) | Own | — |

## Open items after previz

- Done (v2): glove = `3d/glove.py` (metaballs, jointed fingers, index + thumb pinch with IK). Lips = `3d/lips.py` (one sculpted heightfield: Cupid's bow, vermilion border, philtrum, corners, parted mouth; skin with subsurface scattering and pores; lip lines).
- Lasers: add glow in comp (from a mask pass) instead of brighter beams.
- Final render: full size, every frame, textures on. Measure exposure and color first (`qc_frames.py`).

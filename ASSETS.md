# Asset catalog

All reusable assets from our video projects, on any branch. Read this file before you choose how to make a shot. Rules and entry format: `.claude/skills/asset-library/SKILL.md`. Check: `python3 .claude/skills/asset-library/scripts/check_assets.py --fetch`.

Tools that every project uses (Director's card gate, `qc_frames.py`, `soundlib.py`, `analyze_audio.py`, `cut_strips.py`, Remotion and Blender templates) are in the skills, not here.

`where` is `<branch>:<path>`. To copy one: `git fetch origin <branch> && git checkout origin/<branch> -- <path>`.

## 3D (Blender, Cycles CPU)

### coke-bottle-scene
- kind: 3D scene
- where: projects/coke-reintro/blender/
- what: Glass bottle with a profile measured from a photo, cola volume, condensation drops, painted crown cap with 21 crimps, gradient softboxes. `glow.py` makes a contour glow and masks from cap silhouette renders.
- use: `bv/bin/python blender/scene.py -- --start 0 --end 299 --samples 28 --pct 100 --out frames`; masks with `--mask`, then `blender/glow.py masks public/glow 225 299`
- cost: about 30 s/frame at full quality on 4 CPU cores (300 frames = about 2.5 h). Splits by `--start/--end`, resumes.
- score: not critiqued
- limits: Bottle shape and label are specific to this brand; change the profile curve for another bottle.
- license: own code; reference photo for measurement only
- used_in: coke-reintro

### dunkin-box-scene
- kind: 3D scene
- where: claude/dunkin-donuts-video-d5cnse:projects/dunkin-box/blender/
- what: White box with a lid hinged on the long side, printed liner, 6 donut types built in code; transparent 360° spin renders with a shadow catcher; stills of the open box and of each donut (3/4 view).
- use: `SAMPLES=20 ./blender/render_all.sh` (shots `box`, `spin --donut N`, `boxend`, `rest --donut N`), resumes if stopped
- cost: about 10 s/donut frame and 40 s/box frame on 4 CPU cores; all shots about 2.5 h
- score: end card (v6, stills of this scene) 8/10; full film not recorded here
- limits: Procedural grain and pores make frames about 30 % slower. Donut types are hard-coded in the scene.
- license: own code; box design from a Wikimedia Commons photo (reference only)
- used_in: dunkin-box

### voleurs-glove-lips-head
- kind: 3D model
- where: ccr-44be299f-un0my5:projects/voleurs/3d/
- what: `glove.py` a black satin glove (metaballs, jointed fingers, index and thumb pinch with IK); `lips.py` sculpted lips (Cupid's bow, parted mouth, skin with subsurface scattering and pores); `head.py` grafts the lips onto a CC0 base head; `scene.py` laser vault, pedestal, lipstick that opens and twists up.
- use: `./render.sh`, one shot: `rm -rf frames/lips && SHOTS=lips ./render.sh`; tune with `EXP`, `KEY`, `WASH`, `LASER`, `HDRI`, `TEX=1`; textures with `./fetch_assets.sh`
- cost: previz (33 % size, every 2nd frame) about 20 min for all shots, 1–4 min per shot; final quality not measured
- score: unknown (see the project README critique table)
- limits: Hands, faces and lips made in code read as fake at close range (see `video-producer` "design around what CG does badly").
- license: own code; Poly Haven textures and HDRI (CC0); Blender Studio Human Base Meshes (CC0); WebXR `generic-hand` (MIT)
- used_in: voleurs

### lollipop-hero-stills
- kind: 3D scene
- where: ccr-8fc68e71-o2eg4u:projects/lollipop-swirl/blender/
- what: Rainbow swirl lollipop (translucent candy, closed centre, sun behind it). `stills.py` renders high-resolution hero stills that the edit spins, tilts and zooms (`src/ReelV2.tsx`).
- use: `bv/bin/python blender/stills.py -- --which stick,back,front --samples 128 --out public/stills`, then `npx remotion render src/index.ts ReelV2 ...`
- cost: stills about 12 min + edit about 5 min. The full 3D render it replaced (v1) took about 1.5 h at 5–50 s/frame.
- score: v1 (full 3D) round 1: 6/10; v2 (stills) fixed the round 2 defects; score not recorded here
- limits: Only works for a flat object that faces the camera and turns around the view axis, with light symmetric around that axis.
- license: own code
- used_in: lollipop-swirl

## Renderers and data

### tk-globe-routes
- kind: renderer
- where: claude/serene-dirac-qm7wty:projects/turkish-airlines/globe/
- what: Bright stylized globe (white land, blue-grey sea) with red flight routes that grow from a hub, city dots, pulse rings, a flare; camera keys per section; writes PNG frames and per-frame label positions (JSON) that the edit draws as crisp text.
- use: `cd globe && npm i && npm run build && cd .. && node globe/render.cjs A 1 <f0> <f1>` (scale 0.5 for tests); edit `HERO`, `KEYS` and `T` in `globe/src/main.js`; merge `frames/<v>/f*.json` into `public/labels.json`
- cost: about 2 s/frame at full size (software WebGL in headless Chromium); full 15 s globe re-render 10–35 min; half size about 2 min
- score: 6.5–7 / ceiling 8–8.5 (Turkish Airlines rounds 1–3); flat for 3 rounds
- limits: One view cannot show cities on opposite sides of the Earth (all 15 routes at once was not reachable). Flat shading, no atmosphere, no motion blur. Long routes need a per-route altitude or they dip under the surface; hide far-side routes; keep route width 4–5 px for phones.
- license: three-globe and three.js (MIT), world-atlas / Natural Earth (ISC, public domain), NASA textures (public domain)
- used_in: turkish-airlines

### tk-destinations
- kind: data
- where: claude/serene-dirac-qm7wty:projects/turkish-airlines/globe/src/destinations.json
- what: 244 active international passenger destinations of Turkish Airlines with city, country, IATA code and coordinates.
- use: `import d from './destinations.json'`
- cost: none
- score: not critiqued (data)
- limits: Read from Wikipedia on 2026-12-10; airport matches had manual fixes. A film usually needs only 10–20 cities: type those by hand.
- license: Wikipedia "List of Turkish Airlines destinations" (CC BY-SA 4.0); coordinates from the airportsdata package
- used_in: turkish-airlines

## Remotion components

### tk-boarding-pass
- kind: Remotion component
- where: claude/serene-dirac-qm7wty:projects/turkish-airlines/src/Reel.tsx
- what: `BoardingPass`: a boarding pass on a brand color with FROM / PASSENGER / TO fields and split-flap destination codes (one flip every 4 frames), that slides in and then dives into the origin dot (scale 1 to 9).
- use: copy `BoardingPass` and its `CODES`, `FLIP`, `DOT_Y` constants; renders in seconds
- cost: seconds (comp)
- score: critics: "says airline in under 0.5 s" (scroll viewer, round 3); no separate score
- limits: Split-flap text is small on a phone: scale the TO field to about 140 %.
- license: own code; Montserrat (OFL)
- used_in: turkish-airlines

### dunkin-entrances
- kind: Remotion component
- where: claude/dunkin-donuts-video-d5cnse:projects/dunkin-box/src/Reel.tsx
- what: `LOOK`: 6 different product entrances (light sweep, whip pan, zoom from blur, wipe up, flash, iris), one per repeated beat; the transition shows the colour of the shot before, never black.
- use: copy `LOOK` and its render code
- cost: seconds (comp)
- score: not recorded here
- limits: Made for 2 s product spins on a transparent background.
- license: own code
- used_in: dunkin-box

### site-screens-reel
- kind: Remotion component
- where: projects/portfolio-reel/
- what: Keynote-style reveal of a website: screenshots of the live site (Playwright, `scripts/shoot.cjs`) on a phone and desktop, name reveal with a light sweep, end card. Also on branch ccr-ae7b8606-0e6dmy (openkx-reel, with a Spanish version `ReelES`).
- use: `node scripts/shoot.cjs` (site running), `npm run render`; template: `apple-show-video`
- cost: render about 1–5 min
- score: not critiqued
- limits: Needs a site that loads in Playwright.
- license: own code; fonts OFL
- used_in: portfolio-reel, openkx-reel

### beat-cut-covers
- kind: Remotion component
- where: ccr-1167d1de-drdcj5:projects/chiara-reel/src/
- what: TikTok-style lifestyle edit: full-screen images cut on the beat (120 BPM, some on half beats), push, swipe, zoom and one white flash, a small bump on each beat, small white captions and white-box hook text.
- use: put images in `public/clips/`, set `CLIPS` in `src/Reel.tsx` and `CUTS` in `music/compose.py` (they must match)
- cost: render about 1–3 min
- score: not critiqued
- limits: The images in that project belong to the creator; use your own images.
- license: own code; TikTok Sans (OFL)
- used_in: chiara-reel

## Sound

### tk-cinematic-score
- kind: score
- where: claude/serene-dirac-qm7wty:projects/turkish-airlines/sound/soundtrack.py
- what: 15 s modern cinematic score on `soundlib`: piano motif, pulse build that rises each section, a breath before one big hit, the motif again on the logo; SFX for split-flap clicks, a cabin ding, whooshes, a sub drop and a shimmer.
- use: set `CUES` to the cut times, `python3 sound/soundtrack.py` (about 5 s)
- cost: about 5 s
- score: 7 / ceiling 8.5 (Turkish Airlines rounds 1 and 3)
- limits: General MIDI instruments cap the feel at about 8.5. Check the hit through a 300 Hz high-pass (phone): it must be at least 3 dB over the build.
- license: own code; FluidR3_GM sound bank (MIT)
- used_in: turkish-airlines

### night-street-plate
- kind: script
- where: claude/peaceful-bohr-dma9qv:projects/rosenthaler-grill/scripts/plate.py
- what: Reprojects an equirectangular photo or HDRI (Poly Haven) into a flat 9:16 (or any size) plate, with exposure for HDR input (`EXP`). Used to make a real night-street backplate from the CC0 "hansaplatz" HDRI (Hamburg, Gründerzeit corner, shops at night).
- use: `EXP=-1.2 python3 -I scripts/plate.py hansaplatz_8k.hdr public/img/street.jpg 64 10 72 1440 2560` (yaw, pitch, vertical FOV, W, H); needs `opencv-python-headless` for .hdr
- cost: about 20 s per plate (8k HDR)
- score: plate in Rosenthaler Grill v1: critics 6–7 (limit: "visibly Hamburg, not Berlin")
- limits: A still photo (no motion). Shop signs and cars in the photo must be hidden in comp. 8k source gives about 22 px/degree: soft at 72° FOV on 2560 px.
- license: own code; Poly Haven HDRIs (CC0)
- used_in: rosenthaler-grill

### neon-sign-food-reel
- kind: Remotion component
- where: claude/peaceful-bohr-dma9qv:projects/rosenthaler-grill/src/Reel.tsx
- what: `Sign` (neon text with frame-accurate flicker map `FLICK`, red spill, over a plate), `PriceBlock` (dish name + red price tag that stamps in), `StreetBokeh`, `Flash` (background-only), `Leak` (golden light leak), `FilmLook` (grain + vignette). A 15 s restaurant reel: sign → 3 dishes with prices → claim → reviews → warm end card.
- use: replace images in `public/img/`, texts in `Reel.tsx`, times in `src/theme.ts` (= `CUES` in `sound/soundtrack.py`); render about 1.5 min
- cost: render about 1.5 min (15 s)
- score: v1 7/10 (6 roles); v3 scroll viewer 7.5/10; ceiling 8–8.5
- limits: Neon in Lobster: do not use a text stroke (overlapping contours show notches). Photos only: no real motion of food.
- license: own code; Lobster, Bebas Neue, Raleway (OFL)
- used_in: rosenthaler-grill

### electro-120-score
- kind: score
- where: claude/peaceful-bohr-dma9qv:projects/rosenthaler-grill/sound/soundtrack.py
- what: Original 120 BPM Berlin techno with subtle Turkish fusion (v6): A Hijaz scale, saz-like riff (GM shamisen 106 + nylon guitar 24, grace-note slides), synthesized darbuka (doum/tek, maqsum rhythm). Base: numpy kick, clap, hats, rim, crash and neon "zap"; GM rolling synth bass, e-piano min7 chord stabs (3-3-2 on the off-beats), low string hits, warm pad, soft maj7 end chords; sidechain pump; drum and bass gaps before cut accents.
- use: `python3 projects/rosenthaler-grill/sound/soundtrack.py` (4 s), edit `CUES`
- cost: 4 s
- score: sound designer 7/10 (round 1), ceiling 8.5
- limits: A GM saw-lead melody + brass stabs + bell arpeggio read as "childish" to the user: keep it melody-free. Cut accents inside a steady beat reach only 2–3 dB rise.
- license: own code; FluidR3_GM (MIT)
- used_in: rosenthaler-grill

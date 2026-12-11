# Making of: you direct, Claude crafts

One 90 s vertical film (1080 × 1920, 30 fps) about how we built this AI video workflow, from the first reel (5 Dec) to the asset catalog (PR #11, 11 Dec).

- Director's card: [DIRECTOR.md](DIRECTOR.md), approved 2026-12-11. Gate: `python3 .claude/skills/video-producer/scripts/check_director_card.py projects/making-of-series/DIRECTOR.md` gives PASS.
- Storyboard page: `docs/series/index.html`.
- Status: **previz v1** (half size, temp track). Next: your notes on direction, then detail.

## Method choice

| Method | Can it show the IMAGE line? | Expected ceiling | Time per fix | Risk |
| --- | --- | --- | --- | --- |
| **Remotion comp only** (reuse `site-screens-reel` look, `beat-cut-covers` cuts, real frames and real terminal output) | Yes: skill list, PASS checks and before/after are all 2D | 8–8.5 (motion design, no 3D needed) | about 3–6 min for 90 s | Text-heavy; must stay readable at phone size |
| Screen recordings of real sessions | Partly: real, but slow and small text | 6–7 | 30+ min per re-take | Hard to read on a phone, no beat sync |
| 3D studio set (Blender) | Yes, but nothing in the story needs 3D | about 8 | 1–2 h | Hours per fix for no gain |

Choice: **Remotion comp only**. Ceiling about 8–8.5, about 5 min per fix, so 3–4 critique rounds fit easily.

"No fake screens" (NEVER line): every terminal text is copied verbatim from a real run of the script, and the run is logged in `evidence/`. Every frame of a film comes from that film's branch.

## Structure (ARC)

120 BPM: 1 beat = 0.5 s = 15 frames. 1 chapter = 10 s = 20 beats.

Each chapter has the same 3 parts:
- **Problem** (2 s): one line, big type.
- **You direct / Claude crafts** (5 s): left chip "You" with the decision, then "Claude" with what it made, on a real frame or real output.
- **Proof** (3 s): one number lands (hit), and the new skill joins the skill list at the top of the frame (the IMAGE).

## Shot list

| ID | Time | Story beat | Picture (source) | Transition | Music | SFX | Feeling |
| --- | --- | --- | --- | --- | --- | --- | --- |
| open | 0–5 s | Problem: "A film needs a director, a 3D artist, a sound designer and a critic. I had one prompt." | Role words stack fast, light sweep across them | Content at frame 0 | Pulse starts, motif first phrase | Clicks per word; breath 4.8 s, hit at 5 s | Problem |
| c1 | 5–15 s | First reel from the site | Site screenshot → reel frame (`portfolio-reel/docs/preview.jpg`) | Light sweep | Motif, piano | Whoosh on cut; tick when `apple-show-video` joins the list (13 s) | Fix → proof |
| c2 | 15–25 s | Real glass in 3D | Bottle film, **sped up and blurred, no logo**; 300 frames counter; `scene.py` lines | Whip pan | Pulse adds hi-hat | Whoosh; hit on "300" (22 s) | Fix → proof |
| c3 | 25–35 s | The logo lost its holes → a rule | Rule text "keep the holes" from `logo-write-on/SKILL.md`; skill file opens | Wipe up | Same | Tick ×2: `logo-write-on`, `blender-3d-shot` (33 s) | Fix → proof |
| c4 | 35–45 s | Too bright, measured | Real `qc_frames.py` output, the "20.3 %" line highlights; blurred box frame | Zoom from blur | Bass enters | Hit on "20.3 %" (42 s); tick `video-producer` | Fix → proof |
| c5 | 45–55 s | What is the film about? | **This film's own Director's card**, the gate prints PASS; 8 critic names fan out | Iris | Strings pad | Tick ×2: `video-critique`, `sound-designer` (53 s) | Fix → proof |
| c6 | 55–65 s | 3D is not always better | Lollipop v1 (3D, 5/10) vs v2 (stills) split screen; "1.5 h → 12 min" | Split wipe | Pulse doubles | Hit on "12 min" (62 s) | Fix → proof |
| c7 | 65–75 s | Do not build twice | `ASSETS.md` scrolls, `check_assets.py --fetch` prints PASS, "11 assets" | Flash on background only | Build (riser 72.5–74.75 s) | Tick `asset-library` (73 s); breath 74.8 s | Fix → proof |
| proof | 75–85 s | Everything at once (IMAGE) | Full skill list (7), wall of real PASS checks, before/after mosaic of all 8 films (brand films blurred) | Hit at 75 s | Full band, motif high | Hit at 75 s; 8 small clicks as tiles land | Proof |
| end | 85–90 s | End card | "You direct. Claude crafts." + skill count, 100 % opacity to the last frame | Slow push-in | Held chord | Shimmer, fade 0.5 s | Serious tool |

Safe zone (9:16): x 60–960, y 220–1500. Captions sit there; the skill list sits at y 220–330.

## Look

- Colours from the site (`portfolio-reel/src/theme.ts`): midnight `#05070b`, ink `#f1f3f5`, muted `#a0aab8`, blue `#4e70ff` (Claude), orange `#ff914d` (You).
- Work Sans (OFL), light weight for big numbers. Keynote mood: light sweeps, big type, slow push-ins on the frames.
- Text only for now (no voice). Captions carry everything. The cut stays the same if a voice-over comes later.

## Never

No fake screens, no "AI does it all" (every chapter shows the person's decision first), no AI voice clichés, no brand logos (brand films only sped up and blurred).

## Files and commands

```sh
npm install
python3 sound/soundtrack.py          # from the repo root: python3 projects/making-of-series/sound/soundtrack.py (about 15 s)
B=$(find /opt/pw-browsers -name chrome-headless-shell -type f | head -1)
npx remotion render src/index.ts Film out/previz.mp4 --scale=0.5 --browser-executable=$B   # previz
```

- `src/theme.ts`: times (must match `sound/soundtrack.py`), colours, fonts.
- `src/data.ts`: every chapter's text, media and numbers. Each line comes from a PR, a skill file or `evidence/`.
- `src/Film.tsx`: open, chapters, proof, end card, skill list.
- `public/media/`: frames and clips from each film's branch. Brand films (bottle, donut box, airline) and the lifestyle reel (creator's images) are sped up and blurred (gaussian sigma 40 on the clip, plus 14 px in the mosaic). `raw/` (gitignored) holds the sources.
- `evidence/`: real output of `check_director_card.py`, `qc_frames.py` and `check_assets.py --fetch`. On screen, the qc lines show only the clip and p99 columns (the other columns are cut for phone size); the values are unchanged.

## Sound (temp track)

`sound/soundtrack.py`: 120 BPM, Cmaj7–Am7–Fmaj7–G, pad, synth bass, piano motif at each chapter start, strings from 45 s, brass stab on the hits. FluidR3_GM sound bank (MIT). SFX synthesized.

| Cue | Time (s) |
| --- | --- |
| Hits | 5, 75 |
| Whoosh on cuts | 15, 25, 35, 45, 55, 65, 85 |
| Proof number lands (soft impact) | 12, 22, 32, 42, 52, 62, 72 |
| Skill joins the list (tick) | 13, 33, 33.5, 43, 53, 53.5, 73 |
| Mosaic tiles (clicks) | 79–82.5, every 0.5 |
| End shimmer | 85 |

`analyze_audio.py` on `public/music.wav`: 0 FAIL. -14.4 LUFS, -1.17 dBTP, both hits within 1 frame. 1 WARN: the 5 s hit is 2.5 dB over the build on a phone speaker (target 3 dB): listen on a phone.

## Open items

- Frames from the branches: lollipop (`ccr-8fc68e71-o2eg4u`), coke (main), dunkin (`claude/dunkin-donuts-video-d5cnse`), VOLEURS (`ccr-44be299f-un0my5`), Turkish Airlines (`claude/serene-dirac-qm7wty`), openkx and chiara reels.
- After your notes: full size, detail pass, critique round (`video-critique`).

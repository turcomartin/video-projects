# Idea to video: you direct, Claude crafts

One 90 s vertical film (1080 × 1920, 30 fps). It shows how anyone can go from an idea to a finished video with this workflow, in 8 steps. The example is this film itself: every screen is a real step of making it.

- Director's card: [DIRECTOR.md](DIRECTOR.md), v2 approved 2026-12-11 ("I approve the new card"). v1 (our build history) was replaced after the previz v1 note: "I want to show how someone else can go from an idea to a video". Gate: `python3 .claude/skills/video-producer/scripts/check_director_card.py projects/making-of-series/DIRECTOR.md` gives PASS.
- Storyboard page (v1 plan): `docs/series/index.html`.
- Status: **previz v2** (half size, temp track). Next: your notes on direction, then detail, then critique round 1.

## Method choice

| Method | Can it show the IMAGE line? | Expected ceiling | Time per fix | Risk |
| --- | --- | --- | --- | --- |
| **Remotion comp only** (reuse `site-screens-reel` look, `beat-cut-covers` cuts, real frames and real terminal output) | Yes: skill list, PASS checks and before/after are all 2D | 8–8.5 (motion design, no 3D needed) | about 3–6 min for 90 s | Text-heavy; must stay readable at phone size |
| Screen recordings of real sessions | Partly: real, but slow and small text | 6–7 | 30+ min per re-take | Hard to read on a phone, no beat sync |
| 3D studio set (Blender) | Yes, but nothing in the story needs 3D | about 8 | 1–2 h | Hours per fix for no gain |

Choice: **Remotion comp only**. Ceiling about 8–8.5, about 5 min per fix, so 3–4 critique rounds fit easily.

"No fake screens" (NEVER line): every terminal text is copied verbatim from a real run of the script, and the run is logged in `evidence/`. Every frame of a film comes from that film's branch.

## Structure (ARC)

120 BPM: 1 beat = 0.5 s = 15 frames. 1 step = 9 s = 18 beats.

Each step has the same parts: title and the dot moves on the step map (0 s), **You** (1.5 s), **Claude** and the real screen (3 s), proof number lands (6 s).

## Shot list

| ID | Time | Step | Skill | Real screen (source) | Proof | Music | SFX |
| --- | --- | --- | --- | --- | --- | --- | --- |
| idea | 0–4 s | The idea | – | The user's first message (quote) | – | Pad, motif | Clicks at 0.2, 1.4, 2.6; riser; hit at 4 s |
| s1 | 4–13 s | Director's card | video-producer | `DIRECTOR.md` lines + gate output (`evidence/director_card.txt`) | PASS | Motif | Hit at 4; ticks 5.5, 7; land 10 |
| s2 | 13–22 s | Method | asset-library | Method table (this README) | 5 min per fix | Hi-hats in | Whoosh 13; land 19 |
| s3 | 22–31 s | Shot list + sound | sound-designer | `evidence/audio_v2.txt` | 0 FAIL | Same | Whoosh 22; land 28 |
| s4 | 31–40 s | Previz | apple-show-video | Previz v1 contact sheet + the user's real note | 1 note | Bass every beat | Whoosh 31; land 37 |
| s5 | 40–49 s | Render | video-producer | `evidence/ffprobe_previz.txt` + render time (2 m 6.7 s) | 2 min | Strings in | Whoosh 40; land 46 |
| s6 | 49–58 s | Measure | video-producer | `evidence/qc_previz.txt` | 0.1 % white | Claps, pulse doubles | Whoosh 49; land 55 |
| s7 | 58–67 s | Critique | video-critique | 8 roles (`video-critique/SKILL.md`); final: round 1 result | 8 critics | Same | Whoosh 58; land 64 |
| s8 | 67–76 s | Deliver | asset-library | `evidence/check_assets.txt`; final: delivery checks of this film | PASS | Build, riser | Whoosh 67; land 73 |
| film | 76–86 s | The film plays | – | Previz v1 at 9× speed, label "You are watching v2" | – | Full band, motif high | Hit at 76 |
| end | 86–90 s | End card | – | "Idea to video. You direct. Claude crafts." | – | Held chord | Shimmer, fade 0.5 s |

The step map (IMAGE) stays at the top (y 280–340) from 4 s to 86 s.

Second pass (final): steps 7 and 8 get this film's own critique round and delivery checks, so their screens are real for the version you see.

## Look

- Colours from the site (`portfolio-reel/src/theme.ts`): midnight `#05070b`, ink `#f1f3f5`, muted `#a0aab8`, blue `#4e70ff` (Claude), orange `#ff914d` (You).
- Work Sans (OFL), light weight for big numbers. Keynote mood: light sweeps, big type, slow push-ins on the frames.
- Text only for now (no voice). Captions carry everything. The cut stays the same if a voice-over comes later.

## Never

No fake screens, no "AI does it all" (every step shows the person's decision first), no AI voice clichés, no brand logos (v2 shows no brand film).

## Files and commands

```sh
npm install
python3 sound/soundtrack.py          # from the repo root: python3 projects/making-of-series/sound/soundtrack.py (about 15 s)
B=$(find /opt/pw-browsers -name chrome-headless-shell -type f | head -1)
npx remotion render src/index.ts Film out/previz.mp4 --scale=0.5 --browser-executable=$B   # previz
```

- `src/theme.ts`: times (must match `sound/soundtrack.py`), colours, fonts.
- `src/data.ts`: every step's text, screen and number. Each line comes from the user's words, the card, this README or `evidence/`.
- `src/Film.tsx`: idea, 8 steps, step map, the film plays, end card.
- `public/media/`: `previz-v1-fast.mp4` (previz v1 at 9× speed; its brand films are blurred, gaussian sigma 40) and `previz-v1-contact.png` (its contact sheet).
- `evidence/`: real output of `check_director_card.py`, `qc_frames.py` and `check_assets.py --fetch`. On screen, the qc lines show only the clip and p99 columns (the other columns are cut for phone size); the values are unchanged.

## Sound (temp track)

`sound/soundtrack.py`: 120 BPM, Cmaj7–Am7–Fmaj7–G, pad, synth bass, piano motif at each chapter start, strings from 45 s, brass stab on the hits. FluidR3_GM sound bank (MIT). SFX synthesized.

| Cue | Time (s) |
| --- | --- |
| Hits | 4, 76 |
| Whoosh on cuts | 13, 22, 31, 40, 49, 58, 67, 86 |
| Proof number lands (soft impact) | 10, 19, 28, 37, 46, 55, 64, 73 |
| You / Claude chips (tick) | step + 1.5, step + 3 |
| End shimmer | 86 |

`analyze_audio.py` on `public/music.wav` (v2): 0 FAIL, 0 WARN. -14.5 LUFS, -1.68 dBTP (master at -1.5 so the AAC encode stays under -1), both hits within 1 frame, both hits 3.5 dB or more over the build on a phone.

## Open items

- Frames from the branches: lollipop (`ccr-8fc68e71-o2eg4u`), coke (main), dunkin (`claude/dunkin-donuts-video-d5cnse`), VOLEURS (`ccr-44be299f-un0my5`), Turkish Airlines (`claude/serene-dirac-qm7wty`), openkx and chiara reels.
- After your notes: full size, detail pass, critique round (`video-critique`).

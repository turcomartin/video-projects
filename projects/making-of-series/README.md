# Idea to video: you direct, Claude crafts

One 50 s vertical film (1080 × 1920, 30 fps). It shows how anyone can go from an idea to a finished video with this workflow, in 8 steps. The example is this film itself: every screen is a real step of making it.

- Director's card: [DIRECTOR.md](DIRECTOR.md), v2 approved 2026-12-11 ("I approve the new card"). v1 (our build history) was replaced after the previz v1 note: "I want to show how someone else can go from an idea to a video". Gate: `python3 .claude/skills/video-producer/scripts/check_director_card.py projects/making-of-series/DIRECTOR.md` gives PASS.
- Storyboard page (v1 plan): `docs/series/index.html`.
- Status: **previz v7** (half size, temp track). v3 note: "You are repeating patterns at each stage. A push and zoom means actually zooming in" → each step has its own camera idea, with real 2–6× zooms on full-frame material (see "Camera per step"). Next: your notes, then detail, then critique round 1. v4 note: "I don't like the you claude section" → kept, restyled as subtitles: one line at a time, no pills, each timed to the camera move that shows it. v5 note: highlight the words "so it looks like it is being read" → read-along: words light up one by one (up to about 4 per second, faster when the line has less time). v6 note: "Keep it all white and turn the words yellow as if I was reading them", "And slightly bigger" → all words white, the word being read is yellow (#ffd23f), subtitles 48 px (was 40).

## Method choice

| Method | Can it show the IMAGE line? | Expected ceiling | Time per fix | Risk |
| --- | --- | --- | --- | --- |
| **Remotion comp only** (reuse `site-screens-reel` look, `beat-cut-covers` cuts, real frames and real terminal output) | Yes: skill list, PASS checks and before/after are all 2D | 8–8.5 (motion design, no 3D needed) | about 3–6 min for 90 s | Text-heavy; must stay readable at phone size |
| Screen recordings of real sessions | Partly: real, but slow and small text | 6–7 | 30+ min per re-take | Hard to read on a phone, no beat sync |
| 3D studio set (Blender) | Yes, but nothing in the story needs 3D | about 8 | 1–2 h | Hours per fix for no gain |

Choice: **Remotion comp only**. Ceiling about 8–8.5, about 5 min per fix, so 3–4 critique rounds fit easily.

"No fake screens" (NEVER line): every terminal text is copied verbatim from a real run of the script, and the run is logged in `evidence/`. Every frame of a film comes from that film's branch.

## Structure (ARC)

120 BPM: 1 beat = 0.5 s = 15 frames. 1 step = 5 s = 10 beats.

Each step: title and the dot moves on the step map (0 s), **You** (0.3 s), **Claude** and the real screen whips in (0.9 s), the camera pushes in to the line that matters (to 3.2 s), proof number lands (3.5 s).

## Shot list

| ID | Time | Step | Skill | Real screen (source) | Proof | Music | SFX |
| --- | --- | --- | --- | --- | --- | --- | --- |
| idea | 0–3 s | The idea | – | The user's first message (quote) | – | Pad, motif | Clicks at 0.2, 0.6, 1.8; riser; hit at 3 s |
| s1 | 3–8 s | Director's card | video-producer | `DIRECTOR.md` lines + gate output (`evidence/director_card.txt`) | PASS | Motif | Hit at 3; ticks 3.3, 3.9; land 6.5 |
| s2 | 8–13 s | Method | asset-library | Method table (this README) | 5 min per fix | Hi-hats in | Whoosh 8; land 11.5 |
| s3 | 13–18 s | Shot list + sound | sound-designer | `evidence/audio_v3.txt` | 0 FAIL | Same | Whoosh 13; land 16.5 |
| s4 | 18–23 s | Previz | apple-show-video | Previz v1 contact sheet + the user's real note | 1 note | Bass every beat | Whoosh 18; land 21.5 |
| s5 | 23–28 s | Render | video-producer | `evidence/ffprobe_previz_v2.txt` (render 1 m 36 s) | 96 s | Strings in | Whoosh 23; land 26.5 |
| s6 | 28–33 s | Measure | video-producer | `evidence/qc_previz.txt` | 0.1 % white | Claps, pulse doubles | Whoosh 28; land 31.5 |
| s7 | 33–38 s | Critique | video-critique | 8 roles (`video-critique/SKILL.md`); final: round 1 result | 8 critics | Same | Whoosh 33; land 36.5 |
| s8 | 38–43 s | Deliver | asset-library | `evidence/check_assets.txt`; final: delivery checks of this film | PASS | Build, riser | Whoosh 38; land 41.5 |
| film | 43–47 s | The film plays | – | Previz v2 at 22× speed, label "You are watching v3" | – | Full band, motif high | Hit at 43 |
| end | 47–50 s | End card | – | "Idea to video. You direct. Claude crafts." | – | Held chord | Shimmer, fade 0.5 s |

The step map (IMAGE) stays at the top (y 280–340) from 3 s to 47 s.

Second pass (final): steps 7 and 8 get this film's own critique round and delivery checks, so their screens are real for the version you see.

## Camera per step (v4)

The screen fills the frame; the camera moves in it (centre x, y and zoom; zoom eases in log space; blur from speed; same frame twice = a hard cut). References: auto-zoom screen-recording edits (Screen Studio, Tella, Camtasia) and SaaS product films (truck moves, Dutch tilt, floating UI).

| Step | Idea | Real material |
| --- | --- | --- |
| 1 Card | Starts at 2.6× and tracks down the lines; pull back; PASS stamp | `DIRECTOR.md` (values cut to fit), gate output |
| 2 Method | Table tilted in 3D; truck up the rows; slow methods struck out; table flattens | Method table (this README) |
| 3 Plan | Full-frame audio analysis; 4.2× into the red hit line; whip to the second hit; pull out; "0 FAIL" | `critique/audio.png` (v3) |
| 4 Previz | Starts 3× on one frame; pulls back to the whole contact sheet; the note slams in word by word | previz v3 contact sheet, the user's note |
| 5 Render | Tilted strips of real frames race by; counter to 2700; "96 s" | previz v3 frames, `evidence/ffprobe_previz_v2.txt` |
| 6 Measure | Hard punch-ins 1× → 2.2× → 6× to the pixels, a reading at each cut | previz v3 frame 200, `evidence/qc_frame200.txt` |
| 7 Critique | 8 cards dealt; whips to 3 of them; they stack into one list | 8 roles from `video-critique/SKILL.md` |
| 8 Deliver | Pull out from PASS; the step map flies to the centre, all stations lit | `evidence/check_assets.txt` |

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
| Hits | 3, 43 |
| Whoosh on cuts | 8, 13, 18, 23, 28, 33, 38, 47 |
| Proof number lands (soft impact) | step + 3.5 |
| You / Claude chips (tick) | step + 0.3, step + 0.9 |
| End shimmer | 47 |

`analyze_audio.py` on `public/music.wav` (v3, 50 s): 0 FAIL, 0 WARN. -14.3 LUFS, -1.68 dBTP (-1.29 after the AAC encode) (master at -1.5 so the AAC encode stays under -1), both hits within 1 frame, both hits 3.5 dB or more over the build on a phone.

## Open items

- Frames from the branches: lollipop (`ccr-8fc68e71-o2eg4u`), coke (main), dunkin (`claude/dunkin-donuts-video-d5cnse`), VOLEURS (`ccr-44be299f-un0my5`), Turkish Airlines (`claude/serene-dirac-qm7wty`), openkx and chiara reels.
- After your notes: full size, detail pass, critique round (`video-critique`).

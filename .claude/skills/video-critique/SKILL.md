---
name: video-critique
description: Run a critique round on a video (frames, contact sheets, cut strips, audio report or a full edit) with specialist critic roles - creative director, CG supervisor, anatomy and realism, continuity editor, colorist, brand and product, sound designer, and scroll-test viewer. Each role is a fresh agent with a narrow brief; the results are merged into one ranked fix list with the cost of each fix. Use it for every critique step in video-producer and blender-3d-shot, and when the user asks for a critique, a review, a second opinion or hints.
---

# Video critique (specialist roles, one merged fix list)

One general critic gives the same low score every round and few concrete hints. Narrow roles give numbers you can implement. Each role is a **new agent** that has not seen your work, your reasons or the other roles' answers.

**Gate:** do not start a round until the Director's card passes:
`python3 .claude/skills/video-producer/scripts/check_director_card.py projects/<name>/DIRECTOR.md`
If it fails, stop and ask the user for the missing lines. Every role judges against that card.

Scripts next to this file: `scripts/cut_strips.py` (frames at full frame rate around each cut, and a shot-length table) and `scripts/check_inputs.py` (every critic input exists and holds a report, not an error).

## 1. Roles

| Role | Prompt | Looks at | Typical finding |
| --- | --- | --- | --- |
| Creative director | `roles/creative-director.md` | Story, mood words, brand feel, hook | "Not seductive: flat light, a mouth that never moves" |
| CG supervisor | `roles/cg-supervisor.md` | Materials, light, render defects, the ceiling with these limits | "Halo around the case: rim light too hot" |
| Anatomy and realism | `roles/anatomy-realism.md` | Hands, faces, skin, contact and pressure, motion of the body | "The bullet passes through the lip; flesh must give" |
| Continuity editor | `roles/continuity-editor.md` | Cuts, repeated beats, the product across shots, timing, stale footage | "The hand reaches in twice across the cut at 6.5 s" |
| Colorist | `roles/colorist.md` | `qc_frames.py` numbers, one color for one thing, shot-to-shot match | "The bullet is orange-red, the lips are blue-red" |
| Brand and product | `roles/brand-product.md` | Product model, logo, palette, packaging, tagline, end card | "The alarm shot shows a different case" |
| Sound designer | `roles/sound-designer.md` | `analyze_audio.py` report and PNG, sync of hits to cuts, dynamics, balance, phone playback | "No breath before the hit at 10 s: rise only 1 dB" |
| Scroll-test viewer | `roles/scroll-viewer.md` | The first second, phone readability, safe zones, what a viewer remembers | "Nothing happens in the first 1.5 s" |

## 2. Which roles to run

| Stage | Roles |
| --- | --- |
| Previz | Creative director, continuity editor, sound designer (temp track), scroll-test viewer |
| Look development of one shot | CG supervisor + the role for that shot's subject (anatomy for people, brand for the product) |
| Full edit | All roles, in parallel, in one message |
| Sound only (a new mix) | Sound designer |
| User feedback on one thing ("the lips look dead") | Only the matching role, with the user's words as the goal |

Do not run more than 8 agents in one round. Run them in the background and in parallel.

## 3. The brief you give each role (the same for all)

Write it once in `critique/brief.md` in the project and paste it into each prompt:
- **The Director's card** (`DIRECTOR.md`), word for word: idea, feeling, image, sound, arc, mood, never.
- The story in 3–5 lines, the format, the length and the shot list with times.
- **Mood words** and the user's **"never" list** (for example, no hands, no nose).
- **Limits:** the assets (free, CC0, MIT), the hardware (CPU only), the render time per shot.
- The user's latest feedback, word for word.
- **The user's real question**, asked directly (for example, "Is this good enough to run as a paid commercial today?"). A score alone does not tell the user what to do.
- Do **not** add your own opinion or what you already fixed.

## 4. Inputs (prepare them before you start the agents)

- Key stills from the **current** code only (`keystills.sh` deletes the old frame first). A stale still gets flagged as a new defect.
- A contact sheet at 2 frames per second for the continuity editor (`ffmpeg -vf "fps=2,scale=120:-1,tile=17x3"`).
- **Motion evidence** (critics see only stills, so they cannot judge rhythm or easing from a contact sheet): `python3 .claude/skills/video-critique/scripts/cut_strips.py out/reel.mp4 --cuts <times> --out critique/cuts`. It writes one strip per cut (6 frames before, 6 after, at full frame rate, with frame numbers) and `shots.md` (the length of each shot, a flag under 1 s). Give the strips and the table to the creative director, the continuity editor and the scroll-test viewer.
- The `analyze_audio.py` report and PNG for the sound designer (see `sound-designer` section 5).
- The `qc_frames.py` output for the colorist.
- The reference images for anatomy and brand.
- Absolute paths. Each role reads the images with the Read tool.
- **Check the inputs, then start the agents.** It must print PASS:
  ```sh
  python3 .claude/skills/video-critique/scripts/check_inputs.py critique/brief.md critique/audio.txt critique/audio.png critique/stills critique/cuts
  ```
  A script that fails leaves an empty file or its error text (for example, a wrong flag makes it print only its usage). A critic with no input still returns a confident report, so check before, not after.

Before a full-edit round, send the cut to the user once and ask them to watch it **on their phone, at real size and speed, with sound**. Put their first reaction, word for word, in the brief. No agent can do this check.

## 5. What each role returns (same format)

```
Verdict: YES | NO | YES with fixes - <the real question from the brief> - one sentence why
Score: N/10 (against the brief)   Ceiling score: N/10 (against the best possible with these limits)
Creepy / broken now: one or two lines
Fixes (max 5, ranked by impact):
1. <where: shot, frame or time> - <problem> - <fix with numbers> - cost: comp | still | segment | asset
Not reachable with these limits: <what, and which limit>
```

## 6. Merge (you do this, not an agent)

1. Put all fixes in one table: role, where, fix, cost, how many roles found it.
2. Join duplicates. A fix that 2 or more roles found goes up.
3. Sort by impact, then by cost: comp (seconds) before still (minutes) before segment (hours) before asset (new model).
4. **Check each claim** before you act on it. Measure (`qc_frames.py`, pixel samples, bounding boxes) or look at the frame. Drop wrong claims and say why (for example, "no black frames at the end: measured with blackdetect"). If a measurement is unclear, look at the frame (a color mask can count a blue object as sky).
5. Do the comp fixes at once. Give the user the segment and asset fixes as a short list with the time for each, and let them choose.
6. Keep a score table per round in the README: round, score per role, ceiling scores.
7. **Add each defect you fixed to `critique/regressions.md`**, one row each, with a check that a person or a script can run on the next version:

   | # | Defect | Where | Fixed in | Check |
   | --- | --- | --- | --- | --- |
   | 1 | <what was wrong, e.g. a line draws from the wrong end> | <shot, time> | <version> | <a frame to look at and what it must show> |
   | 2 | <e.g. logo color changed on the end card> | <shot, time> | <version> | <a measurement and its target, e.g. logo pixels = the logo file colors> |

   Before each round and each final, run every check on the new version. A failed check is a blocker and goes first in the next fix list. A later fix can undo an earlier one, most often when a segment is rendered again from code or settings that changed for another fix.

## 7. When to stop

- Stop when the scores are flat for 2 rounds. Tell the user the realistic ceiling and what blocks it (an asset, the hardware, the time).
- Do not promise a 10. Say which role blocks it and why.
- **When a critic names a limit (CPU time, free assets), change the method before you push harder.** For example, noise and blur smear on a CPU: not more samples, but hero stills animated in comp (`blender-3d-shot` section 7).

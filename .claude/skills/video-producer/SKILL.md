---
name: video-producer
description: Main skill to produce a short video (ad, reel, product or brand film) from brief to delivery. It starts with a low-detail previz of the whole film, directs the shots, cuts the work into segments that can be rendered again one at a time, measures and corrects exposure, color and saturation, runs critique rounds, and composites the final edit. Use at the start of any video request, and when a delivered video gets feedback. It calls blender-3d-shot (3D), logo-write-on (logos) and apple-show-video (Remotion edit, music) for the details.
---

# Video producer (direct, segment, measure, critique, composite)

You are the producer and the director. Other skills do the craft work:

| Need | Skill |
| --- | --- |
| A realistic 3D object, 3D camera, light | `blender-3d-shot` |
| A brand logo, logo on a 3D object | `logo-write-on` |
| Remotion edit, beat-locked timeline, original music, render in the container | `apple-show-video` |
| Critique rounds with specialist roles, one merged fix list | `video-critique` |

Script next to this file: `scripts/qc_frames.py` (exposure and color numbers for frames, frame folders and videos).

The rule for every step: **see the whole film rough before any part of it is fine (previz), change the cheapest thing first, and measure before you look.** A comp change costs seconds, a 3D still costs minutes, and a 3D shot costs hours.

## 1. Brief (one short message, then go)

Ask at most 4 questions with options, and give a recommended default for each: look (3D, 2D, mixed), format (9:16, 16:9, 1:1), logo source, and content (which products). Do not ask about things you can decide. If a message from the user is cut off (for example, it ends in "..."), use a clear placeholder, continue, and ask for the rest. Keep the placeholder in one constant (for example, `END_TEXT`).

Also get these two things at the start, because late answers change shots that are already rendered:
- **Mood words** for each key shot (for example "seductive", "flesh, not plastic") and **2–3 reference images** for the shots with people or hands.
- **A "never" list:** things the user does not want to see (for example, no hands, no nose, no glass cover). Write it in the README next to the shot list.

## 2. Treatment and shot list

Write a shot list before you write code. Put it in the project README as a table. Each shot has:

| Column | Example |
| --- | --- |
| ID and time | `box`, 0–5 s |
| Story beat | Lights come up on the box, the lid opens, the camera cranes into the box |
| Camera | Low dolly 9–16°, then a crane to 62°, 50 mm, f/2.8, focus pull from the box edge to the donuts |
| Light | Rims come up first, then the key light. Warm (tungsten) for food. |
| Transition in/out | Fade from black / whip pan |
| Source | 3D (`scene.py --shot box`) or comp |
| Music cue | Riser 3.9–4.95 s, hit at 5 s |

Directing rules:
- **Repeated shots need variation.** When N products get the same beat, give each its own camera move (push-in, orbit, crane, tumble, dutch angle, macro pull-out) and its own entrance (sweep, whip, zoom, wipe, flash, iris). Keep the timing, framing and label position the same, so the series still reads as one.
- **Show the product's best face when it matters.** On a 360° turn, time it so the hero side (the frosting, not the bottom) faces the camera when the label comes in and at the end.
- **Cinematic means:** light that comes up from black, a shallow depth of field with a focus pull, slow camera moves with easing, a dark set with a falloff, film grain and a vignette in comp, and motivated transitions. It does not mean a long black screen: the first frame with content comes before 0.5 s (feeds are scrolled).
- **Match cuts between looks.** If shot A is a dark 3D set and shot B is a flat graphic, bridge them (a light leak, a whip, or an element that carries across). Say so in the shot list.
- **End card:** the logo is clear, one product image, short text in the safe zone, and at least 60 px between the text and the image. It should move a little (a slow push-in).
- **Safe zone (9:16):** x 60–960, y 220–1500.
- **Design around what CG does badly.** With free assets and a CPU, hands, faces, hair and cloth look fake (a mannequin hand, a "dead" face). Show the action another way first: a shadow only, mist, a cut, an out-of-frame move, or the product moves by itself. Use a body part only when the story needs it, and agree on its reference before you add detail.
- **No repeated beats across a cut.** The end of shot A and the start of shot B must not show the same action or the same framing (for example, a hand that reaches in twice). Check every cut on a contact sheet with 2 frames per second.

## 3. Segments (so you render again only what changed)

Each shot is a separate render unit with its own output file. Only the edit (Remotion) puts them together.

```
frames/<shot>/f0000.png ...     # raw frames, gitignored, a render resumes from here
public/<shot>.mp4 | .webm       # encoded segment (VP9 with alpha when it goes over comp graphics)
public/<still>.png              # stills (end card product, rest poses)
```

Rules:
- One render script runs all segments. It skips frames that exist, so it resumes after a stop or a container restart. It encodes at the end.
- To render one segment again, delete only its folder (`rm -rf frames/box`) and run the script again. Delete by exact path, not with a wildcard.
- Use environment variables for the values you tune (`BOX_EXP`, `VIEW`, `WARM`), so you can test without editing code.
- Do not edit a bash script while it runs (bash reads it while it runs).
- Renders longer than about 10 minutes run in the background. Background tasks stop after 2 h and when the container restarts. The resume rule makes this safe: check the last frame (open it with Pillow) and start again.
- Test renders and the main render share the same CPU. Each test makes the main render slower. Tell the user the new end time when you test during a render.
- A file you edit while a segment renders is read again when the next segment starts. Commit a change before the segment that needs it starts, and do not leave a file half-edited.
- Keep text, graphics, grade and transitions out of the 3D renders (see `blender-3d-shot` section 1).
- A table in the README lists each segment, its command, its render time and its output.

## 4. Previz first (low detail, the whole film)

Get the direction right before you spend time on detail. A previz shows camera, timing, framing, light direction and the cuts. It does not show materials. Fine detail is expensive in every later render, so it comes last.

1. **Grey or flat-color blockout.** Use simple shapes and plain materials (one color, roughness 0.5): no procedural textures, bumps, sprinkles or subsurface scattering. Add the real logo and brand colors only where they help you read the shot.
2. **Render it fast.** Use EEVEE, or Cycles at 8 samples, 25–50 % size, every 2nd frame (hold each frame for 2 frames in the edit). Use the real camera moves and lens, and the real light directions with simple light power.
3. **Cut the full edit with it.** Use the real music, text, transitions and end card. Every segment exists, even if it is rough.
4. **Send it to the user as "previz".** Ask only about direction: story, order, camera, timing, framing, mood. Say clearly that materials and light quality come later.
5. **Only after the user agrees, add detail in this order:** light (color, exposure, measured with section 7), then materials and textures, then fine detail (pores, grain, crumbs). Check each step on test frames (section 5), not on full renders.

Detail costs render time, so plan for it:
- Each procedural texture (noise, Voronoi) is calculated again for each light sample. In the Dunkin' box shot, a paper grain and dough pores made each frame about 30 % slower (40 s to 51 s per frame on 4 CPU cores). Before a long final render, bake heavy procedural textures to image textures, or turn them off on objects that are small or out of focus.
- **Estimate time from the heaviest frames, not the first ones.** Render the frame with the most in view (open box, all products, shallow depth of field) and multiply. The first frames are often dark or simple, and they give a time that is too low.
- Tell the user the time for each segment before you start. A background task stops after 2 h, so split longer renders (the resume rule in section 3 makes this safe).

## 5. Look development (before the long render)

1. Render 2–3 key frames of each changed segment (the first frame with content, the middle and the last) at `--pct 50` and low samples. Each one takes about 15–50 s.
2. Measure them (section 7), then look at them in a side-by-side image (`ffmpeg ... hstack`).
3. Test 2–3 options at once (for example, 3 exposures or 2 view transforms) and choose with numbers and the picture. Send the best test still to the user when the change is visible and the full render is long.
4. **Test the extreme frames, not only the easy ones:** the most deformation, every contact (an object on skin, a finger on a cap), every open and closed state (a mouth that parts), and the first and last frame of each move. Most defects showed only there (a torn lip line, a grey mouth interior, a nose in the frame).
5. Start the full render only after this. Tell the user the time it takes, and offer to stop it if they want a change.

## 6. Materials and light (what users notice)

- **Too glossy = fake.** Paper and card: roughness 0.8 or more, no clear coat, specular about 0.3, a fine fiber bump and a slight tone variation. Baked food: roughness about 0.85, low specular, pores (Voronoi), crumb (noise) and uneven browning. Icing and chocolate: some sheen (roughness about 0.4, a light coat), not a mirror.
- **Texture must be visible at the delivery size.** Check a crop at 100%. If you cannot see it, make the scale bigger and the bump distance larger.
- **Skin and lips (flesh, not plastic):** subsurface scattering, pores and fine creases that you can see at the delivery size, roughness that varies (oily and dry areas), a slight color mottling, and a soft sheen. Skin must deform where an object presses on it. A face that does not move looks dead: add a breath or a small motion.
- **Food light is warm.** Key about (1, 0.80, 0.58) and inner or bounce light warmer. A white product reads as cream under warm light. That is correct, but measure that it does not clip.
- **White objects clip first.** Light the scene for the white object, not for the dark one.

## 7. Measure and correct (exposure, color, saturation)

Run on test frames, on each segment, and on the final video:

```sh
python3 .claude/skills/video-producer/scripts/qc_frames.py frames/box public/spin/donut0.webm out/reel.mp4 --every 15
python3 .claude/skills/video-producer/scripts/qc_frames.py frames/box --neutral 0.3,0.1,0.7,0.3   # region on a white object
```

| Number | Target | When it fails |
| --- | --- | --- |
| clip% (bright area) | under 2 % on products and 3D. White text and logos in comp are pure white on purpose: ignore them. | In 3D: lower the exposure or the light, or use AgX. You cannot recover clipped detail in comp. |
| p99 luma | 225–245 | Over 250 = overexposed. Under 200 = dull. Change the exposure. |
| p50 luma | Close between shots that follow each other (±25), except a planned dark-to-bright change | Change the exposure, or grade in comp |
| crush% | Under 5 %, unless a black area is on purpose (an intro from black, a dark set) | Lift the fill light or the shadows |
| sat | Products 0.35–0.7. Brand graphics can be higher. | Under: more saturation in the grade, or a less flat view transform. Over 0.8 on food: lower it. |
| cast on white | \|R-G\| and \|B-G\| under 6 for neutral white. A warm cast (R-G 6–20, B-G negative) is fine under food light, but only if you chose it. | Change the light color or white balance in 3D, or grade in comp |

View transform: **Standard** gives strong colors but clips early. **AgX** does not clip but makes colors flat and grey. Use Standard with less exposure first. If AgX is necessary, use `AgX - Punchy` and add saturation in the grade.

Where to fix:
- Clipped highlights, wrong light direction or color: **3D** (render the segment again).
- A small shift in brightness, contrast or saturation (±0.3 stop, ±15 % saturation) on data that is not clipped: **comp** (`filter: brightness() contrast() saturate()` in Remotion, or `eq` in ffmpeg). This takes seconds.

## 8. Critique rounds (a separate agent)

Use `video-critique`: it picks the specialist roles for the stage and merges their fixes. The rules below still apply.

After each full edit, start a new agent that has not seen your work or your reasons. Give it a contact sheet (one frame every 1–1.5 s), key stills and the brief, but not your conclusions. Give it the limits too (free assets, CPU only, what the user does not want). Ask for:
- a score from 1 to 10, and a second score against the best result possible with these limits,
- at most 5 problems that can be fixed, ranked by impact, each with where it is and the fix.

Rules for useful critiques:
- **Never show stale footage.** Every still must come from the current code. A still from an old segment gets flagged as a new defect.
- **Narrow critiques give the best hints.** One shot and one goal (for example, "make the lips seductive") gives concrete numbers. A general "score the film against Dior" gives the same low score every round.
- **Stop when the score is flat for 2 rounds.** Tell the user the realistic ceiling and what blocks it (assets, hardware), and let them choose.

Then:
- Fix the cheap items (comp) at once.
- Give the expensive items (3D) to the user as a short list with the time each one takes, and let them choose.
- Run the numbers in section 7 on every item the critique calls "too bright", "dull" or "washed out", before you change anything.
- For design alternatives, run a chain: v1 → critique → v2 → critique → ... Keep each version in the code and rank them in the README.

## 9. Compositing (the final edit)

In Remotion (see `apple-show-video`):
- Segments go in `Sequence` blocks that follow the shot list times. The times go in one `theme.ts`, and the music uses the same times.
- Masked transitions (sweep, wipe, iris) reveal the color of the shot before, never black.
- Film look on top of everything: a light vignette, grain (opacity about 0.08, a new seed each frame), and light leaks on the cuts.
- Grade in one place (a wrapper per segment) so a change is one line.
- Text: one font (OFL), safe zone, a blur or letter-spacing entrance, no counters or UI unless the brief asks for them.
- Audio: original music, cues on the cuts, true peak under -1 dBFS, about -14 LUFS for social platforms.

## 10. Delivery checks

1. `ffprobe`: duration, frame count, fps, size, audio stream.
2. A contact sheet of the full video. Look at every frame for black or empty frames at the cuts.
3. `qc_frames.py` on the final video: no product shot over the targets.
4. Loudness: `ffmpeg -i out.mp4 -af ebur128=peak=true -f null -`.
5. Copy to `docs/<name>.mp4`, update the README (shot list, segments, commands, open items), commit and push.
6. Send the video. In 3–5 short lines, say what changed and what is still open, with the time each open item takes.

## 11. Feedback after delivery

Sort each request:
- **Comp** (text, layout, timing, grade, transitions): change it, render the edit again (about 10 min), deliver.
- **3D still** (end card product, rest pose): render the still again (about 1–2 min), then the edit.
- **3D segment** (light, material, camera): first look development (section 5) with numbers, then render only that segment again.

If the user says a picture is "too white", "too dark" or "dull", measure first, then show the numbers in your reply. The user can then trust the fix.

The same rule applies to shape: if something looks "disjointed" or "off", measure it (bounding boxes, centers, distances) before you change it. One measurement is faster than several guesses.

Keep large preview videos out of the git history when you can (a release, a storage bucket, or only the final version in `docs/`). Each preview mp4 makes every later clone bigger.

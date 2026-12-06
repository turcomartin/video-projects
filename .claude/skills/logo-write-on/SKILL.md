---
name: logo-write-on
description: Animate an existing brand logo so it writes itself on screen (script logos, wordmarks, signatures) in Remotion, and keep it identical to the logo the user provided. Use when a video needs a logo reveal, logo build-up, handwriting or signature effect, or a logo on a 3D object. Covers getting the exact logo, converting it to SVG paths, the write-on animation, a pixel compare with the reference, and a review by a separate critique agent.
---

# Logo write-on (exact logo, animated)

Files next to this skill: `scripts/logo_to_paths.py`, `scripts/compare_logo.py`, `templates/WritingLogo.tsx`, `references/critique.md`.
For a logo on a 3D object, also read the `blender-3d-shot` skill.

## Rule 1: the logo is the logo

The most common failure is a logo that is "close" but not the provided logo. Viewers and clients see the difference at once.

- Use the logo file the user provided. If there is none, ask for one, or get the official vector (the brand's press kit, or a reliable source such as Wikimedia Commons). Tell the user which source you used.
- Do not type the brand name in a similar font. Do not redraw, trace by hand, simplify, re-kern or "clean up" the logo.
- Do not change the shapes to make the animation easier. Change the animation.
- "Logo fonts" from free font sites are usually fan redraws. They look right at a glance but fail a pixel compare (wrong width, shifted letters). Use one only if it passes step 3 against the official logo.
- Allowed changes: size, position, one flat color from the brand palette. Nothing else, unless the user asks.
- Keep the source file in the project (for example `public/logo-source.svg`) with its source and license note.

## Rule 2: keep the holes

The second most common failure: the holes inside the logo get filled. Counters (o, a, e, d), loops, and gaps in ribbons or outlines become solid, and the logo looks like a blob.

- The holes are part of the logo. Count them in the reference before you start.
- Cause: each contour drawn as its own filled shape. An inner contour then fills instead of cutting a hole.
- Fix: draw the fill as ONE path with all contours (`LOGO_PATHS.join(' ')`) and the source fill rule (`LOGO_FILL_RULE`).
- The same applies to masks, clip paths and 3D meshes.
- Proof: `compare_logo.py` must print the same hole count for ours and the reference.
- Check every state: during the animation, at its end, and on any later card that shows the logo.

## 1. Get the paths

```sh
pip install fonttools skia-pathops pillow numpy
S=.claude/skills/logo-write-on/scripts
python3 $S/logo_to_paths.py --svg public/logo-source.svg --out src/logoPath          # official SVG
python3 $S/logo_to_paths.py --font public/fonts/logo.ttf --text "X" --out src/logoPath  # logo font
```

- Output: `src/logoPath.svg` (filled, for checks) and `src/logoPath.ts` (`LOGO_VIEWBOX`, `LOGO_TRANSFORM`, `LOGO_PATHS` sorted left to right, `LOGO_X`, `LOGO_X1`, `LOGO_FILL_RULE`).
- Logo fonts can map characters in odd ways. Some draw the whole logo in a single character; typing the brand name then gives wrong glyphs. Open `logoPath.svg` and look before you continue.
- Browsers can refuse old or broken TTF files as web fonts. Do not fight it: use the SVG paths. They also give the outlines for the animation.
- SVG input: convert text, shapes and strokes to paths first (Inkscape: Path > Object to Path). The script stops on anything else.

## 2. Check the paths against the reference (before any animation)

```sh
# reference.png: the provided logo, or the official vector rendered flat (not a photo of a curved object)
# ours.png: logoPath.svg rendered, or a crop of the final animation frame
# Render both in one color on a plain background.
python3 $S/compare_logo.py reference.png ours.png --out diff.png
```

Pass: IoU >= 0.90, same hole count, aspect within 2 %. Look at `diff.png` too: red = missing in ours, cyan = added in ours.

## 3. Animate

Copy `templates/WritingLogo.tsx` next to `logoPath.ts`. How it works:

1. The outlines (one stroked path) are revealed by a hard-edged mask at the pen position. No line can appear ahead of the pen.
   - Do not dash-draw each contour (`strokeDashoffset`). An outline starts at an arbitrary point, not at its left end, so parts draw backwards or ahead of the pen. With a fixed duration per contour, long swashes finish before the pen arrives. Round caps at zero length also paint stray dots.
2. A glowing pen tip travels in front of the outlines.
3. The fill wipes in behind the pen with a moving gradient mask. Then the outlines fade out.
4. Timing: about 1.5 s of pen travel. In a music-driven edit, end the fill on a beat.
5. Size: keep the whole logo (swash tips included) inside the safe zone of the format. For vertical 1080 × 1920: x 60-950, and out of the top 220 px and the bottom 420 px. Include any scale animation in this check.
6. The final logo is flat: no glow or shadow on it after the write-on. The glow belongs to the pen only.
7. Keep the holes (Rule 2) in every layer: fill, outlines, masks.

## 4. Logo on a 3D object

- Build the mesh from the same source file (SVG or font). Never from a look-alike font.
- Merge overlapping shapes first (`logo_to_paths.py` does it; in Blender use skia-pathops `simplify()`). Official SVGs often overlap parts (a swash tail over a letter). Browsers fill overlaps, but Blender's curve fill cuts them out: the overlapping part renders hollow.
- Place the logo on the real surface height too (a domed cap top), not on one flat plane.
- Build ALL contours into ONE curve (2D, fill both sides), so the holes stay open. Convert the SVG paths to Bezier splines (for example with `fontTools.svgLib.path.parse_path`). Look at the mesh from the front.
- Wrap it onto the real surface. On a curved object, use the real radius at each height, not one cylinder radius, or the logo sinks into bulges.
- Brand colors: see `blender-3d-shot` (view transform).
- Do not add text or marks to a real product that it does not have.
- To fix a logo in a finished 3D render, re-render only a box around it (see `blender-3d-shot`, section 6).

## 5. Critique by a separate agent (required)

Your own review is not enough: you see what you meant to make. When the logo animation is rendered, start a NEW agent (Agent tool, `general-purpose`). Give it:

- the reference logo file and its source,
- 6 stills: start, 25 %, 50 %, 75 % and end of the write-on, plus any later frame that shows the logo,
- the `compare_logo.py` output and `diff.png`,
- the prompt in `references/critique.md`. Do NOT give it your opinion.

Expect it to find problems you missed. Fix every FAIL, render again, and run the critique again until it reports no FAIL. Tell the user what the critique found and what you fixed.

## 6. Before delivery

1. `compare_logo.py` passes on the end frame of the write-on and on every later logo, with the same hole count as the reference.
2. The critique agent reports no FAIL.
3. Text near the logo is not clipped (descenders: gradient text needs bottom padding).
4. The logo source and license are in the project README.

---
name: logo-write-on
description: Animate an existing brand logo so it writes itself on screen (script logos, wordmarks, signatures) in Remotion, and keep it identical to the logo the user provided. Use when a video needs a logo reveal, logo build-up, handwriting or signature effect, or a logo on a 3D object. Covers getting the exact logo, converting it to SVG paths, the write-on animation, a pixel compare with the reference, and a review by a separate critique agent.
---

# Logo write-on (exact logo, animated)

Working example: `projects/coke-reintro/` (`src/logoPath.ts`, `WritingLogo` in `src/Reel.tsx`).
Files next to this skill: `scripts/logo_to_paths.py`, `scripts/compare_logo.py`, `templates/WritingLogo.tsx`, `references/critique.md`.

## Rule 1: the logo is the logo

Our biggest mistake was not sticking to the logo the user provided. Every time we drew, typed or "matched" a logo by eye, the user saw it at once.

- Use the provided logo file. If there is none, ask for one, or get the official vector (brand press kit, Wikimedia Commons SVG) or the logo font. Tell the user the source.
- Do not type the brand name in a similar font. Do not redraw, trace by hand, simplify, re-kern or "clean up" the logo.
- Do not change its shapes to make the animation easier. Change the animation.
- **"Logo fonts" from font sites are fan redraws.** The Loki Cola font looked right but failed the compare against the official vector: 8 % too wide, "Cola" shifted, IoU 0.59. We shipped it before we checked. Use a logo font only if it passes step 3 against the official logo.
- Allowed changes: size, one flat color from the brand palette, position. Nothing else, unless the user asks.
- Keep the source file in the project (`public/`) with its license note.

## Rule 2: keep the holes

Our second big mistake: the holes inside the logo were filled. The counters of o, a, e, the loops of C and l, and the gaps in the ribbon became solid. The logo looked like a blob.

- The holes are part of the logo. Count them in the reference before you start (Coca-Cola: 7).
- Cause: we drew each contour as its own filled `<path>`. An inner contour then fills instead of cutting a hole.
- Fix: draw the fill as ONE `<path>` with all contours (`LOGO_PATHS.join(' ')`) and the source fill rule (`LOGO_FILL_RULE`).
- The same applies to masks, clip paths and the 3D mesh. In Blender, build the mesh from the whole glyph or SVG at once, then look at it from the front.
- Proof: `compare_logo.py` must print the same hole count for ours and the reference. Ours had 0 against 7.
- Check every state: during the write-on, at the end, and on the end card.

## 2. Get the paths

```sh
pip install fonttools pillow numpy
S=.claude/skills/logo-write-on/scripts
python3 $S/logo_to_paths.py --svg public/logo-source.svg --out src/logoPath   # official SVG
python3 $S/logo_to_paths.py --font public/fonts/logo.ttf --text "C" --out src/logoPath   # logo font
```

- Output: `src/logoPath.svg` (filled, for checks) and `src/logoPath.ts` (`LOGO_VIEWBOX`, `LOGO_TRANSFORM`, `LOGO_PATHS` sorted left to right, `LOGO_X`, `LOGO_X1`, `LOGO_FILL_RULE`).
- Logo fonts can be odd. In the Coca-Cola font, the character `C` draws the WHOLE logo. Typing "Coca-Cola" gave random glyphs. Open `logoPath.svg` and look before you continue.
- Chrome can refuse old logo TTFs as web fonts (NetworkError). Do not fight it: use the SVG paths. They also give the strokes for the animation.
- SVG input: convert text, shapes and strokes to paths first (Inkscape: Path > Object to Path). The script stops on anything else.

## 3. Check the paths against the reference (before any animation)

```sh
# reference.png: the flat logo the user gave, or the official vector rendered flat
#   (not a photo of a curved object). Render both black on white, same size.
# ours.png: a still of logoPath.svg or of the final animation frame, same colors
python3 $S/compare_logo.py reference.png ours.png --out diff.png
```

Pass: IoU >= 0.90, same hole count, aspect within 2 %. Look at `diff.png` too: red = we miss it, cyan = we added it.

## 4. Animate

Copy `templates/WritingLogo.tsx` next to `logoPath.ts`. How it works:

1. The outlines (one stroked path) are revealed by a hard-edged mask at the pen position. So no line can appear ahead of the pen.
   - Do not dash-draw each contour (`strokeDashoffset`). We tried it twice. With a fixed duration, a long swash was fully drawn before the pen arrived. With timing per contour, the ribbon still drew from its right end, because an outline starts at an arbitrary point. Round caps at zero length also painted stray dots. The critique found all of this.
2. A glowing pen tip travels in front of the strokes.
3. The fill wipes in behind the pen with a moving gradient mask. Then the outlines fade out.
4. Timing: about 1.5 s of pen travel. Put the end of the fill on a beat.
5. Size: in 1080 × 1920, keep the whole logo (swash tips included) inside x 60-950. Our 820 px logo touched x 962.
6. The final logo is flat: no glow or shadow on it after the write-on. The glow belongs to the pen only.

Keep the holes (Rule 2) in every layer: fill, strokes, masks.

## 5. Logo on a 3D object (Blender)

- Build the logo mesh from the same source (font glyph or SVG import). Not from a look-alike font.
- Wrap it to the object's real surface. On a curved bottle, use the radius at each height (`np.interp(z, zs, rs)`). A single cylinder radius makes the logo sink into bulges.
- Brand red: use the Standard view transform. AgX/Filmic shift red to salmon.
- Build the mesh from ALL contours in ONE curve (2D, fill `BOTH`), so the holes stay open. Example: `logo_mesh()` in `projects/coke-reintro/blender/scene.py` (SVG → Bezier curve via fontTools).
- Fixing the logo in a finished 3D render: do not re-render everything. Render only a box around the logo per frame (`scene.py --logo-region`: Cycles border render, box from the logo bounding box projected to the camera, plus 60 px). Then blend the boxes into the old frames with a feathered edge (`blender/patch.py`). Coke fix: about 6 s per frame instead of 30 s. Check: the edge ring of the box must match the old frame (mean difference < 3 of 255). Do not turn on `film_transparent` for the box: it removes the backdrop (our first try: difference 28).
- Never add text to the product that the real product does not have (we put "RE-INTRODUCED" on the cap; the user removed it).

## 6. Critique by a separate agent (required)

When the logo animation is rendered, start a NEW agent (Agent tool, `general-purpose`). Do not review your own work only. Give it:

- the reference logo file and the source of it,
- 6 stills: start, 25 %, 50 %, 75 %, end of the write-on, and the end card,
- the `compare_logo.py` output and `diff.png`,
- the prompt in `references/critique.md`. Do NOT give it your opinion.

First test (coke-reintro): my own reviews said "looks right". The critique agent found 5 FAILs: wrong logo source, strokes ahead of the pen, safe zone, halo on the final logo, a faint subline. Expect this. Fix every FAIL, render again, and run the critique again until it reports no FAIL. Tell the user what the critique found and what you fixed.

## 7. Before delivery

1. `compare_logo.py` passes on the final frame of the write-on, with the same hole count as the reference.
2. Critique agent: no FAIL.
3. Text near the logo is not clipped (descenders: gradient text needs bottom padding).
4. Logo source and license are in the README.

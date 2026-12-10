---
name: blender-3d-shot
description: Make a realistic 3D shot with Blender (bpy as a Python module, Cycles, in a cloud container) for a video edit, and decide what to model in 3D versus what to do in compositing (Remotion, ffmpeg or any editor). Use when a video needs a photoreal object, a 3D camera move, glass, liquid, metal or reflections, or when an existing 3D render must change. Optimized for reliable renders and cheap changes after feedback.
---

# Blender 3D shot (model what light touches, comp the rest)

Templates next to this file: `templates/scene.py` (scene skeleton with all run modes), `templates/patch.py` (blend re-rendered boxes into an existing render).
For logos or printed graphics on 3D objects, also read the `logo-write-on` skill.

## 1. The main decision: 3D or comp?

A 3D change costs minutes to hours of render time. A comp change costs seconds. Expect feedback after every delivery, so plan for change.

| Put in **3D** | Put in **comp** |
| --- | --- |
| The shape of the hero object | All text: captions, titles, labels, end cards |
| Materials that light passes through or reflects: glass, liquid, metal, coated paint | Glows, flares, glints, sparkles |
| Light, shadows, reflections, refraction | 2D graphics and logo animations |
| Graphics that must bend with a surface (labels, prints, engravings) | Color grade, vignette, contrast (small changes) |
| Fine surface detail: drops, scratches, texture | Timing, cuts, speed, transitions |
| Camera moves with real parallax or perspective | Flat backgrounds, blur, overlays |

Rules:
1. If it does not interact with light, put it in comp.
2. If the client is likely to change it (copy, text color, timing), put it in comp.
3. If a comp effect must follow a 3D object exactly (a glow around a contour, a highlight, a shadow), render a **mask pass** (`--mask`) and build the effect from the mask. The effect can then change without a 3D render.
4. Do not add anything to a real product that the real product does not have. Messages go in comp.
5. Fix brand colors in the 3D material and the view transform, not with comp filters. Saturation filters shift hues.
6. **The motion can go in comp too.** If the object is flat and faces the camera, and it spins around the view axis or moves without parallax, render one hero still and animate it in comp (section 7). This is often 5-10× faster than a frame-by-frame render, with more samples per pixel.

## 2. Setup (cloud container or any Linux machine)

```sh
python3 -m venv bv && bv/bin/pip install bpy numpy   # bpy wheel = Blender as a Python module
bv/bin/python scene.py -- --start 0 --end 0 --samples 16 --pct 50 --out preview
```

- Pin the bpy version in the project README. Node input names change between versions; set them through a helper that skips missing inputs (`mat()` in the template).
- Containers usually have no GPU: render with Cycles on CPU. A "CUEW initialization failed" warning is normal.
- Run long renders as a tracked background task. Detached processes (`setsid`, `nohup`) die when the container restarts. Check the time limit of background tasks and split work to fit it.
- The render loop skips frames that exist. A stopped render resumes when you run the same command again.

## 3. Scene as code (one file, reproducible)

Copy `templates/scene.py`. Keep this structure:

1. **Arguments:** `--start --end --samples --pct --out --save --mask --region`.
2. **PARAMETERS block** at the top: colors, exposure, sizes, timing. Change the look there, not deep in the code.
3. **Order:** materials → model → lights → camera → render settings → render loop.
4. **Camera = `shot(f)`**, a pure function of the frame number. All motion lives there. Write in the docstring which time in the edit frame 0 is, and keep it in step with the edit's timeline.
5. **Fixed seed** (`use_animated_seed = False`). Every run gives the same noise, so partial re-renders blend in.
6. `--save x.blend` only to inspect in the Blender UI. The `.py` file is the source of truth. Do not commit `.blend` files or raw frames.
7. **Camera traps:**
   - Set `clip_start` low (for example 0.005 m) for close-ups. The default 0.1 m cuts into a near object and shows as a black smear.
   - Build roll (a dutch angle) into the rotation: `to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), roll)`. Do not multiply `matrix_world` after you set the location and rotation. It is stale until the view layer updates, so the camera went to the origin (inside the object).
8. **Ends of procedural geometry** (a swept tube, a spiral, a ribbon): close them and tuck them in. An open center showed the stick through the candy, and a free end read as a geometry error. Turn the last part inward into the rim, cap the start with a dome, and give each cap a solid material. Sphere UVs show the stripe texture as odd bands.

## 4. Look: general rules

- **Shape:** measure from a straight-on reference photo or a spec drawing (for a round object: radius at each height, then lathe). Do not model by eye.
- **Glass:** give it real thickness (Solidify). Clear glass needs something behind it to show it is glass: a light backdrop, a gradient, or soft reflections.
- **Liquids:** transmission + Volume Absorption for color. Without volume absorption, dark liquids render black and no light comes through.
- **Metal:** coated or painted metal is mostly paint: low metallic (about 0.1), medium roughness, clear coat. Full metallic reads as chrome.
- **Reflections:** use large soft area lights or gradient emission planes that only reflections see. Thin strip lights and sharp edges give hard, cheap-looking streaks. Bevel or round sharp edges.
- **Light behind transparent objects:** a strong back light blows transparent parts out to white. Use a light backdrop instead.
- **Floor and backdrop:** use light linking so the studio lights do not change their colors. Then the set colors stay exactly as specified.
- **Caustics:** keep them subtle or off. Strong caustics look fake.
- **Color management:** use the Standard view transform with an exposure offset when exact brand colors matter. AgX and Filmic shift saturated colors (red turns to salmon). Check colors by sampling pixels in a still, not by eye in the node editor.
- **Set colors:** take them from the brand palette. A "mood" color outside the palette looks off-brand.
- **Hands:** a free rigged hand reads as a mannequin, also with a leather material. Prefer a shadow-only hand: set `visible_camera`, `visible_diffuse` and `visible_glossy` to False and keep `visible_shadow` True, then project the shadow with a hard spot onto a matte surface. Polished metal shows no shadow, so do not use it as the screen. If a stock mesh joins another part (a sleeve on a wrist), measure the joint from the mesh and place the part on that center.
- **Skin under pressure:** a Displace modifier with a sphere Blend texture on an empty at the contact point makes a soft dent. Mask it with a vertex group, and keep it 3–6 mm away from seams and hidden geometry (a closed mouth line). If you do not, the hidden faces show through.
- **A mouth that opens:** use a shape key that moves the lips by their distance from the mouth line and keeps the corners closed. Put a dark, curved sheet behind the lips, because the inside of a scanned head is not modeled.
- **Haze, mist and smoke:** a volume on a CPU makes the render several times slower. Do it in comp (animated noise layers) and hide or show the object in 3D at the densest frame.

## 5. Render workflow

1. **Stills first:** 4-6 key frames at `--pct 50 --samples 16`. Tile them with ffmpeg (`hstack`) and look. Send one to the user as a preview.
2. **Compare with the reference** side by side before the full render.
3. **Full render:** about 28 samples, adaptive threshold 0.02, OIDN denoiser, persistent data on. Time 1 frame first, then estimate the total.
4. **Parallel:** split the frame range (`--start/--end`) across machines or extra sessions. Each one encodes its chunk to mp4. Join the chunks with the ffmpeg concat demuxer, then check for jumps at the joins.
5. **Encode:** `ffmpeg -framerate 30 -i f%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p shot.mp4`. Check the frame count with ffprobe.
6. **Commit:** the scripts, the encoded shot, the stills and the mask-derived assets used in comp. Do not commit raw frames.

## 6. Changes after feedback (cheapest first)

1. **Comp only** (text, glow, timing, grade): edit the comp and export again.
2. **Small part of the frame** (a logo, a label, one object): re-render only a box. `--region Obj1,Obj2` projects the objects' bounding boxes to the camera, adds 60 px and renders only that box (Cycles border render). Then `patch.py base.mp4 regions out/` blends the boxes into the old frames with a feathered edge. This is usually 5-10× faster than a full render.
   - Check: the edge ring of the box must match the old frame (mean difference < 3 of 255).
   - Keep `film_transparent` OFF for region renders: it removes the backdrop inside the box.
   - Choose the objects per frame. An object the camera cannot see only makes the box bigger.
   - It works only if nothing else changed: same scene, seed, samples and camera.
3. **Light, material or camera changed:** full re-render. Stills first, then parallel chunks.

## 7. Hero stills animated in comp (minutes, not hours)

Use this when section 1 rule 6 applies. Working example: `projects/lollipop-swirl/blender/stills.py` and `src/ReelV2.tsx`.

1. **Light symmetric around the spin axis**, so a rotated still is physically correct. Use a ring of area lights around the view axis (12 lights) plus a soft disk fill, or a sun right behind the center of the object. A key light from one side makes the highlights turn with the object: that looks false.
2. **Directional light goes in comp, fixed.** A soft white gradient (screen blend, 0.3–0.5 opacity), clipped inside the object, does not turn with the spin. Keep it 5-10 % inside the edge, or it shows as a ghost circle on the background.
3. **Camera:** orthographic, straight on, the object centered. Render on a transparent background (`film_transparent`) as 16-bit RGBA PNG.
4. **Size:** at least the largest size on screen. A spin that zooms to 2500 px needs a 2400 px still or more.
5. **Separate layers** for parts that do not spin (a stick, a handle) and for the backlit version of the object.
6. **Samples:** 128-256 with the OIDN denoiser. In the lollipop Short: front still 2400 px about 9 min, backlit still 1600 px about 3 min, on 4 CPU cores.
7. **In comp:** rotate the still with the spin function; use CSS `perspective` + `rotateY`/`rotateX` for a tilt of 30° or less; use comp motion blur (Remotion `CameraMotionBlur`, 10 samples) for the spin.
8. **Limits:** no real parallax, and no change of the light on the object while it moves. Large orbits, objects with depth (a bottle, a face) and contact with other objects still need frame-by-frame 3D.

## 8. Review by a separate critique agent (required)

Use the CG supervisor role of `video-critique` (plus the anatomy or brand role for people or products), or do it as below. After the full render, start a NEW agent (Agent tool, general-purpose). Give it the reference images, 6 stills (start, middle and end of each camera move) and the checks below. Do not give it your opinion. For each check it answers PASS or FAIL with evidence:

1. Shape and proportions match the reference.
2. Materials read correctly: glass is clear, light passes through liquids, painted metal is not chrome.
3. Brand colors are correct: sample pixel values and compare them with the brand hex values.
4. Reflections are soft and clean. No hard streaks, fireflies or noise.
5. Logos match the official logo and their holes are open (`compare_logo.py` from `logo-write-on`).
6. Nothing is added to a real product that it does not have.
7. Camera motion is smooth. No jumps between chunks.
8. Safe zones for the target platform (vertical 1080 × 1920: keep the hero and text out of the top 220 px, the bottom 420 px and the right 120 px).

Fix every FAIL, then run the critique again.

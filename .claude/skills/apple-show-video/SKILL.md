---
name: apple-show-video
description: Make a keynote-style "product reveal" video (the Apple show / iPhone keynote look) with Remotion, for Instagram Reels, TikTok, or Shorts. Use when the user asks for a launch video, reveal video, promo reel, or keynote-style video of a website, app, or product. Covers the look, a beat-locked timeline, screenshots as the "product", an original soundtrack made with code, rendering in a cloud container, and checks before delivery.
---

# Apple show video (keynote-style reveal in Remotion)

For a logo that writes itself, use the `logo-write-on` skill. For a photoreal 3D product shot, use the `blender-3d-shot` skill.

Working example: `projects/portfolio-reel/` in the video-projects repo (22 s portfolio reel). Templates: `templates/` next to this file. `templates/src/Reel.tsx` holds the example scenes and copy: replace the text, screenshots, and logo for each new project.

## 1. Ask first (one short message)

1. What is the reveal? (site, app, product)
2. Which assets exist? (screens, logo, recordings) If only a site: take screenshots.
3. Music? If none: compose an original track (step 5).
4. Where does the code go? (folder, branch)

## 2. The look (rules)

- Black background. Brand colors only as glows and gradient text.
- One idea per shot. Big, tight type: weight 500-560, letter-spacing about `-0.055em`.
- Text entrance: blur to sharp + small rise + scale 1.04 to 1. Easing `bezier(0.16, 1, 0.3, 1)`. No bounce.
- A light line sweeps and reveals the hero text through a moving mask.
- Silence (about 0.2 s) before the hero moment, then a big hit + short flash. On a brand color, flash only the background (see `video-producer` section 9: brand colors stay pure).
- Hero object (phone) rises from below with `rotateX` 28° to 0° and a colored glow behind it.
- Device frames are generic. Do not copy brand details (no notch shape, no logos, no product names). A small punch-hole dot is enough.

## 3. Format and safe zones

- 1080 × 1920, 30 fps, 15-30 s. Show the main message in the first 2 s.
- Keep important text out of the top 220 px, the bottom 420 px, and the right 120 px (app UI covers them).
- Headline width: max about 960 px. Check long names at the end card.

## 4. Timeline locked to the beat

- 120 BPM. 1 beat = 0.5 s = 15 frames. Put every scene cut on a beat.
- Keep scene starts in one object (`T` in `templates/src/theme.ts`). Keep the same times in `music/compose.py`.
- Proven 22 s structure:

| Time | Shot | Music |
| --- | --- | --- |
| 0-2.5 s | "Introducing." | Low drone |
| 2.5-6 s | Light sweep, name in gradient | Soft hit |
| 6-9 s | One statement, word by word | Pulse + riser, short silence |
| 9-15 s | Hero phone rises, content scrolls | BIG hit, full beat |
| 15-19 s | Desktop screens slide in 3D | Beat continues |
| 19-22 s | End card + call to action | Final chord, fade |

## 5. Music

- Copyright claims mute or block Reels. Use only a track with a clear owner and license.
- From cloud containers, pixabay.com and incompetech.com return 403. opengameart.org works, but check the uploader. A Pixabay-style file name (`name-123456.mp3`) from a different uploader = unclear owner. Do not use it.
- Default: use the `sound-designer` skill (score as code with sampled instruments, SFX on the cues, master to -14 LUFS / -1 dBTP, and `analyze_audio.py` to check sync and loudness). Copy the times from `T` into its `CUES`.
- Quick fallback with no installs: `templates/music/compose.py` (numpy only, synth sounds, about 1 s). Check it with `analyze_audio.py` too.
- Tell the user they can also mute it and add a trending sound in the Instagram app.

## 6. Screenshots as the product

- Build the site, run a preview server, then run `templates/scripts/shoot.cjs` (Playwright).
- Desktop: 1440 × 900 at scale 2. Mobile: 390 × 844 at scale 3. Take one full-page mobile shot for the in-phone scroll.
- Hide floating UI (chat bubbles, toggles, cookie bars) with the `HIDE` selectors.
- Use only content that is on the site. Do not invent claims.

## 7. Setup and render (cloud container)

```sh
mkdir -p projects/<name> && cd projects/<name>   # one folder per video
cp -r ../../.claude/skills/apple-show-video/templates/. .        # package.json, tsconfig, src, music, scripts
npm install remotion @remotion/cli react react-dom && npm i -D typescript @types/react
mkdir -p public/fonts && cp <font>.ttf public/fonts/   # load fonts with @font-face + staticFile
python3 music/compose.py
npx tsc -p .
B=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
npx remotion render src/index.ts Reel out/reel.mp4 --browser-executable=$B --log=error
```

- Remotion cannot download its own browser here. Always pass `--browser-executable` (find the path with `find /opt/pw-browsers -name chrome-headless-shell -type f`).
- 22 s renders in about 70 s.

## 8. Checks before delivery

1. `npx tsc -p .` passes.
2. Render 8-10 stills (`npx remotion still ... --frame=N`) and tile them with ffmpeg `hstack`/`vstack`. Look at the grid.
3. Audio: `analyze_audio.py out/reel.mp4 --hits <hit times> --cues <cut times>` (`sound-designer`). 0 FAIL: hits within 1 frame of the cuts, -14 LUFS, true peak ≤ -1 dBTP.
4. Pull 5 frames from the final MP4 (`select='eq(n\,N)+...',tile=5x1`) and look at them.
5. `ffprobe`: h264, 1080 × 1920, duration as planned, audio stream present.

## 9. Delivery

- Add `out/` and `node_modules/` to the project `.gitignore`. Commit the code, screenshots, font, and `music.wav`.
- Send the MP4 to the user with SendUserFile (`display: render`).
- Report in short lines: scenes, music source and license, checks done, what was not tested (for example, the real Instagram upload), and 1-2 decisions for the user (copy lines, end-card call to action).

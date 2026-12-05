# Open KX reel

22 s keynote-style reveal of https://openkx.ai (English site), 1080 × 1920, 30 fps. Made with the `apple-show-video` skill.

- Screens: `node scripts/shoot.cjs` (live site, Playwright).
- Music: `python3 music/compose.py` (original, numpy synthesis).
- Render English: `npx remotion render src/index.ts Reel out/openkx-reel.mp4 --browser-executable=<chrome-headless-shell>`.
- Render Spanish: same command with `ReelES` and `out/openkx-reel-es.mp4`. Spanish screens: `LANG_SITE=es node scripts/shoot.cjs`.
- Font: Poppins (OFL 1.1). Logo and screens: from openkx.ai.

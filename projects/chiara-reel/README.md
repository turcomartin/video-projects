# chiara-reel

TikTok-style lifestyle edit ("vlog de mi semana") for Chiara Comini (Instagram/TikTok `@chiaracomini._`, YouTube `@itsmechcomini`). Instagram Reel format, 1080 × 1920, 30 fps, 18 s.

## Her style (from 21 recent Shorts, which mirror her reels)

- Selfie-cam talking head, natural light, bright white apartment.
- Neutral clothes (black, grey, white) with pops of pink.
- Small white centered captions. All lowercase, Spanish (Argentina), many "!!!". Often says "fascinada".
- Topics: skincare, food, mate, her mom, her dogs, festivals, freelance creator life.

## How the video uses it

- Full-screen covers of her real Shorts, one per beat (120 BPM), some cut every half beat.
- Transitions: push left/right, swipe up, zoom, one white flash. Slow handheld-style zoom on each clip, a small bump on each beat.
- Text: her own words only (from her post titles). Small white captions like hers. White-box TikTok text for the hook and the end.
- Font: TikTok Sans (OFL, `public/fonts/OFL-TikTok-Sans.txt`).
- Music: original pop beat in C major with a whoosh on each cut, `music/compose.py`. Cut times in `CLIPS` (`src/Reel.tsx`) and `CUTS` (`music/compose.py`) must match.

## Sources

- Covers: `https://i.ytimg.com/vi/<id>/oar2.jpg` (in `public/clips/`) from her public YouTube Shorts. These are her images: get her OK before you post.

## Render

```sh
npm install
python3 music/compose.py
npx remotion render src/index.ts Reel out/chiara-reel.mp4 --browser-executable=$(find /opt/pw-browsers -name chrome-headless-shell -type f | head -1)
```

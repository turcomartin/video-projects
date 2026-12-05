# chiara-reel

Keynote-style creator reel for Chiara Comini (Instagram/TikTok `@chiaracomini._`, YouTube `@itsmechcomini`). Instagram Reel format, 1080 × 1920, 30 fps, 22 s.

## Her style (from 21 recent Shorts, which mirror her reels)

- Selfie-cam talking head, natural light, bright white apartment.
- Neutral clothes (black, grey, white) with pops of pink.
- Small white centered captions. All lowercase, Spanish (Argentina), many "!!!". Often says "fascinada".
- Topics: skincare, food, mate, her mom, her dogs, festivals, freelance creator life.

## How the video uses it

- Copy in Spanish, lowercase, with "!!!".
- Palette: black stage, pink / blush / peach glows and gradient text.
- The phone shows a feed made from her real Short covers. The 3D cards show three real covers with her own captions.
- Music: original track, `music/compose.py` (C major, 120 BPM). No third-party audio.

## Sources

- Covers: `https://i.ytimg.com/vi/<id>/oar2.jpg` from her public YouTube Shorts. These are her images: get her OK before you post.

## Render

```sh
npm install
python3 music/compose.py
npx remotion render src/index.ts Reel out/chiara-reel.mp4 --browser-executable=$(find /opt/pw-browsers -name chrome-headless-shell -type f | head -1)
```

# Portfolio reel (Remotion)

A 22-second Instagram Reel (1080 × 1920, 30 fps) with a keynote-style reveal of the portfolio site.

![Six frames from the reel: intro, name reveal, statement, phone, desktop screens, end card](docs/preview.jpg)

## Commands

```sh
npm install
npm run studio          # preview and edit in the browser
npm run render          # writes out/reel.mp4
python3 music/compose.py   # rebuilds public/music.wav (needs numpy)
node scripts/shoot.cjs     # retakes site screenshots (site must run on localhost:4321)
```

## Files

- `src/theme.ts`: colors, fonts, and the scene timeline (`T`).
- `src/Reel.tsx`: the six scenes.
- `music/compose.py`: original soundtrack, made with code. No third-party audio.
- `public/shots/`: screenshots of the site.

## Timeline

Music is 120 BPM. One beat is 15 frames. Scene cuts are on the beat.

| Time | Scene |
| --- | --- |
| 0–2.5 s | "Introducing." |
| 2.5–6 s | Name reveal with light sweep |
| 6–9 s | "From prototype to production." |
| 9–15 s | Phone rises, site scrolls (big hit at 9 s) |
| 15–19 s | Desktop sections |
| 19–22 s | End card, "Link in bio" |

If you change a scene time in `T`, change the matching time in `music/compose.py`.

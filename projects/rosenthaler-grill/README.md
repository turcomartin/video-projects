# Rosenthaler Grill — 15 s Reel (9:16, German)

Director's card: `DIRECTOR.md` (approved 2026-12-11). Source: rosenthalergrill.com (home + /menu/).

## Method choice
| Method | Shows the IMAGE (red sign at night)? | Ceiling | Time per fix | Risk |
| --- | --- | --- | --- | --- |
| 2D comp in Remotion: site photos + CC0 night-street plate + neon text (chosen) | Yes (neon text over a real night street) | ~7.5–8 | ~2 min | street is not the real Torstraße |
| 3D street + 3D sign (Blender) | Yes | ~7 (CG street reads fake) | hours | high |
| Site screenshots on a phone (site-screens-reel) | No | ~6 | ~2 min | no feeling of food or street |

## Shot list (120 BPM, 1 beat = 15 frames; times in `src/theme.ts` = `CUES` in `sound/soundtrack.py`)
| Shot | Time | Content | Music / SFX | Feeling |
| --- | --- | --- | --- | --- |
| sign | 0–2 s | night street, red neon "Rosenthaler Grill" flickers on, "24h" at 1 s | muffled kick, neon zaps, hit 0.5 s, riser + snare roll | hook |
| doner | 2–4.5 s | real döner photo, punch-in; "Döner Kebab 7,90 €" | DROP + crash 2.0 s | hunger |
| adana | 4.5–6.5 s | plate whips in over defocused street; "16,90 €" | whoosh | |
| pizza | 6.5–8.5 s | pizza zooms out of blur, turns; "ab 7,90 €" | whoosh | |
| fair | 8.5–10 s | "Echter Döner. / Fairer Preis." | brass stabs on 8.5 and 9.0 | the idea |
| reviews | 10–13 s | 2.281 Google-Bewertungen, quote, Mo–So 24h | drum drop 9.5, hit 10.0 | trust |
| welcome | 13–15 s | golden leak, warm street, logo, Willkommen, address | warm pad + e-piano chord, shimmer | warm welcome |

## Build
```sh
python3 scripts/plate.py <hansaplatz_8k.hdr> public/img/street.jpg 64 10 72 1440 2560   # EXP=-1.2
python3 projects/rosenthaler-grill/sound/soundtrack.py          # from repo root, 4 s
npm install && npx remotion render src/index.ts Reel out/reel.mp4 --browser-executable=$(find /opt/pw-browsers -name chrome-headless-shell -type f | head -1)   # ~1.5 min
```

## Assets and licenses
- Photos and logo: rosenthalergrill.com (the restaurant's own).
- Night street: Poly Haven "hansaplatz" HDRI (CC0), Hamburg — stand-in, not the real street.
- Fonts: Lobster, Bebas Neue, Raleway (OFL).
- Music: original, code-made (numpy drums, FluidR3_GM sound bank, MIT).

## Notes
- Home page prices differ from the menu (Adana 14,90 vs 16,90; Prosciutto from 6,90 vs 7,90). The video uses the menu.

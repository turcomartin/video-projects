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
- Music: original, code-made (numpy drums, FluidR3_GM sound bank, MIT). v5: dark minor house (Am7–Am7–Dm7–Em7 chord stabs, rolling bass, rim) after user feedback "music is bit childish" (v4 had a saw-lead melody, brass stabs and a bell arpeggio). v6: "Make it more turkish berlin electro" -> subtle fusion (user's choice): A Hijaz scale, saz-like pluck riff (GM shamisen + nylon guitar, grace-note slides) at 2, 4, 6.5 and 10.5 s, darbuka maqsum pattern (synthesized doum/tek), end Bbmaj7 -> A(add9).

## Notes
- Opening hours: site footer says "Montag bis Sonntag 24 x 7"; the About page says 7:00–3:00. Tripadvisor, MapQuest, Wanderlog and offen.net say 24 h. The video says 24h.
- Home page prices differ from the menu (Adana 14,90 vs 16,90; Prosciutto from 6,90 vs 7,90). The video uses the menu.

## Critique rounds
| Round | Version | Creative dir. | Continuity | Colorist | Brand | Sound | Scroll viewer | Ceiling |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | v1 | 7 | 7 | 6 | 7 | 7 | 7 | 8–8.5 |
| 2 | v2 | 6.5 | – | 7 | – | – | 7 | 8–8.5 |
| 3 | v3 | – | – | – | – | – | 7.5 | 8.5 |

Round 1 fixes done in v2: neon notches, shop signs + police car hidden, sign readable from frame 0, döner black band + night grade, no empty first frames, reviews on the döner photo (brighter), quote/24h on the beats, bigger logo, amber warm end, food backgrounds lifted, stronger sign hit, accents on the food cuts, quieter end drums, less bass.
Not done (open): real Rosenthaler Platz footage (asset), knife/cutting action (asset), count-up on 2.281 (the brief says no counters).

Round 2 fixes done in v3: feathered blur band, brighter food/street behind the claim and the reviews, bigger small text, longer end-card hold, no pink flash at 10 s, light leak off the logo, +12 % saturation on the cutouts, master at -1.5 dBTP (the AAC encode had pushed v2 to -0.92 dBTP).
Not done: one red for tags and logo (colorist wants logo crimson; brand critic accepts site red #F84343 — kept the site red).

Final: `docs/rosenthaler-grill.mp4`.

Round 3 fixes done in v4 (final): line height of "Echter Döner." (umlauts), neon flicker never dims under 75 % and is full by frame 12 (zaps moved to frames 3/6/9), neon 6 % smaller and 20 px left (right UI zone).

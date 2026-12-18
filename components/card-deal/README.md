# card-deal

A Remotion component. N cards fly in from below, one every 4 frames, into a grid. The camera whips to 3 cards (zoom 2.2x), then pulls back. The cards stack into one pile. A line slams in.

It comes from step 7 of `making-of-series` ("8 critics → 1 fix list"). The user: "I loved the step 7".

![Frames 20, 56, 80, 135 of CardDealDemo](docs/contact.png)

Frames 20, 56, 80 and 135 of `CardDealDemo`: the deal, the camera on card 1, the camera on card 7, the pile and the payoff.

## Files

| File | What |
| --- | --- |
| `CardDeal.tsx` | `CardDeal`, plus `Slam` and `ramp` |
| `camera.tsx` | `Key`, `camAt`, `World`: a keyframe camera (centre x, y, zoom). Zoom eases in log space. Blur comes from screen speed. The same frame twice is a hard cut. Reusable alone. |
| `Demo.tsx`, `demo/` | `CardDealDemo`: 1080 x 1920, 30 fps, 150 frames, the 8 critic roles |
| `public/fonts/` | Work Sans (OFL), for the demo |

## Props

| Prop | Default | What |
| --- | --- | --- |
| `cards` | required | `{kicker, title, note?}[]` |
| `focus` | `[0, 6, 3]` | Card indices the camera visits, in order |
| `columns` | `4` | Cards per row |
| `dealEvery` | `4` | Frames between two cards in the deal |
| `whipStart` | `40` | Frame of the first whip |
| `move` / `hold` | `10` / `12` | Frames per whip move / per hold on a card |
| `pullBack` | `12` | Frames to go back to the overview |
| `stackAt` / `stackDur` | `112` / `12` | Frame where the stack starts / its length |
| `zoom` / `overviewZoom` | `2.2` / `0.95` | Zoom on a card / on the grid |
| `payoff` | none | Line that slams in after the stack (React node) |
| `payoffAt` / `payoffTop` | `stackAt + stackDur` / `1060` | Frame and top (px) of the payoff |
| `colors` | step 7 colors | `{ground, card, line, accent, ink, muted}`, any subset |
| `font` | `'Work Sans', system-ui` | Font family. Load the font yourself. |
| `background` | `colors.ground` | Frame background. Use `transparent` over your own scene. |

The last hold is the time left before `stackAt - pullBack`. Keep `whipStart + focus.length * (move + hold) <= stackAt - pullBack + hold`.

## Use in a project

1. Copy `CardDeal.tsx` and `camera.tsx` into `src/`. They import only `react` and `remotion`.
2. Load a font (see the `@font-face` in `Demo.tsx`).
3. Render it in a `<Sequence>` of 150 frames or more:

```tsx
<CardDeal
  cards={roles.map((r, k) => ({ kicker: `critic ${k + 1}`, title: r, note: 'score · ceiling · 5 fixes' }))}
  payoff={<>8 critics → <span style={{ color: '#ff914d' }}>1 fix list</span></>}
/>
```

## Run the demo

```sh
cd components/card-deal && npm install
npx remotion render demo/index.ts CardDealDemo out/card-deal.mp4
```

In a cloud container, add `--browser-executable=$(find /opt/pw-browsers -name chrome-headless-shell -type f | head -1)`.

## Cost

150 frames (5 s) render in 13 s on 4 cores. One still takes about 2 s.

## Limits

- Card size (240 x 320) and grid spacing (280 x 400) are fixed. Long titles wrap; more than 3 lines overflow.
- The source film has a title, a step map and subtitles over this. They are not part of the component.

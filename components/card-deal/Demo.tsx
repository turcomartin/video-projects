import React from 'react';
import { AbsoluteFill, staticFile } from 'remotion';
import { CardDeal } from './CardDeal';

const ROLES = ['Creative director', 'CG supervisor', 'Anatomy and realism', 'Continuity editor', 'Colorist', 'Brand and product', 'Sound designer', 'Scroll-test viewer'];

const fontFace = `
@font-face {
  font-family: 'Work Sans';
  src: url('${staticFile('fonts/WorkSans-Variable.ttf')}') format('truetype');
  font-weight: 100 900;
}`;

/** Step 7 of making-of-series: 8 critic cards, whip to 3, stack into 1 fix list. */
export const Demo: React.FC = () => (
  <AbsoluteFill>
    <style>{fontFace}</style>
    <CardDeal
      cards={ROLES.map((r, k) => ({ kicker: `critic ${k + 1}`, title: r, note: 'score · ceiling · 5 fixes' }))}
      background="radial-gradient(120% 60% at 70% 0%, #0f1630 0%, #05070b 55%)"
      payoff={<>8 critics → <span style={{ color: '#ff914d' }}>1 fix list</span></>}
    />
  </AbsoluteFill>
);

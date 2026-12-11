import { Easing } from 'remotion';

export const FPS = 30;
export const sec = (s: number) => Math.round(s * FPS);
export const TOTAL = sec(50);

// Times in seconds. They must match sound/soundtrack.py (120 BPM, 1 beat = 0.5 s).
export const STEP0 = 3; // step 1 starts
export const STEPLEN = 5;
export const FILM = 43; // the film plays (previz v2, fast)
export const END = 47; // end card
export const stepStart = (i: number) => STEP0 + i * STEPLEN;
// Inside a step: title and map 0 s, You at 0.3 s, Claude and screen at 0.9 s, camera push to 3.2 s, number lands at 3.5 s
export const PART = { you: 0.3, claude: 0.9, push: 3.2, land: 3.5 };

export const C = {
  midnight: '#05070b',
  panel: '#0b0f18',
  line: '#2a3140',
  ink: '#f1f3f5',
  muted: '#a0aab8',
  blue: '#4e70ff', // Claude
  orange: '#ff914d', // You
  pass: '#6be39a',
};

export const FONT = 'Work Sans';
export const MONO = 'ui-monospace, Menlo, monospace';
export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);

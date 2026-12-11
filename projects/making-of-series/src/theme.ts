import { Easing } from 'remotion';

export const FPS = 30;
export const sec = (s: number) => Math.round(s * FPS);
export const TOTAL = sec(90);

// Times in seconds. They must match sound/soundtrack.py (120 BPM, 1 beat = 0.5 s).
export const STEP0 = 4; // step 1 starts
export const STEPLEN = 9;
export const FILM = 76; // the film plays (previz v1, fast)
export const END = 86; // end card
export const stepStart = (i: number) => STEP0 + i * STEPLEN;
// Inside a step: title 0-1.5 s, You at 1.5 s, Claude at 3 s, proof number lands at 6 s
export const PART = { you: 1.5, claude: 3, land: 6 };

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

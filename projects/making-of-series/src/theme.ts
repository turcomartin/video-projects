import { Easing } from 'remotion';

export const FPS = 30;
export const sec = (s: number) => Math.round(s * FPS);
export const TOTAL = sec(90);

// Times in seconds. They must match sound/soundtrack.py (120 BPM, 1 beat = 0.5 s).
export const CH0 = 5; // chapter 1 starts
export const CHLEN = 10;
export const PROOF = 75;
export const END = 85;
export const chStart = (i: number) => CH0 + i * CHLEN;
// Inside a chapter: problem 0-2 s, you + Claude 2-7 s, proof number 7-10 s
export const PART = { you: 2, claude: 3.6, land: 7 };

export const C = {
  black: '#000000',
  midnight: '#05070b',
  panel: '#0b0f18',
  line: '#2a3140',
  ink: '#f1f3f5',
  muted: '#a0aab8',
  blue: '#4e70ff', // Claude
  orange: '#ff914d', // You
};

export const FONT = 'Work Sans';
export const MONO = 'ui-monospace, Menlo, monospace';
export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);

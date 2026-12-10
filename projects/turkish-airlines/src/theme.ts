// One place for every time (seconds). sound/soundtrack.py and globe/src/main.js use the same numbers.
export const FPS = 30;
export const T = { eu: 2, as: 5, af: 8, am: 11, hit: 14, globeEnd: 15, logo: 15.0, line: 16.2, url: 16.9, end: 20 };
export const f = (s: number) => Math.round(s * FPS);
export const TOTAL = f(T.end);
export const RED = '#c90119';
export const INK = '#121a2c';
export const LABELS: [number, number, string][] = [
  [0.2, 1.9, 'FROM ISTANBUL'], [T.eu, T.as, 'EUROPE'], [T.as, T.af, 'ASIA'], [T.af, T.am, 'AFRICA'],
  [T.am, T.hit, 'THE AMERICAS'], [T.hit, T.globeEnd, 'TO THE WORLD'],
];
export const TAGLINE = 'Widen Your World';
export const URL_TEXT = 'turkishairlines.com';

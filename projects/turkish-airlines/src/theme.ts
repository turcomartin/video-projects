// One place for every time (seconds). sound/soundtrack.py and globe/src/main.js use the same numbers.
export const FPS = 30;
export const T = { space: 1.2, eu: 2, as: 4, af: 6, am: 8, hit: 10, globeEnd: 11, logo: 11.0, line: 12.0, url: 12.6, end: 15 };
export const f = (s: number) => Math.round(s * FPS);
export const TOTAL = f(T.end);
export const RED = '#c90119';
export const INK = '#121a2c';
export const SECTION_END = [T.as, T.af, T.am, T.hit];
export const LABELS: [number, number, string][] = [
  [1.55, T.eu, 'FROM ISTANBUL'], [T.eu, T.as, 'EUROPE'], [T.as, T.af, 'ASIA'], [T.af, T.am, 'AFRICA'],
  [T.am, T.hit, 'THE AMERICAS'], [T.hit, T.globeEnd, 'TO THE WORLD'],
];
export const TAGLINE = 'Widen Your World';
export const URL_TEXT = 'turkishairlines.com';

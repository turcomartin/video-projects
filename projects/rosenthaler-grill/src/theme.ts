import { Easing } from 'remotion';

export const FPS = 30;
export const sec = (s: number) => Math.round(s * FPS);
export const TOTAL = sec(15);

// Shot starts, locked to the music (120 BPM, 1 beat = 15 frames). Same times as sound/soundtrack.py CUES.
export const T = {
  sign: 0,
  doner: sec(2),
  adana: sec(4.5),
  pizza: sec(6.5),
  fair: sec(8.5),
  reviews: sec(10),
  welcome: sec(13),
};

export const C = {
  red: '#F84343', // site brand red
  deep: '#9e0909',
  neon: '#ff2d2d',
  cream: '#FCF2F0',
  ink: '#f4f1ee',
  gold: '#ffb347',
};

export const F = { script: 'Lobster', bold: 'Bebas Neue', text: 'Raleway' };
export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);

// Grades (one place). gritty = hook + food, warm = welcome.
export const GRADE = {
  street: 'brightness(0.78) contrast(1.22) saturate(0.72)',
  food: 'brightness(0.96) contrast(1.16) saturate(0.95)',
  warm: 'brightness(1.0) contrast(1.05) saturate(1.15) sepia(0.28)',
};

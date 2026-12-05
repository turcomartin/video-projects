import { Easing } from 'remotion';

export const FPS = 30;
export const sec = (s: number) => Math.round(s * FPS);
export const TOTAL = sec(22);

// Scene starts, locked to the music (120 BPM, 1 beat = 15 frames)
export const T = {
  intro: 0,
  name: sec(2.5),
  statement: sec(6),
  phone: sec(9),
  desktop: sec(15),
  end: sec(19),
};

export const C = {
  black: '#000000',
  midnight: '#0b0809',
  ink: '#fbf5f1',
  muted: '#c9b8b0',
  pink: '#ff8fb8',
  blush: '#f7c6d4',
  peach: '#ffb38a',
};

export const FONT = 'Work Sans';
export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);

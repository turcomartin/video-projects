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
  midnight: '#0b101c',
  ink: '#f4f4f6',
  muted: '#a3a6b8',
  violet: '#6d5cff', // Open KX brand purple (site gradient text)
  lilac: '#bda8ff', // logo asterisk
  cyan: '#34cfe0', // accent used in the site's app screens
  green: '#4ade80',
};

export const FONT = 'Poppins';
export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);

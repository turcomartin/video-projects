import { Easing } from 'remotion';

export const FPS = 30;
export const sec = (s: number) => Math.round(s * FPS);
export const TOTAL = sec(22);

// Scene starts, locked to the music (120 BPM, 1 beat = 15 frames)
export const T = {
  intro: 0,
  name: sec(2.5),
  statement: sec(6),
  bottle: sec(9), // 3D clip starts (300 frames)
  crane: sec(15), // camera moves up to the cap (inside the 3D clip)
  capTop: sec(16.5), // straight above the cap: halo + glint + "ting"
  end: sec(19),
};

export const C = {
  black: '#000000',
  ink: '#f4f4f2',
  muted: '#a7a3a0',
  red: '#f40009',
  redHi: '#ff5a4a',
  amber: '#ff9a55',
};

export const FONT = 'Work Sans';
export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);

import { Easing } from 'remotion';

export const FPS = 30;
export const sec = (s: number) => Math.round(s * FPS);
export const TOTAL = sec(18);

export const C = {
  white: '#ffffff',
  ink: '#161213',
  pink: '#ff5c8a',
  blush: '#ffd3df',
};

export const FONT = 'TikTok Sans';
export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);

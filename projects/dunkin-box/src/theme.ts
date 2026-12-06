import { Easing } from 'remotion';

export const FPS = 30;
export const sec = (s: number) => Math.round(s * FPS);
export const TOTAL = sec(19);

// Scene starts, locked to the music (120 BPM, 1 beat = 15 frames).
// The box shot (0-4.5 s) is a 3D render: blender/scene.py frame 0 = 0.0 s.
export const SPIN = 45; // one donut turn = 1.5 s = 3 beats
export const T = {
  box: 0, // box drops in (lands 1.0 s), lid opens 1.5-2.5 s
  spins: sec(4.5), // 6 donuts, one turn each
  end: sec(4.5) + 6 * SPIN, // 13.5 s: logo + donut row
};

// Donut order = box slots = spin renders (blender/scene.py DONUTS)
export const DONUTS = [
  'Strawberry Frosted',
  'Chocolate Frosted',
  'Glazed',
  'Boston Kreme',
  'Vanilla Frosted',
  'Chocolate Sprinkles',
];

export const C = {
  orange: '#ef6a00', // logo orange (official SVG)
  pink: '#c63663', // logo pink (official SVG)
  cream: '#fff6ee',
  dark: '#160b06',
  white: '#ffffff',
};

export const FONT = 'Work Sans';
export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);

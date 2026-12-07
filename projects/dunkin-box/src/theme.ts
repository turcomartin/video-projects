import { Easing } from 'remotion';

export const FPS = 30;
export const sec = (s: number) => Math.round(s * FPS);
export const TOTAL = sec(22.5);

// Scene starts, locked to the music (120 BPM, 1 beat = 15 frames).
// The box shot (0-4.5 s) is a 3D render: blender/scene.py frame 0 = 0.0 s.
export const SPIN = 60; // one donut turn = 2 s = 4 beats
export const T = {
  box: 0, // lights come up on the box 0-1.2 s, lid opens 1.8-3.2 s, crane into the box until 5 s
  spins: sec(5), // 6 donuts, one turn each, each with its own camera move and transition
  end: sec(5) + 6 * SPIN, // 17 s: logo on top, open box + text below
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

// End card text (right of the open box). Variant of the brand slogan "America Runs on Dunkin'".
export const END_TEXT = "The world runs on Dunkin\u2019";

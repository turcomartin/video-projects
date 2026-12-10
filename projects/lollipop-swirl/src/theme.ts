export const FPS = 30;
export const sec = (s: number) => Math.round(s * FPS);
export const TOTAL = sec(8);

// Shot starts. Same times in sound/soundtrack.py (CUES) and blender/scene.py (CUT).
export const T = {
  spin: 0,        // pop-in hook, then the hypnotic spin
  sky: sec(6),    // the bright pop: cut to the lollipop against the sky
};

// Grade per shot, in one place: a change is one line.
export const GRADE = {
  spin: 'saturate(1.0) contrast(1.0) brightness(1.0)',
  sky: 'saturate(1.25) contrast(1.08) brightness(0.97)',   // match the spin shot's punch
};

// Where the sun sits in the sky shot (fraction of the frame), measured from the frames, for the bloom.
export const SUN_A = { x: 0.62, y: 0.35 };
export const SUN_B = { x: 0.63, y: 0.35 };
export const SUN_FINAL = { x: 0.645, y: 0.31 };   // sky A at full quality

// Comp camera moves (measured candy centres, fraction of the frame).
export const ZOOM = {
  spin: { from: 135, to: 179, scale: 1.6, rot: 6, x: 0.5, y: 0.45 },   // 4.5-6 s: only colour at the cut
  sky: { push: 1.14, punch: 1.06, x: 0.5, y: 0.435 },
};

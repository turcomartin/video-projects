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
  sky: 'saturate(1.0) contrast(1.0) brightness(1.0)',
};

// Where the sun sits in the sky shot (fraction of the frame), measured from the frames, for the bloom.
export const SUN_A = { x: 0.62, y: 0.35 };
export const SUN_B = { x: 0.63, y: 0.35 };

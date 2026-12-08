export const FPS = 30;
export const sec = (s: number) => Math.round(s * FPS);
export const TOTAL = sec(25);

// Shot starts in the edit. Keep in step with SHOTS in 3d/scene.py and the cues in music/compose.py.
// 120 BPM grid: 1 beat = 0.5 s = 15 frames.
export const T = {
  vault: 0,
  glove: sec(3),
  heist: sec(6.5),
  uncap: sec(9.5),
  twist: sec(12),
  lips: sec(16),
  evidence: sec(20.5),
  endcard: sec(22.5),
  end: TOTAL,
};
export const ALARM = sec(8.7);       // the lipstick leaves the pedestal (heist local frame 66)

export const C = {
  black: '#070102',
  rouge: '#9E0E1C',
  wine: '#2A0308',
  gold: '#D6A15C',
  ivory: '#F3E6DA',
};

// One place for the grade of each segment (CSS filter). Small changes only, see video-producer section 7.
export const GRADE: Record<string, string> = {
  vault: 'contrast(1.06) saturate(1.0)',
  glove: 'contrast(1.06)',
  heist: 'contrast(1.06)',
  uncap: 'contrast(1.05)',
  twist: 'contrast(1.05)',
  lips: 'contrast(1.04)',
  evidence: 'contrast(1.06)',
};

// End card copy
export const BRAND = 'VOLEURS';
export const SHADE = 'Rouge Voleuse';
export const TAGLINE = 'Steal the night.';
export const TIMESTAMP = '02:47 — PARIS';

import React from 'react';
import { Easing, useCurrentFrame, useVideoConfig } from 'remotion';

/** Ease used by the camera between keyframes. */
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);

/**
 * One camera keyframe in world coordinates: frame, centre x, centre y, zoom.
 * Put two keys on the same frame to make a hard cut.
 */
export type Key = { f: number; x: number; y: number; z: number };

/** Camera at frame f. Position eases; zoom eases in log space, so a push feels even. */
export const camAt = (f: number, keys: Key[]): Key => {
  if (f <= keys[0].f) return keys[0];
  for (let i = keys.length - 1; i >= 0; i--) {
    if (f >= keys[i].f) {
      const a = keys[i], b = keys[i + 1];
      if (!b || b.f === a.f) return a;
      const t = easeInOut(Math.min(1, (f - a.f) / (b.f - a.f)));
      const z = Math.exp(Math.log(a.z) + (Math.log(b.z) - Math.log(a.z)) * t);
      return { f, x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t, z };
    }
  }
  return keys[0];
};

/**
 * A world of w x h px, seen through the camera `keys`.
 * Motion blur comes from screen-space speed. There is no blur on a hard cut.
 */
export const World: React.FC<{ keys: Key[]; w: number; h: number; children: React.ReactNode; style?: React.CSSProperties }> = ({
  keys, w, h, children, style,
}) => {
  const f = useCurrentFrame();
  const { width: W, height: H } = useVideoConfig();
  const c = camAt(f, keys), p = camAt(f - 1, keys);
  const cut = keys.some((k, i) => i > 0 && k.f === keys[i - 1].f && k.f === f);
  const speed = cut ? 0 : Math.hypot((c.x - p.x) * c.z, (c.y - p.y) * c.z) + Math.abs(Math.log(c.z / p.z)) * 900;
  return (
    <div style={{
      position: 'absolute', left: 0, top: 0, width: w, height: h, transformOrigin: '0 0',
      transform: `translate(${W / 2 - c.x * c.z}px, ${H / 2 - c.y * c.z}px) scale(${c.z})`,
      filter: `blur(${Math.min(10, speed / 14) / c.z}px)`, ...style,
    }}>{children}</div>
  );
};

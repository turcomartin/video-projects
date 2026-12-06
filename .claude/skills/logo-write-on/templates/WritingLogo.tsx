// Logo writes itself: outlines draw behind a glowing pen tip, then the fill wipes in.
// Needs logoPath.ts from scripts/logo_to_paths.py. Use the exported strings as they are.
import React from 'react';
import { Easing, interpolate, useCurrentFrame } from 'remotion';
import { LOGO_FILL_RULE, LOGO_PATHS, LOGO_TRANSFORM, LOGO_VIEWBOX, LOGO_X, LOGO_X1 } from './logoPath';

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
const inOut = Easing.bezier(0.45, 0, 0.55, 1);

export const WritingLogo: React.FC<{
  width: number;
  ink?: string;    // logo color: use the brand color from the reference
  glow?: string;   // pen glow color
  start?: number;  // local frame the pen starts
  travel?: number; // frames for the pen to cross the logo (about 1.5 s)
}> = ({ width, ink = '#ffffff', glow = '#f40009', start = 4, travel = 46 }) => {
  const f = useCurrentFrame();
  const [, , vw, vh] = LOGO_VIEWBOX.split(' ').map(Number);
  const height = (width * vh) / vw;
  const W0 = start, W1 = start + travel;
  const pen = interpolate(f, [W0, W1], [-0.03, 1.03], { ...clamp, easing: inOut });
  const fillEdge = interpolate(f, [W0 + 8, W1 + 10], [-5, 110], { ...clamp, easing: inOut });
  const strokeFade = interpolate(f, [W1 - 4, W1 + 12], [1, 0], clamp);
  const tip = interpolate(f, [W0, W0 + 4, W1 - 2, W1 + 6], [0, 1, 1, 0], clamp);
  const mask = `linear-gradient(90deg, #000 ${fillEdge - 10}%, transparent ${fillEdge}%)`;
  return (
    <div style={{ position: 'relative', width, height }}>
      {/* FILL: ONE path, source fill rule. Never one <path> per contour: that fills the counters. */}
      <svg viewBox={LOGO_VIEWBOX} style={{ position: 'absolute', inset: 0, width, height, WebkitMaskImage: mask, maskImage: mask }}>
        <g transform={LOGO_TRANSFORM}>
          <path d={LOGO_PATHS.join(' ')} fillRule={LOGO_FILL_RULE} fill={ink} />
        </g>
      </svg>
      {/* OUTLINES: each contour draws while the pen crosses it (left edge -> right edge),
          so a long swash does not finish before the pen gets there. */}
      <svg viewBox={LOGO_VIEWBOX} style={{ position: 'absolute', inset: 0, width, height, opacity: strokeFade, overflow: 'visible' }}>
        <g transform={LOGO_TRANSFORM}>
          {LOGO_PATHS.map((d, i) => {
            const s = W0 + (W1 - W0) * (LOGO_X[i] / vw);
            const e = Math.max(W0 + (W1 - W0) * (LOGO_X1[i] / vw), s + 4);
            const p = interpolate(f, [s, e], [0, 1], clamp);
            return (
              <path key={i} d={d} fill="none" stroke={ink} strokeWidth={vw / 420} strokeLinecap="round" strokeLinejoin="round"
                pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p}
                style={{ filter: `drop-shadow(0 0 10px ${glow})` }} />
            );
          })}
        </g>
      </svg>
      {/* PEN TIP */}
      <div style={{
        position: 'absolute', left: pen * width - 40, top: height * 0.45 - 40, width: 80, height: 80, borderRadius: 40,
        background: `radial-gradient(circle, #fff 0%, ${glow} 25%, transparent 70%)`, opacity: tip, filter: 'blur(2px)',
      }} />
    </div>
  );
};

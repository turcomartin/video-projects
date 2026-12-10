// v2: hero stills animated in the edit. The candy is a flat disc that faces the camera, and the 3D light is
// symmetric around the spin axis, so a 2D rotation of one high-quality still is a correct spin.
import React from 'react';
import { CameraMotionBlur } from '@remotion/motion-blur';
import { AbsoluteFill, Audio, Easing, Img, Sequence, interpolate, random, staticFile, useCurrentFrame } from 'remotion';
import { FPS, T, TOTAL } from './theme';

const W = 1080, H = 1920;
const CLAMP = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;

// Candy geometry from blender/stills.py: the still is 2 * FRAME_R wide, the disc is 2 * DISC_R.
const DISC_IN_STILL = 1 / 1.04;          // disc diameter / still width
const STICK_PER_STILL = 150 / 88.8;      // stick length / candy still width (mm / mm)
const STICK_W_PER_STILL = 6.0 / 88.8;    // visible stick width / candy still width

export const V2 = {
  center: { x: 540, y: 860 },
  restDisc: 486,         // disc diameter after the pop-in (45 % of the width)
  midDisc: 1250,         // at 4.5 s
  endDisc: 2500,         // at 6.0 s: covers the frame corners -> only colour
  zoomFrom: 135,
  sky: { cx: 540, cy: 800, disc: 610, push: 1.13, punch: 1.06 },
};

// ---------------------------------------------------------------- timing functions (pure, frame -> value)
export const spinTurns = (f: number): number => {
  const t = f / FPS;
  if (t <= 1) return 0.9 * (1 - Math.pow(1 - t, 3));
  if (t <= 6) { const x = t - 1; return 0.9 + 0.25 * x + 0.5 * (1.3 - 0.25) / 5 * x * x; }
  return spinTurns(6 * FPS) + 0.3 * (t - 6);
};

const popScale = (f: number) =>
  interpolate(f, [0, 4, 7, 10], [0.3, 1.2, 0.95, 1.0], { ...CLAMP, easing: Easing.out(Easing.quad) });

const discAt = (f: number) => {
  if (f < V2.zoomFrom)
    return interpolate(f, [10, V2.zoomFrom], [V2.restDisc, V2.midDisc], { ...CLAMP, easing: Easing.inOut(Easing.sin) });
  return interpolate(f, [V2.zoomFrom, 179], [V2.midDisc, V2.endDisc], { ...CLAMP, easing: Easing.in(Easing.cubic) });
};

// ---------------------------------------------------------------- layers
const Sky: React.FC<{ deep?: boolean }> = ({ deep }) => (
  <AbsoluteFill
    style={{
      background: deep
        ? 'linear-gradient(180deg, #0a3fd0 0%, #1d6cf0 45%, #5aaeff 100%)'
        : 'linear-gradient(180deg, #0d4ed8 0%, #2a7ff2 55%, #69b5ff 100%)',
    }}
  />
);

// The candy and its stick. `src` spins; the stick and the sheen do not.
const Lollipop: React.FC<{ src: string; disc: number; turns: number; sheen: number; stickTone?: string }> = ({
  src, disc, turns, sheen, stickTone,
}) => {
  const still = disc / DISC_IN_STILL;
  return (
    <div style={{ position: 'absolute', left: -still / 2, top: -still / 2, width: still, height: still }}>
      <Img
        src={staticFile('stills/stick.png')}
        style={{
          position: 'absolute', left: still / 2 - (still * STICK_W_PER_STILL) / 2, top: still / 2,
          width: still * STICK_W_PER_STILL, height: still * STICK_PER_STILL, filter: stickTone,
        }}
      />
      <Img
        src={staticFile(src)}
        style={{ position: 'absolute', inset: 0, width: still, height: still, transform: `rotate(${-360 * turns}deg)` }}
      />
      {/* fixed soft key-light sheen, clipped to the disc: the light stays still while the candy turns */}
      <div
        style={{
          position: 'absolute', inset: still * (1 - DISC_IN_STILL * 0.9) / 2, borderRadius: '50%', mixBlendMode: 'screen',
          opacity: sheen,
          background: 'radial-gradient(circle at 32% 26%, rgba(255,255,255,0.5) 0%, rgba(255,255,255,0.1) 28%, rgba(255,255,255,0) 46%)',
        }}
      />
    </div>
  );
};

// Pop-in burst: a rainbow ring that grows and fades (frames 2-14).
const Burst: React.FC<{ x: number; y: number }> = ({ x, y }) => {
  const f = useCurrentFrame();
  const u = interpolate(f, [2, 14], [0, 1], CLAMP);
  if (u <= 0 || u >= 1) return null;
  const d = interpolate(u, [0, 1], [V2.restDisc * 0.9, V2.restDisc * 2.1], { easing: Easing.out(Easing.cubic) });
  const ring = interpolate(u, [0, 1], [40, 4]);
  const pct = (ring / (d / 2)) * 100;   // ring thickness in % of the radius
  return (
    <div
      style={{
        position: 'absolute', left: x - d / 2, top: y - d / 2, width: d, height: d, borderRadius: '50%',
        opacity: 1 - u, mixBlendMode: 'screen',
        background: 'conic-gradient(#ff1f3d, #ff8a00, #ffd400, #2bd14b, #1e8bff, #8a3dff, #ff4fb8, #ff1f3d)',
        WebkitMaskImage: `radial-gradient(closest-side, transparent ${100 - pct}%, #000 ${100 - pct / 2}%, transparent 100%)`,
      }}
    />
  );
};

const SpinShot: React.FC = () => {
  const f = useCurrentFrame();
  const disc = discAt(f) * popScale(f);
  const o = interpolate(f, [0, 174], [0, 1], { ...CLAMP, easing: Easing.inOut(Easing.sin) });
  const rotY = interpolate(o, [0, 1], [35, 0]);         // the orbit: from 35 deg to face-on
  const rotX = interpolate(o, [0, 1], [-8, 0]);         // camera a little above at the start
  const dutch = interpolate(o, [0, 1], [-8, 0]);
  const zoomU = interpolate(f, [V2.zoomFrom, 179], [0, 1], { ...CLAMP, easing: Easing.in(Easing.cubic) });
  const cx = V2.center.x, cy = interpolate(zoomU, [0, 1], [V2.center.y, H / 2]);
  return (
    <AbsoluteFill style={{ perspective: 1800, overflow: 'hidden' }}>
      <Burst x={cx} y={cy} />
      <div
        style={{
          position: 'absolute', left: cx, top: cy, transformStyle: 'preserve-3d',
          transform: `rotateZ(${dutch}deg) rotateY(${rotY}deg) rotateX(${rotX}deg)`,
        }}
      >
        <Lollipop src="stills/front.png" disc={disc} turns={spinTurns(f)} sheen={0.55} />
      </div>
    </AbsoluteFill>
  );
};

const SkyShot: React.FC = () => {
  const g = useCurrentFrame();                    // local frame: 0 = the cut
  const f = g + T.sky;
  const s = V2.sky;
  const punch = interpolate(g, [0, 4], [s.punch, 1], { ...CLAMP, easing: Easing.out(Easing.cubic) });
  const push = interpolate(g, [0, TOTAL - T.sky], [1, s.push], { ...CLAMP, easing: Easing.inOut(Easing.sin) });
  const k = punch * push;
  const disc = s.disc * k;
  const breathe = 1 + 0.04 * Math.sin(g / 9);
  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <Sky deep />
      {/* the sun right behind the candy centre: a corona around the rim */}
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at ${s.cx}px ${s.cy}px, #fffdf4 0px, #fff3d6 ${disc * 0.5}px, rgba(255,226,160,0.85) ${disc * 0.58 * breathe}px, rgba(255,205,130,0.35) ${disc * 0.85 * breathe}px, rgba(255,190,120,0.10) ${disc * 1.5}px, rgba(255,190,120,0) ${disc * 2.4}px)`,
        }}
      />
      <div style={{ position: 'absolute', left: s.cx, top: s.cy, transform: 'rotateX(6deg)' }}>
        {/* transmitted glow: a blurred, saturated copy of the candy, screened */}
        <div style={{ position: 'absolute', left: 0, top: 0, filter: 'blur(26px) saturate(1.7) brightness(1.25)', opacity: 0.55, mixBlendMode: 'screen' }}>
          <Lollipop src="stills/back.png" disc={disc * 1.02} turns={spinTurns(f)} sheen={0} stickTone="opacity(0)" />
        </div>
        {/* warm light wrap around the rim */}
        <div style={{ position: 'absolute', left: 0, top: 0, filter: 'drop-shadow(0 0 18px rgba(255,214,140,0.95)) drop-shadow(0 0 50px rgba(255,190,110,0.6))' }}>
          <Lollipop src="stills/back.png" disc={disc} turns={spinTurns(f)} sheen={0.12} stickTone="brightness(0.62) sepia(0.2)" />
        </div>
      </div>
    </AbsoluteFill>
  );
};

// Warm 2-frame flash on the pop (not a white-out).
const Flash: React.FC = () => {
  const g = useCurrentFrame();
  const o = interpolate(g, [0, 1, 3], [0.65, 0.3, 0], CLAMP);
  return <AbsoluteFill style={{ background: '#ffe2b0', opacity: o, mixBlendMode: 'screen' }} />;
};

const Vignette: React.FC = () => (
  <AbsoluteFill
    style={{ background: 'radial-gradient(ellipse farthest-corner at 50% 45%, rgba(0,10,40,0) 0%, rgba(0,10,40,0.04) 50%, rgba(0,10,40,0.12) 78%, rgba(0,10,40,0.24) 100%)' }}
  />
);

const Grain: React.FC = () => {
  const f = useCurrentFrame();
  const seed = Math.floor(random(`g${f}`) * 1000);
  return (
    <AbsoluteFill style={{ opacity: 0.06, mixBlendMode: 'overlay' }}>
      <svg width="100%" height="100%">
        <filter id={`n${f}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={seed} />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#n${f})`} />
      </svg>
    </AbsoluteFill>
  );
};

export const ReelV2: React.FC<{ blur: number }> = ({ blur }) => (
  <AbsoluteFill style={{ background: '#1d6cf0', width: W, height: H }}>
    <Sequence from={T.spin} durationInFrames={T.sky - T.spin}>
      <Sky />{/* outside the motion blur: the sky does not move, and stacked samples made bands */}
      {blur > 1 ? (
        <CameraMotionBlur samples={blur} shutterAngle={180}>
          <SpinShot />
        </CameraMotionBlur>
      ) : (
        <SpinShot />
      )}
    </Sequence>
    <Sequence from={T.sky} durationInFrames={TOTAL - T.sky}>
      <SkyShot />
      <Flash />
    </Sequence>
    <Vignette />
    <Grain />
    <Audio src={staticFile('music.wav')} />
  </AbsoluteFill>
);

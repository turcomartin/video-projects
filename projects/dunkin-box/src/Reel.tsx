import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { C, DONUTS, FONT, SPIN, T, TOTAL, easeInOut, easeOut, sec } from './theme';
import { Glow } from './ui';
import { EndAlt } from './EndAlts';

/** End card in the reel: one of the alternatives in src/EndAlts.tsx (v1..v6). */
export const END_VERSION = 6;

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
const LOGO = staticFile('logo-source.svg');
const LOGO_ASPECT = 352.85 / 68.356;

const fontFace = `
@font-face {
  font-family: 'Work Sans';
  src: url('${staticFile('fonts/WorkSans-Variable.ttf')}') format('truetype');
  font-weight: 100 900;
}`;

/** The official logo in one flat color (white), same shapes: CSS mask of the source SVG. */
const FlatLogo: React.FC<{ width: number; color: string; style?: React.CSSProperties }> = ({ width, color, style }) => (
  <div
    style={{
      width,
      height: width / LOGO_ASPECT,
      backgroundColor: color,
      WebkitMaskImage: `url(${LOGO})`,
      maskImage: `url(${LOGO})`,
      WebkitMaskSize: '100% 100%',
      maskSize: '100% 100%',
      WebkitMaskRepeat: 'no-repeat',
      maskRepeat: 'no-repeat',
      flexShrink: 0,
      ...style,
    }}
  />
);

/* 0 - 4.5 s: the box drops in and opens (3D render, transparent, shadow included) */
const BoxShot: React.FC = () => {
  const f = useCurrentFrame();
  const open = interpolate(f, [sec(1.6), sec(2.4)], [0, 1], { ...clamp, easing: easeOut });
  const fadeIn = interpolate(f, [0, 10], [0, 1], clamp);
  const flash = interpolate(f, [sec(2.0), sec(2.07), sec(2.5)], [0, 0.22, 0], clamp);
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 38%, #3a1a0c 0%, ${C.dark} 62%)` }}>
      <Glow color={C.orange} size={1300} y="40%" opacity={0.25 + 0.35 * open} />
      <Glow color={C.pink} size={900} x="62%" y="30%" opacity={0.3 * open} />
      <AbsoluteFill style={{ opacity: fadeIn }}>
        <OffthreadVideo src={staticFile('box.webm')} transparent muted />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 45%, #ffd9a8 0%, transparent 60%)', opacity: flash, mixBlendMode: 'screen' }} />
    </AbsoluteFill>
  );
};

/* Rows of the logo, scrolling in opposite directions, behind each donut */
const LogoWall: React.FC<{ color: string }> = ({ color }) => {
  const f = useCurrentFrame();
  const w = 520;
  const rows = 11;
  return (
    <AbsoluteFill style={{ justifyContent: 'center', transform: 'rotate(-12deg) scale(1.35)' }}>
      {Array.from({ length: rows }, (_, r) => {
        const dir = r % 2 ? 1 : -1;
        const x = ((f * 4 * dir + r * 170) % (w + 80)) - (w + 80);
        return (
          <div key={r} style={{ display: 'flex', gap: 80, transform: `translateX(${x}px)`, marginBottom: 70 }}>
            {Array.from({ length: 5 }, (_, k) => (
              <FlatLogo key={k} width={w} color={color} />
            ))}
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

/* 4.5 - 13.5 s: each donut does one 360 turn in front of the logo */
const Spin: React.FC<{ i: number }> = ({ i }) => {
  const f = useCurrentFrame();
  const bg = i % 2 ? C.pink : C.orange;
  const punch = interpolate(f, [0, 8], [1.08, 1], { ...clamp, easing: easeOut });
  const label = interpolate(f, [3, 15], [0, 1], { ...clamp, easing: easeOut });
  return (
    <AbsoluteFill style={{ background: bg }}>
      <AbsoluteFill style={{ opacity: 0.13 }}>
        <LogoWall color={C.white} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: 'radial-gradient(circle at 50% 44%, rgba(255,255,255,0.28) 0%, transparent 45%)' }} />
      <div
        style={{
          position: 'absolute',
          left: 540 - 650,
          top: 840 - 650,
          width: 1300,
          height: 1300,
          transform: `scale(${punch})`,
        }}
      >
        <OffthreadVideo src={staticFile(`spin/donut${i}.webm`)} transparent muted style={{ width: 1300, height: 1300 }} />
      </div>
      <div
        style={{
          position: 'absolute',
          top: 1290,
          width: '100%',
          textAlign: 'center',
          fontFamily: FONT,
          color: C.white,
          opacity: label,
          transform: `translateY(${(1 - label) * 24}px)`,
          filter: `blur(${(1 - label) * 8}px)`,
        }}
      >
        <div style={{ fontSize: 30, fontWeight: 600, letterSpacing: '0.24em', opacity: 0.8 }}>
          0{i + 1} / 06
        </div>
        <div style={{ fontSize: 84, fontWeight: 700, letterSpacing: '-0.035em', marginTop: 10 }}>{DONUTS[i]}</div>
      </div>
    </AbsoluteFill>
  );
};

/* 13.5 - 19 s: logo grows big, the 6 donuts line up below */
const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = interpolate(f, [0, 22], [0, 1], { ...clamp, easing: easeOut });
  const grow = interpolate(f, [0, sec(4)], [0.62, 1], { ...clamp, easing: easeInOut });
  const flash = interpolate(f, [0, 2, 14], [0.7, 0.7, 0], clamp);
  const W = 860;
  return (
    <AbsoluteFill style={{ background: C.cream }}>
      <Glow color={C.orange} size={1100} y="40%" opacity={0.18} />
      <Glow color={C.pink} size={700} x="72%" y="37%" opacity={0.14} />
      <div
        style={{
          position: 'absolute',
          left: 540 - W / 2,
          top: 720 - W / LOGO_ASPECT / 2,
          opacity: p,
          filter: `blur(${(1 - p) * 20}px)`,
          transform: `scale(${grow})`,
        }}
      >
        <Img src={LOGO} style={{ width: W, height: W / LOGO_ASPECT, display: 'block' }} />
      </div>
      {DONUTS.map((name, i) => {
        // 3D stills: each donut on a table, 3/4 view, own soft shadow (blender/scene.py --shot rest)
        const s = spring({ frame: f - 18 - i * 5, fps, config: { damping: 15, mass: 0.6 } });
        const size = 310; // png is 900 px; the donut is about 170 px wide here
        const cx = 140 + i * 160;
        return (
          <Img
            key={name}
            src={staticFile(`spin/rest${i}.png`)}
            style={{
              position: 'absolute',
              left: cx - size / 2,
              top: 1040 - size / 2,
              width: size,
              height: size,
              opacity: Math.min(1, s * 1.5),
              transform: `translateY(${(1 - s) * -220}px) scale(${0.85 + 0.15 * s})`,
              // keep the donut and its contact shadow, fade the edges of the shadow-catcher floor
              WebkitMaskImage: 'radial-gradient(ellipse 48% 34% at 50% 52%, #000 72%, transparent 100%)',
              maskImage: 'radial-gradient(ellipse 48% 34% at 50% 52%, #000 72%, transparent 100%)',
            }}
          />
        );
      })}
      <AbsoluteFill style={{ background: C.white, opacity: flash }} />
    </AbsoluteFill>
  );
};

export const Reel: React.FC = () => {
  const f = useCurrentFrame();
  const fadeOut = interpolate(f, [TOTAL - 12, TOTAL], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ background: C.dark, opacity: fadeOut }}>
      <style>{fontFace}</style>
      <Sequence from={T.box} durationInFrames={T.spins - T.box}>
        <BoxShot />
      </Sequence>
      {DONUTS.map((_, i) => (
        <Sequence key={i} from={T.spins + i * SPIN} durationInFrames={SPIN}>
          <Spin i={i} />
        </Sequence>
      ))}
      <Sequence from={T.end}>
        <EndAlt v={END_VERSION} />
      </Sequence>
      <Audio src={staticFile('music.wav')} />
    </AbsoluteFill>
  );
};

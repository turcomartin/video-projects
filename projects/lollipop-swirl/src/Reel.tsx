import React from 'react';
import { AbsoluteFill, Audio, OffthreadVideo, Sequence, interpolate, random, staticFile, useCurrentFrame } from 'remotion';
import { Easing } from 'remotion';
import { GRADE, T, TOTAL, ZOOM } from './theme';

export type ReelProps = { spin: string; sky: string; sun: { x: number; y: number } };

const SpinZoom: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const f = useCurrentFrame();
  const z = ZOOM.spin;
  const u = interpolate(f, [z.from, z.to], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.cubic) });
  return (
    <AbsoluteFill style={{ transform: `scale(${1 + (z.scale - 1) * u}) rotate(${z.rot * u}deg)`, transformOrigin: `${z.x * 100}% ${z.y * 100}%` }}>
      {children}
    </AbsoluteFill>
  );
};

const SkyMove: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const f = useCurrentFrame();   // local frame: 0 = the cut
  const z = ZOOM.sky;
  const punch = interpolate(f, [0, 4], [z.punch, 1], { extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
  const push = interpolate(f, [0, TOTAL - T.sky], [1, z.push], { easing: Easing.inOut(Easing.sin) });
  return (
    <AbsoluteFill style={{ transform: `scale(${punch * push})`, transformOrigin: `${z.x * 100}% ${z.y * 100}%` }}>
      {children}
    </AbsoluteFill>
  );
};

const Shot: React.FC<{ src: string; from: number; grade: string }> = ({ src, from, grade }) => (
  <AbsoluteFill style={{ filter: grade }}>
    <OffthreadVideo src={staticFile(src)} startFrom={from} muted style={{ width: '100%', height: '100%' }} />
  </AbsoluteFill>
);

// Sun bloom: a soft glow on top of the sun disc, it breathes a little.
const Bloom: React.FC<{ sun: { x: number; y: number } }> = ({ sun: SUN }) => {
  const f = useCurrentFrame();
  const k = interpolate(f, [0, 8, 60], [1.6, 1, 1.08], { extrapolateRight: 'clamp' });
  return (
    <AbsoluteFill
      style={{
        mixBlendMode: 'screen',
        background: `radial-gradient(circle at ${SUN.x * 100}% ${SUN.y * 100}%, rgba(255,248,225,${0.8 * k}) 0%, rgba(255,225,165,${0.42 * k}) 7%, rgba(255,205,140,${0.12 * k}) 18%, rgba(255,200,140,0) ${34 * k}%)`,
      }}
    />
  );
};

// White flash on the pop cut.
const Flash: React.FC = () => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 1, 3], [0.95, 0.6, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return <AbsoluteFill style={{ background: '#fffaf0', opacity: o }} />;
};

const Vignette: React.FC = () => (
  <AbsoluteFill style={{ background: 'radial-gradient(ellipse farthest-corner at 50% 45%, rgba(0,10,40,0) 0%, rgba(0,10,40,0.04) 45%, rgba(0,10,40,0.12) 75%, rgba(0,10,40,0.26) 100%)' }} />
);

// Film grain: a new seed each frame.
const Grain: React.FC = () => {
  const f = useCurrentFrame();
  const seed = Math.floor(random(`g${f}`) * 1000);
  return (
    <AbsoluteFill style={{ opacity: 0.07, mixBlendMode: 'overlay' }}>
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

export const Reel: React.FC<ReelProps> = ({ spin, sky, sun }) => (
  <AbsoluteFill style={{ background: '#1e6bff' }}>
    <Sequence from={T.spin} durationInFrames={T.sky - T.spin}>
      <SpinZoom>
        <Shot src={spin} from={T.spin} grade={GRADE.spin} />
      </SpinZoom>
    </Sequence>
    <Sequence from={T.sky} durationInFrames={TOTAL - T.sky}>
      <SkyMove>
        <Shot src={sky} from={T.sky} grade={GRADE.sky} />
        <Bloom sun={sun} />
      </SkyMove>
      <Flash />
    </Sequence>
    <Vignette />
    <Grain />
    <Audio src={staticFile('music.wav')} />
  </AbsoluteFill>
);

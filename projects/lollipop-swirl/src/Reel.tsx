import React from 'react';
import { AbsoluteFill, Audio, OffthreadVideo, Sequence, interpolate, random, staticFile, useCurrentFrame } from 'remotion';
import { GRADE, T, TOTAL } from './theme';

export type ReelProps = { spin: string; sky: string; sun: { x: number; y: number } };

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
        background: `radial-gradient(circle at ${SUN.x * 100}% ${SUN.y * 100}%, rgba(255,246,220,${0.75 * k}) 0%, rgba(255,225,170,${0.32 * k}) 9%, rgba(255,200,140,0) ${30 * k}%)`,
      }}
    />
  );
};

// White flash on the pop cut.
const Flash: React.FC = () => {
  const f = useCurrentFrame();
  const o = interpolate(f, [-2, 0, 7], [0, 0.9, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return <AbsoluteFill style={{ background: '#fffaf0', opacity: o }} />;
};

const Vignette: React.FC = () => (
  <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,10,40,0.28) 100%)' }} />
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
      <Shot src={spin} from={T.spin} grade={GRADE.spin} />
    </Sequence>
    <Sequence from={T.sky} durationInFrames={TOTAL - T.sky}>
      <Shot src={sky} from={T.sky} grade={GRADE.sky} />
      <Bloom sun={sun} />
      <Flash />
    </Sequence>
    <Vignette />
    <Grain />
    <Audio src={staticFile('music.wav')} />
  </AbsoluteFill>
);

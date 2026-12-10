import React from 'react';
import { AbsoluteFill, Audio, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame, Easing } from 'remotion';
import { f, NAVY, T, TAGLINE, TOTAL, URL_TEXT } from './theme';

const fontCss = `
@font-face { font-family: 'Montserrat'; font-weight: 400; src: url(${staticFile('fonts/montserrat-latin-400-normal.woff2')}) format('woff2'); }
@font-face { font-family: 'Montserrat'; font-weight: 600; src: url(${staticFile('fonts/montserrat-latin-600-normal.woff2')}) format('woff2'); }`;
const EASE = Easing.bezier(0.16, 1, 0.3, 1);

// blur to sharp, small rise, 1.04 to 1
const Enter: React.FC<{ at: number; dur?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ at, dur = 0.8, children, style }) => {
  const fr = useCurrentFrame();
  const u = interpolate(fr, [f(at), f(at + dur)], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: EASE });
  return (
    <div style={{ position: 'absolute', left: 0, right: 0, display: 'flex', justifyContent: 'center', opacity: u,
      filter: `blur(${(1 - u) * 14}px)`, transform: `translateY(${(1 - u) * 18}px) scale(${1.04 - 0.04 * u})`, ...style }}>
      {children}
    </div>
  );
};

const Grain: React.FC = () => {
  const fr = useCurrentFrame();
  return (
    <AbsoluteFill style={{ opacity: 0.07, mixBlendMode: 'overlay', pointerEvents: 'none' }}>
      <svg width="100%" height="100%"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={fr % 97} /></filter>
        <rect width="100%" height="100%" filter="url(#n)" /></svg>
    </AbsoluteFill>
  );
};

const Vignette = () => (
  <AbsoluteFill style={{ background: 'radial-gradient(ellipse 75% 60% at 50% 48%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)' }} />
);

const EndCard: React.FC<{ end: 'navy' | 'photo' }> = ({ end }) => {
  const fr = useCurrentFrame();      // local frame: 0 = 15.0 s
  const t0 = T.globeEnd;
  const push = interpolate(fr, [0, f(T.end - t0)], [1, 1.04]);
  const photo = interpolate(fr, [f(T.logo - t0), f(T.logo - t0 + 0.8)], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const out = interpolate(fr, [f(T.end - t0) - 12, f(T.end - t0)], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 90% 70% at 50% 45%, #0b1838 0%, ${NAVY} 70%)`, opacity: out }}>
      <AbsoluteFill style={{ transform: `scale(${push})` }}>
        {end === 'photo' && (
          <AbsoluteFill style={{ opacity: photo }}>
            <Img src={staticFile('a350-istanbul.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: '62% 50%' }} />
            <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(4,8,23,0.80) 0%, rgba(4,8,23,0.35) 45%, rgba(4,8,23,0.85) 100%)' }} />
          </AbsoluteFill>
        )}
        <Enter at={T.logo - t0} dur={0.9} style={{ top: end === 'photo' ? 330 : 640 }}>
          <Img src={staticFile('logo-vertical-white.png')} style={{ width: 500 }} />
        </Enter>
        <Enter at={T.line - t0} style={{ top: end === 'photo' ? 1330 : 1150 }}>
          <div style={{ fontFamily: 'Montserrat', fontWeight: 600, fontSize: 66, color: 'white', letterSpacing: '-0.01em' }}>{TAGLINE}</div>
        </Enter>
        <Enter at={T.url - t0} style={{ top: end === 'photo' ? 1430 : 1250 }}>
          <div style={{ fontFamily: 'Montserrat', fontWeight: 400, fontSize: 32, color: 'rgba(255,255,255,0.72)', letterSpacing: '0.14em' }}>{URL_TEXT}</div>
        </Enter>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Reel: React.FC<{ globe: 'A' | 'B'; end: 'navy' | 'photo' }> = ({ globe, end }) => {
  const fr = useCurrentFrame();
  const fadeIn = interpolate(fr, [0, 12], [0, 1], { extrapolateRight: 'clamp' });
  return (
    <AbsoluteFill style={{ background: 'black' }}>
      <style>{fontCss}</style>
      <Sequence from={0} durationInFrames={f(T.globeEnd)}>
        <AbsoluteFill style={{ opacity: fadeIn, filter: 'saturate(1.05) contrast(1.04)' }}>
          <OffthreadVideo src={staticFile(`globe_${globe}.mp4`)} muted />
        </AbsoluteFill>
      </Sequence>
      <Sequence from={f(T.globeEnd)} durationInFrames={TOTAL - f(T.globeEnd)}>
        <EndCard end={end} />
      </Sequence>
      <Vignette />
      <Grain />
      <Audio src={staticFile('music.wav')} />
    </AbsoluteFill>
  );
};

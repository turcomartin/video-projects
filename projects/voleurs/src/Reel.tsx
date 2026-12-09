import React from 'react';
import {
  AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, interpolate, random, staticFile, useCurrentFrame,
} from 'remotion';
import { ALARM, BRAND, C, GRADE, SHADE, TAGLINE, TIMESTAMP, T, TOTAL, sec } from './theme';

const ease = Easing.bezier(0.16, 1, 0.3, 1);

const Fonts = () => (
  <style>{`
@font-face { font-family: 'Bodoni Moda'; font-weight: 500; src: url('${staticFile('fonts/bodoni-moda-latin-500-normal.woff2')}') format('woff2'); }
@font-face { font-family: 'Bodoni Moda'; font-style: italic; font-weight: 400; src: url('${staticFile('fonts/bodoni-moda-latin-400-italic.woff2')}') format('woff2'); }
@font-face { font-family: 'Jost'; font-weight: 300; src: url('${staticFile('fonts/jost-latin-300-normal.woff2')}') format('woff2'); }
@font-face { font-family: 'Jost'; font-weight: 400; src: url('${staticFile('fonts/jost-latin-400-normal.woff2')}') format('woff2'); }
`}</style>
);

// One 3D segment, graded in one place.
const Seg: React.FC<{ name: string; from: number; to: number }> = ({ name, from, to }) => (
  <Sequence from={from} durationInFrames={to - from}>
    <AbsoluteFill style={{ filter: GRADE[name] ?? 'none' }}>
      <OffthreadVideo src={staticFile(`seg/${name}.mp4`)} muted style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
    </AbsoluteFill>
  </Sequence>
);

// Red alarm pulse (comp, so speed and strength change without a 3D render).
const Alarm: React.FC<{ from: number; to: number; strength?: number }> = ({ from, to, strength = 0.45 }) => {
  const f = useCurrentFrame();
  if (f < from || f >= to) return null;
  const t = (f - from) / 30;
  const pulse = Math.max(0, Math.sin(t * Math.PI * 2 * 2)) > 0.55 ? 1 : 0.08;   // hard strobe, 2 flashes per second
  const hit = interpolate(f - from, [0, 2, 10], [0, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const fade = interpolate(f, [from, from + 4, to - 8, to], [0, 1, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return (
    <AbsoluteFill style={{
      background: 'radial-gradient(ellipse at 50% 0%, rgba(255,20,30,1) 0%, rgba(160,0,10,0.6) 45%, rgba(0,0,0,0) 80%)',
      mixBlendMode: 'screen', opacity: pulse * fade * strength,
    }}>
      <AbsoluteFill style={{ background: 'rgba(255,60,50,1)', mixBlendMode: 'screen', opacity: hit * strength }} />
    </AbsoluteFill>
  );
};

// Short red light leak on a cut.
const Leak: React.FC<{ at: number; len?: number }> = ({ at, len = 8 }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [at - len / 2, at, at + len], [0, 0.85, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  if (o <= 0) return null;
  return <AbsoluteFill style={{ background: `linear-gradient(110deg, rgba(0,0,0,0) 20%, ${C.rouge} 55%, rgba(255,120,90,0.9) 70%, rgba(0,0,0,0) 95%)`, mixBlendMode: 'screen', opacity: o }} />;
};

const FilmLook = () => {
  const f = useCurrentFrame();
  return (
    <>
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)' }} />
      <AbsoluteFill style={{ opacity: 0.08, mixBlendMode: 'overlay' }}>
        <svg width="100%" height="100%">
          <filter id="g"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={Math.floor(random(f) * 1000)} /></filter>
          <rect width="100%" height="100%" filter="url(#g)" />
        </svg>
      </AbsoluteFill>
    </>
  );
};

// Small caption that blurs in, holds, fades out.
const Caption: React.FC<{ from: number; to: number; text: string; top: number; size?: number; spacing?: string; font?: string; italic?: boolean }> =
  ({ from, to, text, top, size = 34, spacing = '0.45em', font = 'Jost', italic = false }) => {
    const f = useCurrentFrame();
    if (f < from || f >= to) return null;
    const i = interpolate(f, [from, from + 18], [0, 1], { extrapolateRight: 'clamp', easing: ease });
    const o = interpolate(f, [to - 10, to], [1, 0], { extrapolateLeft: 'clamp' });
    return (
      <div style={{
        position: 'absolute', top, left: 60, right: 120, textAlign: 'center', fontFamily: font, fontWeight: 300,
        fontStyle: italic ? 'italic' : 'normal', fontSize: size, letterSpacing: spacing, color: C.ivory,
        opacity: i * o, filter: `blur(${(1 - i) * 10}px)`, transform: `translateY(${(1 - i) * 16}px)`,
        textShadow: '0 0 24px rgba(0,0,0,0.8)',
      }}>{text}</div>
    );
  };

const EndCard = () => {
  const f = useCurrentFrame();   // local to the end card
  const push = interpolate(f, [0, sec(2.5)], [1.0, 1.05]);
  const word = interpolate(f, [4, 30], [0, 1], { extrapolateRight: 'clamp', easing: ease });
  const sub = interpolate(f, [22, 44], [0, 1], { extrapolateRight: 'clamp', easing: ease });
  const tag = interpolate(f, [34, 58], [0, 1], { extrapolateRight: 'clamp', easing: ease });
  const prod = interpolate(f, [0, 20], [0, 1], { extrapolateRight: 'clamp', easing: ease });
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 58%, #3a0610 0%, ${C.wine} 35%, ${C.black} 80%)` }}>
      <AbsoluteFill style={{ transform: `scale(${push})` }}>
        {/* product still from 3D, transparent background. Text and image keep 60 px+ apart. */}
        {/* contact shadow under the case */}
        <div style={{ position: 'absolute', left: 540 - 150, top: 320 + 0.935 * 1180 - 22, width: 300, height: 44, borderRadius: '50%',
          background: 'radial-gradient(ellipse at center, rgba(0,0,0,0.85) 0%, rgba(0,0,0,0) 70%)', opacity: prod }} />
        {/* floor reflection: flipped product, fading out (grounds the pack) */}
        <Img src={staticFile('seg/endcard.png')} style={{
          position: 'absolute', left: 0, top: 320 + (2 * 0.935 - 1) * 1180, width: 1080, height: 1180, objectFit: 'contain',
          transform: 'scaleY(-1)', opacity: prod * 0.14,
          WebkitMaskImage: 'linear-gradient(to top, rgba(0,0,0,1) 0%, rgba(0,0,0,0) 16%)',
          maskImage: 'linear-gradient(to top, rgba(0,0,0,1) 0%, rgba(0,0,0,0) 16%)', filter: 'blur(2px)',
        }} />
        <Img src={staticFile('seg/endcard.png')} style={{
          position: 'absolute', left: 0, top: 320, width: 1080, height: 1180, objectFit: 'contain',
          opacity: prod, transform: `translateY(${(1 - prod) * 40}px)`,
          filter: 'drop-shadow(0 40px 60px rgba(0,0,0,0.7))',
        }} />
        <div style={{
          position: 'absolute', top: 170, width: '100%', textAlign: 'center', fontFamily: 'Bodoni Moda', fontWeight: 500,
          fontSize: 160, letterSpacing: `${0.06 + (1 - word) * 0.2}em`, color: C.ivory, opacity: word,
          filter: `blur(${(1 - word) * 14}px)`,
        }}>{BRAND}</div>
        <div style={{
          position: 'absolute', top: 375, width: '100%', textAlign: 'center', fontFamily: 'Jost', fontWeight: 400,
          fontSize: 44, letterSpacing: '0.42em', color: C.gold, opacity: sub, textTransform: 'uppercase',
        }}>{SHADE}</div>
        <div style={{
          position: 'absolute', top: 1490, width: '100%', textAlign: 'center', fontFamily: 'Bodoni Moda', fontStyle: 'italic',
          fontSize: 64, color: C.ivory, opacity: tag, filter: `blur(${(1 - tag) * 8}px)`,
        }}>{TAGLINE}</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Reel = () => (
  <AbsoluteFill style={{ background: C.black }}>
    <Fonts />
    <Seg name="vault" from={T.vault} to={T.glove} />
    <Seg name="glove" from={T.glove} to={T.heist} />
    <Seg name="heist" from={T.heist} to={T.uncap} />
    <Seg name="uncap" from={T.uncap} to={T.twist} />
    <Seg name="twist" from={T.twist} to={T.lips} />
    <Seg name="lips" from={T.lips} to={T.evidence} />
    <Seg name="evidence" from={T.evidence} to={T.endcard} />
    <Sequence from={T.endcard} durationInFrames={T.end - T.endcard}><EndCard /></Sequence>

    <Alarm from={ALARM} to={T.uncap + 6} strength={0.7} />
    <Alarm from={T.evidence} to={T.endcard} strength={0.3} />
    <Leak at={T.uncap} /><Leak at={T.lips} /><Leak at={T.endcard} len={10} />

    <Caption from={8} to={T.glove - 2} text={TIMESTAMP} top={260} size={30} />
    <FilmLook />
    <Audio src={staticFile('music.wav')} />
  </AbsoluteFill>
);

export { TOTAL };

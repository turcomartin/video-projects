import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  random,
  staticFile,
  useCurrentFrame,
} from 'remotion';
import { C, DONUTS, END_TEXT, FONT, SPIN, T, TOTAL, easeInOut, easeOut, sec } from './theme';

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
const LOGO = staticFile('logo-source.svg');
const LOGO_ASPECT = 352.85 / 68.356;

const fontFace = `
@font-face {
  font-family: 'Work Sans';
  src: url('${staticFile('fonts/WorkSans-Variable.ttf')}') format('truetype');
  font-weight: 100 900;
}`;

/** The official logo in one flat color, same shapes: CSS mask of the source SVG. */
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

/* ------------------------------------------------------------------ film look (whole reel) */

/** Moving film grain + soft vignette. */
const FilmLook: React.FC = () => {
  const f = useCurrentFrame();
  const seed = Math.floor(random(`g${f}`) * 1000);
  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse 75% 60% at 50% 48%, transparent 55%, rgba(0,0,0,0.42) 100%)' }} />
      <svg width="1080" height="1920" style={{ position: 'absolute', opacity: 0.09, mixBlendMode: 'overlay' }}>
        <filter id={`n${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={seed} />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#n${seed})`} />
      </svg>
    </AbsoluteFill>
  );
};

/** Warm light leak that drifts across the frame. */
const LightLeak: React.FC<{ at: number; dur: number; x0: number; x1: number; y: number; color: string; peak?: number }> = ({
  at,
  dur,
  x0,
  x1,
  y,
  color,
  peak = 0.55,
}) => {
  const f = useCurrentFrame();
  const t = (f - at) / dur;
  if (t < 0 || t > 1) return null;
  const x = x0 + (x1 - x0) * t;
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(ellipse 55% 35% at ${x}% ${y}%, ${color} 0%, transparent 70%)`,
        opacity: peak * Math.sin(Math.PI * t),
        mixBlendMode: 'screen',
      }}
    />
  );
};

/* ------------------------------------------------------------------ 0 - 5 s: box (3D, dark set, its own camera) */
const BoxShot: React.FC = () => {
  const f = useCurrentFrame();
  const fadeIn = 1; // the render already comes up from black
  const out = interpolate(f, [sec(4.75), sec(5)], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <AbsoluteFill style={{ opacity: fadeIn * out }}>
        <OffthreadVideo src={staticFile('box.mp4')} muted />
      </AbsoluteFill>
      <LightLeak at={sec(2.0)} dur={sec(1.4)} x0={20} x1={70} y={40} color="#ffb060" peak={0.35} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ 5 - 17 s: six donuts */

/** Logo rows behind the donut, out of focus (depth of field), slow drift. */
const LogoWall: React.FC<{ angle: number; speed: number; blur: number }> = ({ angle, speed, blur }) => {
  const f = useCurrentFrame();
  const w = 520;
  return (
    <AbsoluteFill style={{ justifyContent: 'center', transform: `rotate(${angle}deg) scale(1.45)`, filter: `blur(${blur}px)` }}>
      {Array.from({ length: 11 }, (_, r) => {
        const dir = r % 2 ? 1 : -1;
        const x = ((f * speed * dir + r * 170) % (w + 80)) - (w + 80);
        return (
          <div key={r} style={{ display: 'flex', gap: 80, transform: `translateX(${x}px)`, marginBottom: 70 }}>
            {Array.from({ length: 5 }, (_, k) => (
              <FlatLogo key={k} width={w} color={C.white} />
            ))}
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

/** Per-donut variation: background tone, wall angle and blur, entrance transition, label motion, leak. */
const LOOK = [
  { bg: C.orange, angle: -12, speed: 3, blur: 5, enter: 'sweep', leak: [10, 80, 30] },
  { bg: C.pink, angle: 8, speed: -4, blur: 7, enter: 'whip', leak: [90, 30, 60] },
  { bg: C.orange, angle: -6, speed: 2, blur: 4, enter: 'zoom', leak: [50, 50, 20] },
  { bg: C.pink, angle: 14, speed: 3, blur: 6, enter: 'rise', leak: [20, 70, 75] },
  { bg: C.orange, angle: -16, speed: -3, blur: 5, enter: 'flash', leak: [80, 20, 40] },
  { bg: C.pink, angle: 4, speed: 2, blur: 8, enter: 'iris', leak: [30, 90, 50] },
] as const;

const Spin: React.FC<{ i: number }> = ({ i }) => {
  const f = useCurrentFrame();
  const L = LOOK[i];
  const e = interpolate(f, [0, 10], [0, 1], { ...clamp, easing: easeOut }); // entrance progress
  let wrap: React.CSSProperties = {};
  let flash = 0;
  if (L.enter === 'sweep') {
    const m = `linear-gradient(100deg, #000 ${e * 130 - 20}%, transparent ${e * 130}%)`;
    wrap = { WebkitMaskImage: m, maskImage: m };
  } else if (L.enter === 'whip') {
    wrap = { transform: `translateX(${(1 - e) * 900}px)`, filter: `blur(${(1 - e) * 40}px)` };
  } else if (L.enter === 'zoom') {
    wrap = { transform: `scale(${1 + (1 - e) * 0.5})`, filter: `blur(${(1 - e) * 24}px)` };
  } else if (L.enter === 'rise') {
    wrap = { clipPath: `inset(${(1 - e) * 100}% 0 0 0)` };
  } else if (L.enter === 'flash') {
    flash = interpolate(f, [0, 2, 10], [0.85, 0.85, 0], clamp);
  } else {
    wrap = { clipPath: `circle(${e * 80}% at 50% 44%)` };
  }
  const label = interpolate(f, [8, 22], [0, 1], { ...clamp, easing: easeOut });
  const labelOut = interpolate(f, [SPIN - 8, SPIN], [1, 0], clamp);
  const drift = interpolate(f, [0, SPIN], [1.0, 1.05], clamp); // slow push on the whole frame
  return (
    <AbsoluteFill style={{ background: i === 0 ? '#000' : LOOK[i - 1].bg }}>
      <AbsoluteFill style={wrap}>
        <AbsoluteFill style={{ background: L.bg, transform: `scale(${drift})` }}>
          <AbsoluteFill style={{ opacity: 0.1 }}>
            <LogoWall angle={L.angle} speed={L.speed} blur={L.blur} />
          </AbsoluteFill>
          <AbsoluteFill
            style={{ background: 'radial-gradient(circle at 50% 44%, rgba(255,240,220,0.32) 0%, transparent 42%, rgba(0,0,0,0.28) 100%)' }}
          />
          <div style={{ position: 'absolute', left: 540 - 650, top: 840 - 650, width: 1300, height: 1300 }}>
            <OffthreadVideo src={staticFile(`spin/donut${i}.webm`)} transparent muted style={{ width: 1300, height: 1300 }} />
          </div>
        </AbsoluteFill>
        <LightLeak at={4} dur={SPIN - 4} x0={L.leak[0]} x1={L.leak[1]} y={L.leak[2]} color="#ffcf8a" peak={0.28} />
        <div
          style={{
            position: 'absolute',
            top: 1330,
            width: '100%',
            textAlign: 'center',
            fontFamily: FONT,
            fontSize: 84,
            fontWeight: 700,
            letterSpacing: `${-0.035 + (1 - label) * 0.12}em`,
            color: C.white,
            opacity: label * labelOut,
            filter: `blur(${(1 - label) * 10}px)`,
            textShadow: '0 6px 30px rgba(0,0,0,0.25)',
          }}
        >
          {DONUTS[i]}
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: '#fff6e8', opacity: flash }} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ 17 - 22.5 s: logo on top; open box (left) + text (right) below */
const FinalCard: React.FC = () => {
  const f = useCurrentFrame();
  const logo = interpolate(f, [0, 20], [0, 1], { ...clamp, easing: easeOut });
  const logoS = interpolate(f, [0, sec(5.5)], [0.86, 1.0], { ...clamp, easing: easeInOut });
  const panel = interpolate(f, [4, 16], [1920, 960], { ...clamp, easing: easeOut });
  const box = interpolate(f, [12, 30], [0, 1], { ...clamp, easing: easeOut });
  const text = interpolate(f, [26, 44], [0, 1], { ...clamp, easing: easeOut });
  const push = interpolate(f, [0, sec(5.5)], [1, 1.06], clamp);
  return (
    <AbsoluteFill style={{ background: C.orange, transform: `scale(${push})` }}>
      <AbsoluteFill style={{ opacity: 0.1, bottom: 960 }}>
        <LogoWall angle={-10} speed={2} blur={4} />
      </AbsoluteFill>
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          top: panel,
          bottom: 0,
          background: `linear-gradient(180deg, #d94a7a 0px, ${C.pink} 110px, ${C.pink} 420px, #a82a55 960px)`,
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: 510 - 420,
          top: 560 - 840 / LOGO_ASPECT / 2,
          opacity: logo,
          filter: `blur(${(1 - logo) * 16}px)`,
          transform: `scale(${logoS})`,
        }}
      >
        <FlatLogo width={840} color={C.white} />
      </div>
      {/* open box with the 6 donuts (3D still, transparent, own shadow) */}
      <Img
        src={staticFile('box-open.png')}
        style={{
          position: 'absolute',
          left: -10,
          top: 790,
          width: 820,
          height: 820,
          opacity: box,
          transform: `translateY(${(1 - box) * 60}px)`,
          WebkitMaskImage: 'radial-gradient(ellipse 72% 72% at 50% 50%, #000 85%, transparent 100%)',
          maskImage: 'radial-gradient(ellipse 72% 72% at 50% 50%, #000 85%, transparent 100%)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: 700,
          width: 300,
          top: 1070,
          fontFamily: FONT,
          fontSize: 78,
          fontWeight: 700,
          lineHeight: 1.05,
          letterSpacing: '-0.035em',
          color: C.white,
          opacity: text,
          transform: `translateX(${(1 - text) * 30}px)`,
          filter: `blur(${(1 - text) * 8}px)`,
          overflowWrap: 'break-word',
        }}
      >
        {END_TEXT}
      </div>
    </AbsoluteFill>
  );
};

export const Reel: React.FC = () => {
  const f = useCurrentFrame();
  const fadeOut = interpolate(f, [TOTAL - 15, TOTAL], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <style>{fontFace}</style>
      <AbsoluteFill style={{ opacity: fadeOut }}>
        <Sequence from={T.box} durationInFrames={T.spins - T.box}>
          <BoxShot />
        </Sequence>
        {DONUTS.map((_, i) => (
          <Sequence key={i} from={T.spins + i * SPIN} durationInFrames={SPIN}>
            <Spin i={i} />
          </Sequence>
        ))}
        <Sequence from={T.end}>
          <FinalCard />
        </Sequence>
      </AbsoluteFill>
      <FilmLook />
      <Audio src={staticFile('music.wav')} />
    </AbsoluteFill>
  );
};

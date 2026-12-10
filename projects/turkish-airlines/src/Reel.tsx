import React from 'react';
import { AbsoluteFill, Audio, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame, Easing } from 'remotion';
import { f, INK, LABELS, RED, SECTION_END, T, TAGLINE, TOTAL, URL_TEXT } from './theme';
import CITY from '../public/labels.json';

type City = { name: string; age: number; x: number; y: number; front: boolean };

const fontCss = `
@font-face { font-family: 'Montserrat'; font-weight: 400; src: url(${staticFile('fonts/montserrat-latin-400-normal.woff2')}) format('woff2'); }
@font-face { font-family: 'Montserrat'; font-weight: 600; src: url(${staticFile('fonts/montserrat-latin-600-normal.woff2')}) format('woff2'); }`;
const EASE = Easing.bezier(0.16, 1, 0.3, 1);
const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;

// blur to sharp, small rise, 1.04 to 1
const Enter: React.FC<{ at: number; dur?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ at, dur = 0.7, children, style }) => {
  const fr = useCurrentFrame();
  const u = interpolate(fr, [f(at), f(at + dur)], [0, 1], { ...clamp, easing: EASE });
  return (
    <div style={{ position: 'absolute', left: 0, right: 0, display: 'flex', justifyContent: 'center', opacity: u,
      filter: `blur(${(1 - u) * 14}px)`, transform: `translateY(${(1 - u) * 18}px) scale(${1.04 - 0.04 * u})`, ...style }}>
      {children}
    </div>
  );
};

// continent name: in with a blur, out fast before the next one
const Label: React.FC<{ from: number; to: number; text: string }> = ({ from, to, text }) => {
  const fr = useCurrentFrame();
  const out = interpolate(fr, [f(to) - 5, f(to)], [1, 0], clamp);
  const line = interpolate(fr, [f(from) + 4, f(from) + 16], [0, 1], { ...clamp, easing: EASE });
  if (fr < f(from) || fr >= f(to)) return null;
  return (
    <div style={{ opacity: out }}>
      <Enter at={from} dur={0.5} style={{ top: 1400 }}>
        <div style={{ fontFamily: 'Montserrat', fontWeight: 600, fontSize: 64, letterSpacing: '0.18em', color: INK, paddingLeft: '0.18em', textShadow: '0 0 18px #fff, 0 0 36px #fff, 0 0 6px #fff' }}>{text}</div>
      </Enter>
      <div style={{ position: 'absolute', top: 1500, left: 540 - 60 * line, width: 120 * line, height: 6, background: RED, borderRadius: 3 }} />
    </div>
  );
};

// city names at the projected airport position (from globe/render.cjs)
const Cities: React.FC = () => {
  const fr = useCurrentFrame();
  const data = (CITY as Record<string, { labels: City[] }>)[String(fr)];
  if (!data) return null;
  const t = fr / 30;
  const end = SECTION_END.find((e) => e > t) ?? T.globeEnd;
  const out = interpolate(t, [end - 0.2, end], [1, 0], clamp);
  return (
    <AbsoluteFill>
      {data.labels.filter((c) => c.front && c.x > 0.02 && c.x < 0.98 && c.y > 0.08 && c.y < 0.92).map((c) => {
        const u = interpolate(c.age, [0, 0.3], [0, 1], { ...clamp, easing: EASE });
        const left = c.x > 0.62;
        return (
          <div key={c.name} style={{ position: 'absolute', top: c.y * 1920 - 24, left: left ? undefined : c.x * 1080 + 20, right: left ? (1 - c.x) * 1080 + 20 : undefined,
            fontFamily: 'Montserrat', fontWeight: 600, fontSize: 46, color: INK, opacity: u * out, filter: `blur(${(1 - u) * 6}px)`,
            textShadow: '0 0 10px #fff, 0 0 20px #fff, 0 0 4px #fff', whiteSpace: 'nowrap' }}>{c.name}</div>
        );
      })}
    </AbsoluteFill>
  );
};

// 0-1.2 s: the real A350 above the Bosphorus, slow push; 1.2-1.9 s: it shrinks into Istanbul (pull up to space)
const Opening: React.FC = () => {
  const fr = useCurrentFrame(); const t = fr / 30;
  const push = interpolate(t, [0, T.space], [1.0, 1.08]);
  const pull = interpolate(t, [T.space, T.space + 0.65], [1, 0.04], { ...clamp, easing: Easing.in(Easing.cubic) });
  const op = interpolate(t, [T.space + 0.3, T.space + 0.65], [1, 0], clamp);
  const blur = interpolate(t, [T.space, T.space + 0.5], [0, 10], clamp);
  if (op <= 0) return null;
  return (
    <AbsoluteFill style={{ opacity: op, transform: `scale(${push * pull})`, filter: `blur(${blur}px)` }}>
      <Img src={staticFile('a350-istanbul.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: '60% 50%' }} />
    </AbsoluteFill>
  );
};

const Grain: React.FC<{ o: number }> = ({ o }) => {
  const fr = useCurrentFrame();
  return (
    <AbsoluteFill style={{ opacity: o, mixBlendMode: 'overlay', pointerEvents: 'none' }}>
      <svg width="100%" height="100%"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={fr % 97} /></filter>
        <rect width="100%" height="100%" filter="url(#n)" /></svg>
    </AbsoluteFill>
  );
};

const EndCard: React.FC = () => {
  const fr = useCurrentFrame();      // local: 0 = 15.0 s
  const t0 = T.globeEnd;
  const push = interpolate(fr, [0, f(T.end - t0)], [1, 1.04]);
  const out = interpolate(fr, [f(T.end - t0) - 12, f(T.end - t0)], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 90% 70% at 50% 42%, #d8142c 0%, ${RED} 55%, #9e0014 100%)`, opacity: out }}>
      <AbsoluteFill style={{ transform: `scale(${push})` }}>
        <Enter at={T.logo - t0 + 0.05} dur={0.9} style={{ top: 600 }}>
          <Img src={staticFile('logo-vertical-white.png')} style={{ width: 500 }} />
        </Enter>
        <Enter at={T.line - t0} style={{ top: 1120 }}>
          <div style={{ fontFamily: 'Montserrat', fontWeight: 600, fontSize: 66, color: 'white', letterSpacing: '-0.01em' }}>{TAGLINE}</div>
        </Enter>
        <Enter at={T.url - t0} style={{ top: 1222 }}>
          <div style={{ fontFamily: 'Montserrat', fontWeight: 400, fontSize: 34, color: 'rgba(255,255,255,0.8)', letterSpacing: '0.14em' }}>{URL_TEXT}</div>
        </Enter>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Reel: React.FC = () => {
  const fr = useCurrentFrame();
  const flash = interpolate(fr, [f(T.hit), f(T.hit) + 2, f(T.hit) + 9], [0, 0.55, 0], clamp);   // the hit
  return (
    <AbsoluteFill style={{ background: '#f2f4f7' }}>
      <style>{fontCss}</style>
      <Sequence from={f(T.space)} durationInFrames={f(T.globeEnd) - f(T.space)}>
        <OffthreadVideo src={staticFile('globe3.mp4')} muted />
      </Sequence>
      <Sequence from={0} durationInFrames={f(T.globeEnd)}>
        <Opening />
        <Cities />
        <AbsoluteFill style={{ background: 'radial-gradient(ellipse 80% 65% at 50% 50%, rgba(0,0,0,0) 60%, rgba(18,26,44,0.18) 100%)' }} />
        {LABELS.map(([a, b, s]) => <Label key={s} from={a} to={b} text={s} />)}
        <AbsoluteFill style={{ background: 'white', opacity: flash }} />
      </Sequence>
      <Sequence from={f(T.globeEnd)} durationInFrames={TOTAL - f(T.globeEnd)}>
        <EndCard />
      </Sequence>
      <Grain o={0.05} />
      <Audio src={staticFile('music.wav')} />
    </AbsoluteFill>
  );
};

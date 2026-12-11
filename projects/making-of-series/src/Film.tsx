import React from 'react';
import {
  AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame,
} from 'remotion';
import { IDEA_QUOTE, STEPS, Screen, Step } from './data';
import { C, END, FILM, FONT, MONO, PART, STEP0, STEPLEN, easeInOut, easeOut, sec, stepStart } from './theme';

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;

const fontFace = `
@font-face {
  font-family: 'Work Sans';
  src: url('${staticFile('fonts/WorkSans-Variable.ttf')}') format('truetype');
  font-weight: 100 900;
}`;

/** Blur-to-sharp entrance (keynote look). `at` is a frame in the parent sequence. */
const In: React.FC<{ at: number; style?: React.CSSProperties; children: React.ReactNode }> = ({ at, style, children }) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [at, at + 8], [0, 1], { ...clamp, easing: easeOut });
  return (
    <div style={{
      opacity: p, filter: `blur(${(1 - p) * 14}px)`,
      transform: `translateY(${(1 - p) * 30}px) scale(${1.04 - 0.04 * p})`, ...style,
    }}>{children}</div>
  );
};

const txt = (size: number, weight = 500, color: string = C.ink): React.CSSProperties => ({
  fontFamily: FONT, fontSize: size, fontWeight: weight, color, letterSpacing: '-0.03em', lineHeight: 1.1,
});

/** Light line that sweeps across the frame. */
const Sweep: React.FC<{ at: number }> = ({ at }) => {
  const f = useCurrentFrame();
  const x = interpolate(f, [at, at + 20], [-30, 130], clamp);
  const o = interpolate(f, [at, at + 4, at + 16, at + 20], [0, 0.8, 0.8, 0], clamp);
  return (
    <AbsoluteFill style={{ pointerEvents: 'none', opacity: o }}>
      <div style={{
        position: 'absolute', top: 0, bottom: 0, left: `${x}%`, width: 220, transform: 'skewX(-14deg)',
        background: 'linear-gradient(90deg, transparent, rgba(241,243,245,0.22), transparent)',
      }} />
    </AbsoluteFill>
  );
};

/** The IMAGE line: 8 stations, a dot moves to the next station at each step. */
const MAP_L = 110, MAP_R = 970, MAP_Y = 300;
const sx = (i: number) => MAP_L + ((MAP_R - MAP_L) * i) / (STEPS.length - 1);

const StepMap: React.FC = () => {
  const f = useCurrentFrame();
  const show = interpolate(f, [sec(STEP0 - 0.4), sec(STEP0)], [0, 1], clamp);
  // position of the moving dot, in stations (0..7); it travels in the first 0.6 s of each step
  let pos = 0;
  STEPS.forEach((_, i) => {
    if (i === 0) return;
    pos += interpolate(f, [sec(stepStart(i)), sec(stepStart(i) + 0.35)], [0, 1], { ...clamp, easing: easeInOut });
  });
  const allDone = interpolate(f, [sec(FILM), sec(FILM + 0.5)], [0, 1], clamp);
  const x = sx(0) + ((sx(1) - sx(0)) * pos);
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: show }}>
      <div style={{ position: 'absolute', top: MAP_Y - 3, left: MAP_L, width: MAP_R - MAP_L, height: 6, background: C.line, borderRadius: 3 }} />
      <div style={{ position: 'absolute', top: MAP_Y - 3, left: MAP_L, width: x - MAP_L, height: 6, background: C.blue, borderRadius: 3 }} />
      {STEPS.map((s, i) => {
        const reached = pos >= i - 0.02;
        const current = Math.round(pos) === i && allDone < 0.5;
        return (
          <React.Fragment key={s.station}>
            <div style={{
              position: 'absolute', left: sx(i) - 13, top: MAP_Y - 13, width: 26, height: 26, borderRadius: 13,
              background: reached ? C.blue : C.midnight, border: `4px solid ${reached ? C.blue : C.line}`,
            }} />
            <div style={{
              ...txt(24, current ? 600 : 500, current ? C.ink : reached ? C.muted : '#4a5263'), letterSpacing: 0,
              position: 'absolute', top: MAP_Y + 28, left: sx(i) - 70, width: 140, textAlign: 'center',
            }}>{s.station}</div>
          </React.Fragment>
        );
      })}
      <div style={{
        position: 'absolute', left: x - 22, top: MAP_Y - 22, width: 44, height: 44, borderRadius: 22,
        background: C.orange, boxShadow: `0 0 40px ${C.orange}`, opacity: 1 - allDone,
      }} />
    </div>
  );
};

const Term: React.FC<{ lines: string[]; hi?: number[]; at: number }> = ({ lines, hi = [], at }) => {
  const f = useCurrentFrame();
  return (
    <div style={{
      background: '#0c0e12', border: `2px solid ${C.line}`, borderRadius: 22, padding: '30px 32px',
      fontFamily: MONO, fontSize: 28, lineHeight: 1.55, color: C.muted,
    }}>
      {lines.map((l, i) => {
        const t = at + i * 3;
        const isHi = hi.includes(i) && f > t + 6;
        const pass = /PASS|0 FAIL/.test(l);
        return (
          <div key={i} style={{
            opacity: interpolate(f, [t, t + 4], [0, 1], clamp), whiteSpace: 'pre', minHeight: '1.55em',
            color: i === 0 ? C.orange : isHi ? C.ink : C.muted, fontWeight: pass && isHi ? 700 : 400,
            background: isHi ? 'rgba(78,112,255,0.35)' : 'transparent', borderRadius: 6,
          }}>{l}</div>
        );
      })}
    </div>
  );
};

const BOX: React.CSSProperties = {
  position: 'relative', width: 960, height: 600, borderRadius: 36, overflow: 'hidden',
  border: `2px solid ${C.line}`, background: '#0c0e12',
};

const ScreenBox: React.FC<{ s: Screen; at: number }> = ({ s, at }) => {
  const f = useCurrentFrame();
  if (s.kind === 'term') {
    return <div style={{ ...BOX, display: 'flex', alignItems: 'center', padding: 28 }}><div style={{ width: '100%' }}><Term lines={s.lines} hi={s.hi} at={at} /></div></div>;
  }
  if (s.kind === 'table') {
    return (
      <div style={{ ...BOX, padding: '50px 48px' }}>
        <div style={{ display: 'grid', gridTemplateColumns: '1.6fr 1fr 1fr', rowGap: 6 }}>
          {s.head.map((h) => <div key={h} style={{ ...txt(28, 500, C.muted), paddingBottom: 16, borderBottom: `2px solid ${C.line}` }}>{h}</div>)}
          {s.rows.map((r, i) => r.map((c, k) => {
            const on = i === s.hi && f > at + 14;
            return (
              <In key={`${i}-${k}`} at={at + 3 + i * 3}>
                <div style={{
                  ...txt(38, on ? 600 : 400, on ? C.ink : C.muted), padding: '26px 0', borderBottom: `2px solid ${C.line}`,
                  background: on ? 'rgba(78,112,255,0.25)' : 'transparent', paddingLeft: k === 0 ? 12 : 0,
                }}>{c}</div>
              </In>
            );
          }))}
        </div>
      </div>
    );
  }
  if (s.kind === 'img') {
    const z = 1;
    return (
      <div style={BOX}>
        <Img src={staticFile(s.src)} style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: 'top', transform: `scale(${z})`, opacity: 0.8 }} />
        {s.quote && (
          <In at={at + 6} style={{ position: 'absolute', left: 40, right: 40, bottom: 40 }}>
            <div style={{ ...txt(40, 500, C.midnight), background: C.orange, padding: '24px 30px', borderRadius: 24 }}>{s.quote}</div>
          </In>
        )}
      </div>
    );
  }
  return (
    <div style={{ ...BOX, display: 'flex', flexDirection: 'column', justifyContent: 'center', padding: '40px 56px' }}>
      <In at={at}><div style={{ ...txt(54, 600), marginBottom: 30 }}>{s.title}</div></In>
      {s.lines.map((l, i) => (
        <In key={i} at={at + 3 + i * 3}><div style={{ ...txt(36, 400, C.muted), marginBottom: 16 }}>{l}</div></In>
      ))}
      {s.foot && <In at={at + 14}><div style={{ fontFamily: MONO, fontSize: 27, color: C.pass, marginTop: 20 }}>{s.foot}</div></In>}
    </div>
  );
};

const Who: React.FC<{ who: 'You' | 'Claude'; text: string; at: number }> = ({ who, text, at }) => (
  <In at={at} style={{ display: 'flex', gap: 22, alignItems: 'flex-start', marginBottom: 28 }}>
    <div style={{
      ...txt(30, 600, who === 'You' ? C.midnight : '#fff'), padding: '8px 20px', borderRadius: 999, flex: 'none',
      background: who === 'You' ? C.orange : C.blue, letterSpacing: 0,
    }}>{who}</div>
    <div style={{ ...txt(42, 500), paddingTop: 2 }}>{text}</div>
  </In>
);

const StepScene: React.FC<{ s: Step; i: number }> = ({ s, i }) => {
  const f = useCurrentFrame();
  const you = sec(PART.you), cl = sec(PART.claude), land = sec(PART.land);
  const dim = interpolate(f, [land - 6, land + 4], [0, 1], clamp);
  const pop = interpolate(f, [land, land + 8], [0, 1], { ...clamp, easing: easeOut });
  // Camera: the screen whips in from the side, then pushes in to the line that matters.
  const dir = i % 2 === 0 ? 1 : -1;
  const slide = interpolate(f, [cl - 4, cl + 6], [dir * 420, 0], { ...clamp, easing: easeOut });
  const rot = interpolate(f, [cl - 4, cl + 8], [dir * 4, 0], { ...clamp, easing: easeOut });
  const zoom = interpolate(f, [cl + 8, sec(PART.push)], [1, s.zoom ?? 1.5], { ...clamp, easing: easeInOut })
    + interpolate(f, [land, sec(STEPLEN)], [0, 0.15], clamp);
  const blurPx = interpolate(f, [cl - 4, cl + 4], [10, 0], clamp);
  return (
    <AbsoluteFill>
      <div style={{ position: 'absolute', top: 410, left: 60, right: 60 }}>
        <In at={-8}>
          <div style={{ ...txt(28, 500, C.blue), letterSpacing: 0, marginBottom: 12 }}>
            Step {i + 1} of 8 · <span style={{ fontFamily: MONO, fontSize: 26 }}>{s.skill}</span>
          </div>
          <div style={txt(72, 600)}>{s.title}</div>
        </In>
      </div>
      <div style={{ position: 'absolute', top: 560, left: 0, width: 1080, height: 640, overflow: 'hidden', opacity: interpolate(f, [cl - 4, cl + 2], [0, 1], clamp) * (1 - 0.85 * dim) }}>
        <div style={{
          position: 'absolute', top: 20, left: 60,
          transformOrigin: `${(960 * s.focus[0]) / 100}px ${(600 * s.focus[1]) / 100}px`,
          transform: `translateX(${slide}px) rotate(${rot}deg) scale(${zoom})`,
          filter: `blur(${blurPx}px)`,
        }}>
          <ScreenBox s={s.screen} at={cl} />
        </div>
      </div>
      <div style={{ position: 'absolute', top: 1220, left: 60, right: 60 }}>
        <Who who="You" text={s.you} at={you} />
        <Who who="Claude" text={s.claude} at={cl} />
      </div>
      <div style={{ position: 'absolute', top: 700, left: 60, right: 60, textAlign: 'center', opacity: pop }}>
        <div style={{ ...txt(210, 300), letterSpacing: '-0.05em', transform: `scale(${1.15 - 0.15 * pop})` }}>{s.num}</div>
        <div style={{ ...txt(42, 500, C.orange), marginTop: 14 }}>{s.label}</div>
      </div>
      <Sweep at={land - 4} />
    </AbsoluteFill>
  );
};

const Idea: React.FC = () => (
  <AbsoluteFill style={{ padding: '460px 60px 0' }}>
    <In at={0}><div style={{ ...txt(44, 500, C.muted), marginBottom: 30 }}>You have an idea:</div></In>
    <In at={sec(0.6)}><div style={{ ...txt(64, 500), marginBottom: 60 }}>{IDEA_QUOTE}</div></In>
    <In at={sec(1.8)}><div style={{ ...txt(76, 600, C.orange) }}>Here is how it becomes a video.</div></In>
    <Sweep at={sec(2.4)} />
  </AbsoluteFill>
);

const FilmPlays: React.FC = () => {
  const f = useCurrentFrame();
  const p = interpolate(f, [0, 8], [0, 1], { ...clamp, easing: easeOut });
  return (
    <AbsoluteFill>
      <In at={0} style={{ position: 'absolute', top: 410, left: 60, right: 60 }}>
        <div style={txt(56, 500)}>8 steps later: this film.</div>
      </In>
      <div style={{
        position: 'absolute', top: 520, left: (1080 - 506) / 2, width: 506, height: 900, borderRadius: 40, overflow: 'hidden',
        border: `3px solid ${C.line}`, transform: `scale(${0.92 + 0.08 * p})`, opacity: p, boxShadow: `0 0 120px rgba(78,112,255,0.35)`,
      }}>
        <OffthreadVideo src={staticFile('media/previz-v2-fast.mp4')} muted style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
      </div>
      <In at={8} style={{ position: 'absolute', top: 1440, left: 60, right: 60, textAlign: 'center' }}>
        <div style={txt(36, 500, C.muted)}>Previz v2, 22× speed. You are watching v3.</div>
      </In>
    </AbsoluteFill>
  );
};

const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const push = interpolate(f, [0, sec(3)], [1, 1.05]);
  return (
    <AbsoluteFill style={{ padding: '560px 60px 0', transform: `scale(${push})` }}>
      <In at={0}><div style={{ ...txt(76, 500, C.muted), marginBottom: 40 }}>Idea to video.</div></In>
      <In at={6}><div style={{ ...txt(140, 500, C.orange), letterSpacing: '-0.055em' }}>You direct.</div></In>
      <In at={12}><div style={{ ...txt(140, 500, C.blue), letterSpacing: '-0.055em' }}>Claude crafts.</div></In>
    </AbsoluteFill>
  );
};

export const Film: React.FC = () => (
  <AbsoluteFill style={{ background: `radial-gradient(120% 60% at 70% 0%, #0f1630 0%, ${C.midnight} 55%)` }}>
    <style>{fontFace}</style>
    <Audio src={staticFile('music.wav')} />
    <Sequence durationInFrames={sec(STEP0)}><Idea /></Sequence>
    {STEPS.map((s, i) => (
      <Sequence key={i} from={sec(stepStart(i))} durationInFrames={sec(STEPLEN)}><StepScene s={s} i={i} /></Sequence>
    ))}
    <Sequence from={sec(FILM)} durationInFrames={sec(END - FILM)}><FilmPlays /></Sequence>
    <Sequence from={sec(END)}><EndCard /></Sequence>
    <Sequence durationInFrames={sec(END)}><StepMap /></Sequence>
  </AbsoluteFill>
);

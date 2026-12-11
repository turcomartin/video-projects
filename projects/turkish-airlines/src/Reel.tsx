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

// continent name: hard cut in on the beat (excitement), on a white backing so routes pass behind it
const TITLE_TOP: Record<string, number> = {};
const Label: React.FC<{ from: number; to: number; text: string }> = ({ from, to, text }) => {
  const fr = useCurrentFrame();
  const pop = interpolate(fr, [f(from), f(from) + 3], [1.04, 1], clamp);
  const line = interpolate(fr, [f(from) + 2, f(from) + 10], [0, 1], { ...clamp, easing: EASE });
  if (fr < f(from) || fr >= f(to)) return null;
  const top = TITLE_TOP[text] ?? 1400;
  return (
    <div>
      <div style={{ position: 'absolute', left: 0, right: 0, top, display: 'flex', justifyContent: 'center', transform: `scale(${pop})` }}>
        <div style={{ fontFamily: 'Montserrat', fontWeight: 600, fontSize: 64, letterSpacing: '0.18em', color: INK, paddingLeft: '0.18em',
          background: 'rgba(255,255,255,0.72)', borderRadius: 18, padding: '6px 22px 6px 40px' }}>{text}</div>
      </div>
      <div style={{ position: 'absolute', top: top + 104, left: 540 - 60 * line, width: 120 * line, height: 6, background: RED, borderRadius: 3 }} />
    </div>
  );
};

// label layout: side away from the screen edge; above the dot near the title band; push down when two labels overlap
function place(cs: City[], t: number) {
  const band = [1330, 1560];          // where the continent title is
  const boxes: { x0: number; x1: number; y0: number; y1: number }[] = [];
  return [...cs].sort((a, b) => a.y - b.y).map((c) => {
    const left = c.x > 0.62; const w = c.name.length * 27; const x = c.x * 1080;
    const x0 = left ? x - 20 - w : x + 20; const x1 = x0 + w;
    let top = c.y * 1920 - 24;
    if (top + 56 > band[0] && top < band[1]) top = c.y * 1920 + (band[0] < 1000 ? 30 : -78);
    for (const b of boxes) if (x0 < b.x1 && x1 > b.x0 && top < b.y1 && top + 56 > b.y0) top = b.y1 + 6;
    boxes.push({ x0, x1, y0: top, y1: top + 56 });
    return { c, top, left };
  });
}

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
      {place(data.labels.filter((c) => c.front && c.x > 0.02 && c.x < 0.98 && c.y > 0.08 && c.y < 0.92), t).map(({ c, top, left }) => {
        const u = interpolate(c.age, [0, 0.3], [0, 1], { ...clamp, easing: EASE });
        return (
          <div key={c.name} style={{ position: 'absolute', top, left: left ? undefined : c.x * 1080 + 20, right: left ? (1 - c.x) * 1080 + 20 : undefined,
            fontFamily: 'Montserrat', fontWeight: 600, fontSize: 46, color: INK, opacity: u * out, filter: `blur(${(1 - u) * 6}px)`,
            textShadow: '0 0 10px #fff, 0 0 20px #fff, 0 0 4px #fff', whiteSpace: 'nowrap' }}>{c.name}</div>
        );
      })}
    </AbsoluteFill>
  );
};

// 0-1.2 s: boarding pass on red; TO field flips like a departure board; 1.2 s: the camera dives into IST
const CODES: [string, string][] = [['LHR', 'London'], ['CDG', 'Paris'], ['FCO', 'Rome'], ['DXB', 'Dubai'], ['HND', 'Tokyo'],
  ['SIN', 'Singapore'], ['SYD', 'Sydney'], ['CAI', 'Cairo'], ['LOS', 'Lagos'], ['NBO', 'Nairobi'], ['CPT', 'Cape Town'],
  ['JFK', 'New York'], ['MEX', 'Mexico City'], ['LAX', 'Los Angeles'], ['GRU', 'São Paulo']];
const FLIP = 4;                                   // frames per code
const DOT_Y = 960;                                // the IST dot sits on the screen center = the globe's Istanbul dot

const Flap: React.FC<{ ch: string; k: number; age: number }> = ({ ch, k, age }) => {
  const u = Math.min(1, Math.max(0, (age - k * 0.6) / 2.4));      // each cell flips a little after the one before
  return (
    <div style={{ width: 118, height: 150, borderRadius: 12, background: INK, color: 'white', position: 'relative', overflow: 'hidden',
      display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Montserrat', fontWeight: 600, fontSize: 104 }}>
      <div style={{ transform: `scaleY(${0.25 + 0.75 * u})` }}>{ch}</div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 74, height: 3, background: 'rgba(0,0,0,0.55)' }} />
    </div>
  );
};

const BoardingPass: React.FC = () => {
  const fr = useCurrentFrame(); const t = fr / 30;
  const slide = interpolate(fr, [0, 10], [600, 0], { ...clamp, easing: Easing.out(Easing.back(1.3)) });
  const dive = interpolate(t, [T.space, T.space + 0.5], [1, 9], { ...clamp, easing: Easing.in(Easing.cubic) });
  const op = interpolate(t, [T.space + 0.18, T.space + 0.45], [1, 0], clamp);
  const bg = interpolate(t, [T.space, T.space + 0.3], [1, 0], clamp);
  if (op <= 0) return null;
  const ff = Math.min(fr, 30);   // the flaps settle before the dive at 1.2 s
  const i = Math.floor(Math.max(0, ff - 6) / FLIP) % CODES.length; const age = fr >= 30 ? FLIP : Math.max(0, ff - 6) % FLIP;
  const [code, city] = CODES[i];
  const label: React.CSSProperties = { fontFamily: 'Montserrat', fontWeight: 600, fontSize: 26, letterSpacing: '0.22em', color: '#8a93a6' };
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 90% 70% at 50% 42%, #d8142c 0%, ${RED} 55%, #9e0014 100%)`, opacity: bg }} />
      <AbsoluteFill style={{ opacity: op, transform: `translateY(${slide}px) scale(${dive})`, transformOrigin: `540px ${DOT_Y}px`, filter: `blur(${(dive - 1) * 1.2}px)` }}>
        <div style={{ position: 'absolute', left: 110, top: 200, width: 860, height: 1420, background: 'white', borderRadius: 40,
          boxShadow: '0 40px 90px rgba(60,0,10,0.35)' }} />
        {/* perforation: two notches and a dashed line */}
        <div style={{ position: 'absolute', left: 80, top: 1215, width: 60, height: 60, borderRadius: 30, background: RED, opacity: bg }} />
        <div style={{ position: 'absolute', left: 940, top: 1215, width: 60, height: 60, borderRadius: 30, background: RED, opacity: bg }} />
        <div style={{ position: 'absolute', left: 170, top: 1244, width: 740, borderTop: '3px dashed #d5dae3' }} />
        <div style={{ position: 'absolute', left: 0, right: 0, top: 300, display: 'flex', justifyContent: 'center' }}>
          <Img src={staticFile('logo-horizontal-color.png')} style={{ width: 540 }} />
        </div>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 500, textAlign: 'center', ...label }}>BOARDING PASS</div>
        <div style={{ position: 'absolute', left: 190, top: 610, ...label, fontSize: 24 }}>PASSENGER</div>
        <div style={{ position: 'absolute', left: 190, top: 645, fontFamily: 'Montserrat', fontWeight: 600, fontSize: 64, color: INK }}>YOU</div>
        <div style={{ position: 'absolute', right: 190, top: 610, ...label, fontSize: 24, textAlign: 'right' }}>CLASS</div>
        <div style={{ position: 'absolute', right: 190, top: 645, fontFamily: 'Montserrat', fontWeight: 600, fontSize: 64, color: INK }}>ANY</div>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 860, textAlign: 'center', ...label }}>FROM</div>
        <div style={{ position: 'absolute', left: 540 - 22, top: DOT_Y - 22, width: 44, height: 44, borderRadius: 22, background: RED }} />
        <div style={{ position: 'absolute', left: 0, right: 0, top: 990, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 600, fontSize: 170, color: INK, lineHeight: 1, letterSpacing: '0.02em' }}>IST</div>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 1165, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 400, fontSize: 40, color: INK }}>Istanbul</div>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 1290, textAlign: 'center', ...label }}>TO</div>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 1335, display: 'flex', justifyContent: 'center', gap: 14 }}>
          {code.split('').map((ch, k) => <Flap key={k} ch={ch} k={k} age={age} />)}
        </div>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 1505, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 400, fontSize: 40, color: INK }}>{city}</div>
      </AbsoluteFill>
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
  const logo = interpolate(fr, [0, 9], [0.6, 1], { ...clamp, easing: EASE });
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 90% 70% at 50% 42%, #d8142c 0%, ${RED} 55%, #9e0014 100%)` }}>
      <AbsoluteFill style={{ transform: `scale(${push})` }}>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 600, display: 'flex', justifyContent: 'center', opacity: logo, transform: `scale(${1.04 - 0.04 * logo})` }}>
          <Img src={staticFile('logo-vertical-white.png')} style={{ width: 500 }} />
        </div>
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
  const flash = interpolate(fr, [f(T.hit), f(T.hit) + 1, f(T.hit) + 3, f(T.hit) + 9], [0, 0.45, 0.4, 0], clamp);   // the hit: a light flash
  const pull = interpolate(fr, [f(T.hit), f(T.globeEnd)], [1, 0.9], { ...clamp, easing: Easing.out(Easing.cubic) });   // pull back after the hit
  const glow = interpolate(fr, [f(T.hit), f(T.hit) + 2, f(T.hit) + 18], [0, 1, 0], clamp);       // and a red glow on the routes
  return (
    <AbsoluteFill style={{ background: '#f2f4f7' }}>
      <style>{fontCss}</style>
      <Sequence from={f(T.space)} durationInFrames={f(T.globeEnd) - f(T.space)}>
        <AbsoluteFill style={{ transform: `scale(${pull})` }}>
        <OffthreadVideo src={staticFile('globe3.mp4')} muted />
        {glow > 0 && (
          <AbsoluteFill style={{ opacity: glow, mixBlendMode: 'multiply', filter: 'blur(9px) saturate(1.6)' }}>
            <OffthreadVideo src={staticFile('globe3.mp4')} muted />
          </AbsoluteFill>
        )}
        </AbsoluteFill>
      </Sequence>
      <Sequence from={0} durationInFrames={f(T.globeEnd)}>
        <BoardingPass />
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

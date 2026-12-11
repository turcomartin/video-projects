import React from 'react';
import {
  AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame,
} from 'remotion';
import { IDEA_QUOTE, STEPS } from './data';
import { C, END, FILM, FONT, MONO, STEP0, STEPLEN, easeInOut, easeOut, sec, stepStart } from './theme';

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
const W = 1080, H = 1920;

const fontFace = `
@font-face {
  font-family: 'Work Sans';
  src: url('${staticFile('fonts/WorkSans-Variable.ttf')}') format('truetype');
  font-weight: 100 900;
}`;

const txt = (size: number, weight = 500, color: string = C.ink): React.CSSProperties => ({
  fontFamily: FONT, fontSize: size, fontWeight: weight, color, letterSpacing: '-0.03em', lineHeight: 1.1,
});

const ramp = (f: number, a: number, b: number, ease = easeOut) => interpolate(f, [a, b], [0, 1], { ...clamp, easing: ease });

/** Blur-to-sharp entrance. */
const In: React.FC<{ at: number; style?: React.CSSProperties; children: React.ReactNode }> = ({ at, style, children }) => {
  const f = useCurrentFrame();
  const p = ramp(f, at, at + 8);
  return (
    <div style={{ opacity: p, filter: `blur(${(1 - p) * 14}px)`, transform: `translateY(${(1 - p) * 30}px)`, ...style }}>
      {children}
    </div>
  );
};

/** Big word that slams in (scale down from 1.6, fast). */
const Slam: React.FC<{ at: number; style?: React.CSSProperties; children: React.ReactNode }> = ({ at, style, children }) => {
  const f = useCurrentFrame();
  const p = ramp(f, at, at + 6);
  return <div style={{ opacity: p, transform: `scale(${1.6 - 0.6 * p})`, filter: `blur(${(1 - p) * 8}px)`, ...style }}>{children}</div>;
};

// ---------- Camera: keyframes in world coordinates (centre x, y and zoom). Same frame twice = hard cut.
type Key = { f: number; x: number; y: number; z: number };
const camAt = (f: number, keys: Key[]) => {
  if (f <= keys[0].f) return keys[0];
  for (let i = keys.length - 1; i >= 0; i--) {
    if (f >= keys[i].f) {
      const a = keys[i], b = keys[i + 1];
      if (!b || b.f === a.f) return a;
      const t = easeInOut(Math.min(1, (f - a.f) / (b.f - a.f)));
      // zoom moves in log space so a push feels even
      const z = Math.exp(Math.log(a.z) + (Math.log(b.z) - Math.log(a.z)) * t);
      return { f, x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t, z };
    }
  }
  return keys[0];
};

const World: React.FC<{ keys: Key[]; w: number; h: number; children: React.ReactNode; style?: React.CSSProperties }> = ({
  keys, w, h, children, style,
}) => {
  const f = useCurrentFrame();
  const c = camAt(f, keys), p = camAt(f - 1, keys);
  // motion blur from screen-space speed (no blur across a hard cut)
  const cut = keys.some((k, i) => i > 0 && k.f === keys[i - 1].f && k.f === f);
  const speed = cut ? 0 : Math.hypot((c.x - p.x) * c.z, (c.y - p.y) * c.z) + Math.abs(Math.log(c.z / p.z)) * 900;
  return (
    <div style={{
      position: 'absolute', left: 0, top: 0, width: w, height: h, transformOrigin: '0 0',
      transform: `translate(${W / 2 - c.x * c.z}px, ${H / 2 - c.y * c.z}px) scale(${c.z})`,
      filter: `blur(${Math.min(10, speed / 14) / c.z}px)`, ...style,
    }}>{children}</div>
  );
};

// ---------- Overlays shared by all steps (the step map, the step title, the You / Claude captions)
const MAP_L = 110, MAP_R = 970, MAP_Y = 300;
const sx = (i: number) => MAP_L + ((MAP_R - MAP_L) * i) / (STEPS.length - 1);

const StepMap: React.FC = () => {
  const f = useCurrentFrame();
  const show = interpolate(f, [sec(STEP0 - 0.4), sec(STEP0)], [0, 1], clamp);
  let pos = 0;
  STEPS.forEach((_, i) => {
    if (i > 0) pos += interpolate(f, [sec(stepStart(i)), sec(stepStart(i) + 0.35)], [0, 1], { ...clamp, easing: easeInOut });
  });
  // step 8: the map flies to the centre with every station lit, then goes back up for the film
  const hero = ramp(f, sec(stepStart(7) + 2.7), sec(stepStart(7) + 3.2), easeInOut) - ramp(f, sec(FILM), sec(FILM + 0.4), easeInOut);
  const lit = ramp(f, sec(stepStart(7) + 3.2), sec(stepStart(7) + 3.6));
  const x = sx(0) + (sx(1) - sx(0)) * pos;
  return (
    <div style={{
      position: 'absolute', inset: 0, opacity: show,
      transform: `translateY(${hero * 560}px) scale(${1 + hero * 0.12})`, transformOrigin: '540px 300px',
    }}>
      <div style={{ position: 'absolute', top: MAP_Y - 3, left: MAP_L, width: MAP_R - MAP_L, height: 6, background: C.line, borderRadius: 3 }} />
      <div style={{ position: 'absolute', top: MAP_Y - 3, left: MAP_L, width: x - MAP_L, height: 6, background: C.blue, borderRadius: 3, boxShadow: lit ? `0 0 ${30 * lit}px ${C.blue}` : undefined }} />
      {STEPS.map((s, i) => {
        const reached = pos >= i - 0.02;
        const current = Math.round(pos) === i && lit < 0.5;
        return (
          <React.Fragment key={s.station}>
            <div style={{
              position: 'absolute', left: sx(i) - 13, top: MAP_Y - 13, width: 26, height: 26, borderRadius: 13,
              background: reached ? C.blue : C.midnight, border: `4px solid ${reached ? C.blue : C.line}`,
              transform: `scale(${1 + 0.4 * lit})`,
            }} />
            <div style={{
              ...txt(24, current || lit > 0.5 ? 600 : 500, current || lit > 0.5 ? C.ink : reached ? C.muted : '#4a5263'), letterSpacing: 0,
              position: 'absolute', top: MAP_Y + 28, left: sx(i) - 70, width: 140, textAlign: 'center',
            }}>{s.station}</div>
          </React.Fragment>
        );
      })}
      <div style={{
        position: 'absolute', left: x - 22, top: MAP_Y - 22, width: 44, height: 44, borderRadius: 22,
        background: C.orange, boxShadow: `0 0 40px ${C.orange}`, opacity: 1 - lit,
      }} />
      <div style={{ ...txt(64, 600), position: 'absolute', top: MAP_Y + 110, left: 0, right: 0, textAlign: 'center', opacity: lit * (1 - ramp(f, sec(FILM), sec(FILM + 0.3))) }}>
        8 steps. One video.
      </div>
    </div>
  );
};

const Scrims: React.FC = () => (
  <>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: 560, background: `linear-gradient(${C.midnight} 55%, transparent)` }} />
    <div style={{ position: 'absolute', left: 0, right: 0, top: 1180, height: 740, background: `linear-gradient(transparent, ${C.midnight} 30%)` }} />
  </>
);

// Subtitles: one line at a time, timed to the camera move that shows that part
// (Claude's work, or your decision). [who, frame in the step]
const SUBS: [('You' | 'Claude'), number][][] = [
  [['Claude', 2], ['You', 90]],
  [['Claude', 10], ['You', 86]],
  [['Claude', 10], ['You', 100]],
  [['Claude', 4], ['You', 76]],
  [['You', 4], ['Claude', 40]],
  [['You', 4], ['Claude', 38]],
  [['You', 4], ['Claude', 48]],
  [['Claude', 4], ['You', 70]],
];

/** Words light up one by one, as if read aloud (about 4 words per second, faster if the line is short on time). */
const Read: React.FC<{ text: string; from: number; to: number }> = ({ text, from, to }) => {
  const f = useCurrentFrame();
  const words = text.split(' ');
  const per = Math.max(3, Math.min(8, (to - from) / words.length));
  return (
    <>
      {words.map((w, k) => {
        const t = from + k * per;
        const on = ramp(f, t, t + 3);
        const now = f >= t && f < t + per;
        return (
          <span key={k} style={{
            color: on > 0.5 ? C.ink : '#5b6478', display: 'inline-block', marginRight: '0.28em',
            transform: `translateY(${now ? -3 : 0}px)`,
            textShadow: now ? '0 0 18px rgba(241,243,245,0.55)' : '0 2px 18px rgba(5,7,11,0.9)',
          }}>{w}</span>
        );
      })}
    </>
  );
};

const Subtitle: React.FC<{ i: number }> = ({ i }) => {
  const f = useCurrentFrame();
  const s = STEPS[i];
  const subs = SUBS[i];
  return (
    <>
      {subs.map(([who, at], k) => {
        const next = k + 1 < subs.length ? subs[k + 1][1] : sec(STEPLEN) - 2;
        const p = ramp(f, at, at + 6) * (1 - ramp(f, next - 4, next));
        return (
          <div key={who} style={{
            position: 'absolute', top: 1360, left: 80, right: 80, textAlign: 'center',
            opacity: p, transform: `translateY(${(1 - p) * 16}px)`, filter: `blur(${(1 - p) * 6}px)`,
            ...txt(40, 500), lineHeight: 1.3, textShadow: '0 2px 18px rgba(5,7,11,0.9)',
          }}>
            <span style={{ color: who === 'You' ? C.orange : C.blue, fontWeight: 700 }}>{who}: </span>
            <Read text={who === 'You' ? s.you : s.claude} from={at + 4} to={next - 6} />
          </div>
        );
      })}
    </>
  );
};

const StepFrame: React.FC<{ i: number; children: React.ReactNode }> = ({ i, children }) => {
  const s = STEPS[i];
  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      {children}
      <Scrims />
      <div style={{ position: 'absolute', top: 400, left: 60, right: 60 }}>
        <In at={-8}>
          <div style={{ ...txt(28, 500, C.blue), letterSpacing: 0, marginBottom: 10 }}>
            Step {i + 1} of 8 · <span style={{ fontFamily: MONO, fontSize: 26 }}>{s.skill}</span>
          </div>
          <div style={txt(64, 600)}>{s.title}</div>
        </In>
      </div>
      <Subtitle i={i} />
    </AbsoluteFill>
  );
};

/** Text that sits in screen space between the title and the captions. */
const Mid: React.FC<{ top?: number; children: React.ReactNode }> = ({ top = 1020, children }) => (
  <div style={{ position: 'absolute', top, left: 60, right: 60, textAlign: 'center' }}>{children}</div>
);

// ---------- Step 1: the card file. Track down the lines, pull back, stamp.
const CARD = [
  ['IDEA', 'Idea to video, step by step.'],
  ['FEELING', 'This is a serious tool.'],
  ['IMAGE', 'The step map.'],
  ['SOUND', 'Text only for now.'],
  ['ARC', '50 s. 8 steps, 5 s each.'],
  ['MOOD', 'Keynote, bright reveal.'],
  ['NEVER', 'No fake screens.'],
  ['APPROVED', '“I approve the new ARC”'],
];
const ly = (i: number) => 150 + i * 80 + 40;
const S1: React.FC = () => {
  const f = useCurrentFrame();
  const keys: Key[] = [{ f: 0, x: 250, y: ly(0), z: 2.6 }];
  CARD.forEach((_, i) => { if (i > 0) keys.push({ f: 16 + i * 10, x: 250, y: ly(i), z: 2.6 }); });
  keys.push({ f: 96, x: 250, y: ly(7), z: 2.6 }, { f: 112, x: 500, y: 580, z: 0.98 });
  const stamp = ramp(f, 112, 118);
  return (
    <StepFrame i={0}>
      <World keys={keys} w={1000} h={1100}>
        <div style={{ position: 'absolute', inset: 0, background: '#0c0e12', border: `2px solid ${C.line}`, borderRadius: 24 }}>
          <div style={{ height: 80, borderBottom: `2px solid ${C.line}`, display: 'flex', alignItems: 'center', padding: '0 30px', gap: 14 }}>
            {[0, 1, 2].map((k) => <div key={k} style={{ width: 18, height: 18, borderRadius: 9, background: C.line }} />)}
            <div style={{ fontFamily: MONO, fontSize: 28, color: C.muted, marginLeft: 20 }}>projects/making-of-series/DIRECTOR.md</div>
          </div>
          {CARD.map(([k, v], i) => {
            const on = f >= (i === 0 ? 0 : 16 + i * 10) - 2;
            return (
              <div key={k} style={{ position: 'absolute', top: ly(i) - 40, left: 40, height: 80, display: 'flex', alignItems: 'center', fontFamily: MONO, fontSize: 36 }}>
                <span style={{ color: C.orange, width: 230 }}>{k}:</span>
                <span style={{ color: on ? C.ink : '#3a4253' }}>{v}</span>
              </div>
            );
          })}
          <div style={{ position: 'absolute', top: 830, left: 40, fontFamily: MONO, fontSize: 30, color: C.pass, opacity: ramp(f, 108, 112) }}>
            $ check_director_card.py → PASS
          </div>
        </div>
      </World>
      <div style={{
        position: 'absolute', top: 760, left: 0, right: 0, display: 'flex', justifyContent: 'center',
        opacity: stamp, transform: `rotate(-8deg) scale(${1.8 - 0.8 * stamp})`,
      }}>
        <div style={{ ...txt(180, 700, C.pass), border: `12px solid ${C.pass}`, borderRadius: 30, padding: '10px 50px', background: 'rgba(5,7,11,0.7)' }}>PASS</div>
      </div>
    </StepFrame>
  );
};

// ---------- Step 2: the method table floats in 3D; truck up the rows, strike the slow ones.
const ROWS = [['Remotion edit', '8–8.5', '~5 min'], ['Screen recording', '6–7', '30+ min'], ['3D studio set', '~8', '1–2 h']];
const ry = (i: number) => 130 + i * 170 + 85;
const S2: React.FC = () => {
  const f = useCurrentFrame();
  const keys: Key[] = [
    { f: 0, x: 520, y: ry(2), z: 1.7 }, { f: 40, x: 520, y: ry(2), z: 1.7 },
    { f: 52, x: 520, y: ry(1), z: 1.7 }, { f: 78, x: 520, y: ry(1), z: 1.7 },
    { f: 90, x: 520, y: ry(0), z: 2.0 }, { f: 104, x: 520, y: ry(0), z: 2.0 }, { f: 118, x: 520, y: 380, z: 1.0 },
  ];
  const tilt = 1 - ramp(f, 60, 118, easeInOut);
  const strike = [0, ramp(f, 60, 72), ramp(f, 26, 38)];
  return (
    <StepFrame i={1}>
      <AbsoluteFill style={{ perspective: 1600 }}>
        <World keys={keys} w={1040} h={680}>
          <div style={{ position: 'absolute', inset: 0, transform: `rotateY(${-26 * tilt}deg) rotateX(${12 * tilt}deg) rotateZ(${-4 * tilt}deg)`, background: '#0c0e12', border: `2px solid ${C.line}`, borderRadius: 24 }}>
            {['Method', 'Ceiling', 'Per fix'].map((h, k) => (
              <div key={h} style={{ ...txt(32, 500, C.muted), position: 'absolute', top: 50, left: [40, 560, 800][k] }}>{h}</div>
            ))}
            {ROWS.map((r, i) => {
              const hi = i === 0 && f > 88;
              return (
                <div key={r[0]} style={{ position: 'absolute', top: ry(i) - 85, left: 0, right: 0, height: 170, borderTop: `2px solid ${C.line}`, background: hi ? 'rgba(78,112,255,0.3)' : 'transparent' }}>
                  {r.map((c, k) => (
                    <div key={k} style={{ ...txt(48, hi ? 600 : 400, hi ? C.ink : C.muted), position: 'absolute', top: 56, left: [40, 560, 800][k] }}>{c}</div>
                  ))}
                  <div style={{ position: 'absolute', top: 82, left: 30, height: 6, width: `${strike[i] * 94}%`, background: C.orange }} />
                </div>
              );
            })}
          </div>
        </World>
      </AbsoluteFill>
      <Mid top={990}><Slam at={112}><span style={txt(110, 600, C.orange)}>5 min</span> <span style={txt(48, 500)}>per fix</span></Slam></Mid>
    </StepFrame>
  );
};

// ---------- Step 3: the real audio analysis. Zoom into the hit line, whip to the second hit, pull out.
const S3: React.FC = () => {
  const keys: Key[] = [
    { f: 0, x: 770, y: 495, z: 0.7 }, { f: 16, x: 770, y: 495, z: 0.7 },
    { f: 40, x: 206, y: 560, z: 4.2 }, { f: 66, x: 206, y: 560, z: 4.2 },
    { f: 80, x: 1146, y: 560, z: 4.2 }, { f: 96, x: 1146, y: 560, z: 4.2 }, { f: 112, x: 770, y: 495, z: 0.7 },
  ];
  const f = useCurrentFrame();
  const tag: React.CSSProperties = { ...txt(44, 600, C.midnight), background: C.orange, display: 'inline-block', padding: '10px 24px', borderRadius: 14 };
  return (
    <StepFrame i={2}>
      <AbsoluteFill style={{ background: '#ffffff' }} />
      <World keys={keys} w={1540} h={990}>
        <Img src={staticFile('media/audio-v3.png')} style={{ width: 1540, height: 990 }} />
      </World>
      <Mid top={1040}><div style={{ ...tag, opacity: ramp(f, 40, 46) * (1 - ramp(f, 66, 70)) }}>hit at 3 s: onset 0.24 frames</div></Mid>
      <Mid top={1040}><div style={{ ...tag, opacity: ramp(f, 82, 88) * (1 - ramp(f, 98, 102)) }}>hit at 43 s: onset 0.24 frames</div></Mid>
      <Mid top={940}><Slam at={108}><div style={{ ...txt(120, 700, C.midnight), background: C.pass, display: 'inline-block', padding: '6px 34px', borderRadius: 20 }}>0 FAIL</div></Slam></Mid>
    </StepFrame>
  );
};

// ---------- Step 4: one previz frame, pull back to the whole contact sheet, the note slams in.
const S4: React.FC = () => {
  const f = useCurrentFrame();
  const keys: Key[] = [
    { f: 0, x: 6 * 360 + 180, y: 320, z: 3.0 }, { f: 20, x: 6 * 360 + 180, y: 320, z: 3.0 }, { f: 78, x: 1800, y: 1600, z: 0.3 },
  ];
  const words = '“I want to show how someone else can go from an idea to a video”'.split(' ');
  const scrim = ramp(f, 78, 86);
  return (
    <StepFrame i={3}>
      <World keys={keys} w={3600} h={3200}><Img src={staticFile('media/contact-v3.jpg')} style={{ width: 3600, height: 3200 }} /></World>
      <AbsoluteFill style={{ background: `rgba(5,7,11,${0.7 * scrim})` }} />
      <Mid top={700}>
        <div style={{ ...txt(30, 500, C.muted), opacity: ramp(f, 24, 30) * (1 - scrim), marginBottom: 20 }}>previz v3: one frame per second</div>
        <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '6px 18px' }}>
          {words.map((w, k) => (
            <Slam key={k} at={82 + k * 2}><span style={txt(68, 600, C.orange)}>{w}</span></Slam>
          ))}
        </div>
        <div style={{ ...txt(34, 500, C.muted), opacity: ramp(f, 112, 118), marginTop: 26 }}>Your note on previz v1. A story note goes back to the card.</div>
      </Mid>
    </StepFrame>
  );
};

// ---------- Step 5: real frames race by on tilted strips; the frame counter runs.
const S5: React.FC = () => {
  const f = useCurrentFrame();
  const n = Math.round(interpolate(f, [6, 96], [0, 2700], { ...clamp, easing: easeInOut }));
  return (
    <StepFrame i={4}>
      <AbsoluteFill style={{ transform: 'rotate(-12deg) scale(1.35)', opacity: 0.55 }}>
        {[0, 1, 2].map((r) => {
          const off = (f * (26 + r * 14)) % (25 * 236);
          return (
            <div key={r} style={{ position: 'absolute', top: 420 + r * 420, left: r % 2 ? -5000 + off : -off, display: 'flex', gap: 20 }}>
              {[...Array(50)].map((_, k) => (
                <Img key={k} src={staticFile(`media/strip/s${String(((k + r * 7) % 25) + 1).padStart(2, '0')}.jpg`)} style={{ width: 216, height: 384, borderRadius: 14, flex: 'none' }} />
              ))}
            </div>
          );
        })}
      </AbsoluteFill>
      <Mid top={700}>
        <div style={{ ...txt(200, 300), fontVariantNumeric: 'tabular-nums', letterSpacing: '-0.05em', opacity: 1 - ramp(f, 100, 104) }}>{n}</div>
        <div style={{ ...txt(40, 500, C.muted), opacity: 1 - ramp(f, 100, 104) }}>frames rendered</div>
      </Mid>
      <Mid top={720}>
        <Slam at={104}><div style={txt(220, 600, C.orange)}>96 s</div></Slam>
        <In at={110}><div style={txt(44, 500)}>to render 90 s of previz</div></In>
      </Mid>
    </StepFrame>
  );
};

// ---------- Step 6: one real frame, hard punch-ins down to the pixels, real numbers.
const S6: React.FC = () => {
  const f = useCurrentFrame();
  const keys: Key[] = [
    { f: 0, x: 540, y: 960, z: 1.0 }, { f: 38, x: 540, y: 960, z: 1.0 },
    { f: 38, x: 540, y: 820, z: 2.2 }, { f: 76, x: 540, y: 820, z: 2.2 },
    { f: 76, x: 430, y: 800, z: 6.0 }, { f: 150, x: 430, y: 800, z: 6.4 },
  ];
  const read = f < 38 ? 'clip 22.2 %' : f < 76 ? 'p99 239' : 'white 0.1 %';
  const flash = Math.max(...[38, 76].map((c) => interpolate(f, [c, c + 5], [1, 0], clamp)));
  return (
    <StepFrame i={5}>
      <World keys={keys} w={1080} h={1920}>
        <Img src={staticFile('media/measure-frame.png')} style={{ width: 1080, height: 1920, imageRendering: 'pixelated' }} />
      </World>
      <AbsoluteFill style={{ border: `${10 * flash}px solid ${C.orange}` }} />
      <Mid top={1120}>
        <div style={{ display: 'inline-block', fontFamily: MONO, fontSize: 52, color: C.ink, background: 'rgba(5,7,11,0.85)', border: `2px solid ${C.orange}`, borderRadius: 16, padding: '10px 28px', opacity: f < 104 ? 1 : 0 }}>{read}</div>
      </Mid>
      <Mid top={860}>
        <Slam at={104}><div style={{ ...txt(64, 600), background: 'rgba(5,7,11,0.85)', display: 'inline-block', padding: '14px 30px', borderRadius: 18 }}>white 0.1 %: <span style={{ color: C.pass }}>no lost detail</span></div></Slam>
      </Mid>
    </StepFrame>
  );
};

// ---------- Step 7: 8 critic cards are dealt; whip between three; they stack into one list.
const ROLES = ['Creative director', 'CG supervisor', 'Anatomy and realism', 'Continuity editor', 'Colorist', 'Brand and product', 'Sound designer', 'Scroll-test viewer'];
const card = (k: number) => ({ x: 20 + (k % 4) * 280, y: 200 + Math.floor(k / 4) * 400 });
const S7: React.FC = () => {
  const f = useCurrentFrame();
  const at = (k: number, z: number) => ({ x: card(k).x + 120, y: card(k).y + 160, z });
  const keys: Key[] = [
    { f: 0, x: 560, y: 560, z: 0.95 }, { f: 40, x: 560, y: 560, z: 0.95 },
    { f: 50, ...at(0, 2.2) }, { f: 62, ...at(0, 2.2) },
    { f: 72, ...at(6, 2.2) }, { f: 84, ...at(6, 2.2) },
    { f: 94, ...at(3, 2.2) }, { f: 100, ...at(3, 2.2) },
    { f: 112, x: 560, y: 560, z: 0.95 },
  ];
  const stack = ramp(f, 112, 124, easeInOut);
  return (
    <StepFrame i={6}>
      <World keys={keys} w={1120} h={1200}>
        {ROLES.map((r, k) => {
          const d = ramp(f, k * 4, k * 4 + 12);
          const p = card(k);
          const tx = p.x + (440 - p.x) * stack, ty = p.y + (380 - p.y) * stack + k * 14 * stack;
          return (
            <div key={r} style={{
              position: 'absolute', left: tx, top: ty + (1 - d) * 900, width: 240, height: 320, borderRadius: 22,
              background: '#0f1422', border: `3px solid ${k % 2 ? C.blue : C.line}`, padding: 22,
              transform: `rotate(${(1 - d) * (k % 2 ? 20 : -20) + (1 - stack) * (k - 3.5) * 1.5}deg)`, opacity: d,
            }}>
              <div style={{ ...txt(22, 600, C.blue), letterSpacing: 0 }}>critic {k + 1}</div>
              <div style={{ ...txt(34, 600), marginTop: 14 }}>{r}</div>
              <div style={{ ...txt(20, 400, C.muted), marginTop: 18, letterSpacing: 0 }}>score · ceiling · 5 fixes</div>
            </div>
          );
        })}
      </World>
      <Mid top={1060}><Slam at={124}><div style={txt(64, 600)}>8 critics → <span style={{ color: C.orange }}>1 fix list</span></div></Slam></Mid>
    </StepFrame>
  );
};

// ---------- Step 8: pull out from PASS; the step map flies to the centre (in StepMap).
const S8: React.FC = () => {
  const f = useCurrentFrame();
  const keys: Key[] = [{ f: 0, x: 120, y: 330, z: 3.6 }, { f: 34, x: 120, y: 330, z: 3.6 }, { f: 76, x: 450, y: 200, z: 0.9 }];
  const fade = 1 - ramp(f, 76, 90);
  return (
    <StepFrame i={7}>
      <div style={{ opacity: fade }}>
        <World keys={keys} w={900} h={420}>
          <div style={{ position: 'absolute', inset: 0, background: '#0c0e12', border: `2px solid ${C.line}`, borderRadius: 22, padding: '40px 44px', fontFamily: MONO, fontSize: 34, lineHeight: 1.9 }}>
            <div style={{ color: C.orange }}>$ python3 check_assets.py --fetch</div>
            <div style={{ color: C.muted }}>11 entries in ASSETS.md</div>
            <div style={{ color: C.pass, fontWeight: 700 }}>PASS</div>
          </div>
        </World>
      </div>
    </StepFrame>
  );
};

const SCENES = [S1, S2, S3, S4, S5, S6, S7, S8];

const Idea: React.FC = () => (
  <AbsoluteFill style={{ padding: '460px 60px 0' }}>
    <In at={0}><div style={{ ...txt(44, 500, C.muted), marginBottom: 30 }}>You have an idea:</div></In>
    <In at={sec(0.6)}><div style={{ ...txt(64, 500), marginBottom: 60 }}>{IDEA_QUOTE}</div></In>
    <In at={sec(1.8)}><div style={{ ...txt(76, 600, C.orange) }}>Here is how it becomes a video.</div></In>
  </AbsoluteFill>
);

const FilmPlays: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 0, 8);
  return (
    <AbsoluteFill>
      <div style={{
        position: 'absolute', top: 470, left: (1080 - 506) / 2, width: 506, height: 900, borderRadius: 40, overflow: 'hidden',
        border: `3px solid ${C.line}`, transform: `scale(${0.92 + 0.08 * p})`, opacity: p, boxShadow: `0 0 120px rgba(78,112,255,0.35)`,
      }}>
        <OffthreadVideo src={staticFile('media/previz-v2-fast.mp4')} muted style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
      </div>
      <In at={8} style={{ position: 'absolute', top: 1400, left: 60, right: 60, textAlign: 'center' }}>
        <div style={txt(36, 500, C.muted)}>Previz v2, 22× speed. You are watching v4.</div>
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
    {SCENES.map((S, i) => (
      <Sequence key={i} from={sec(stepStart(i))} durationInFrames={sec(STEPLEN)}><S /></Sequence>
    ))}
    <Sequence from={sec(FILM)} durationInFrames={sec(END - FILM)}><FilmPlays /></Sequence>
    <Sequence from={sec(END)}><EndCard /></Sequence>
    <Sequence durationInFrames={sec(END)}><StepMap /></Sequence>
  </AbsoluteFill>
);

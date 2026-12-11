import React from 'react';
import {
  AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame,
} from 'remotion';
import { CHAPTERS, Chapter, MOSAIC, Media, PASS_WALL, SKILLS } from './data';
import { C, CHLEN, END, FONT, MONO, PART, PROOF, chStart, easeOut, sec } from './theme';

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;

const fontFace = `
@font-face {
  font-family: 'Work Sans';
  src: url('${staticFile('fonts/WorkSans-Variable.ttf')}') format('truetype');
  font-weight: 100 900;
}`;

/** Blur-to-sharp entrance (keynote look). `at` is a frame in the parent sequence. */
const In: React.FC<{ at: number; out?: number; style?: React.CSSProperties; children: React.ReactNode }> = ({
  at, out, style, children,
}) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [at, at + 14], [0, 1], { ...clamp, easing: easeOut });
  const q = out === undefined ? 0 : interpolate(f, [out, out + 8], [0, 1], clamp);
  return (
    <div style={{
      opacity: p * (1 - q), filter: `blur(${(1 - p) * 14 + q * 10}px)`,
      transform: `translateY(${(1 - p) * 30}px) scale(${1.04 - 0.04 * p})`, ...style,
    }}>{children}</div>
  );
};

const txt = (size: number, weight = 500, color: string = C.ink): React.CSSProperties => ({
  fontFamily: FONT, fontSize: size, fontWeight: weight, color, letterSpacing: '-0.03em', lineHeight: 1.08,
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

/** Persistent skill list (the IMAGE line): each skill lights up when its chapter's tick plays. */
const skillTimes = (): Record<string, number> => {
  const t: Record<string, number> = {};
  CHAPTERS.forEach((c, i) => c.skills.forEach((s, k) => { t[s] = sec(chStart(i) + 8 + k * 0.5); }));
  return t;
};
const ST = skillTimes();

const SkillBar: React.FC = () => {
  const f = useCurrentFrame();
  const n = SKILLS.filter((s) => f >= ST[s]).length;
  const show = interpolate(f, [sec(4.6), sec(5.2)], [0, 1], clamp);
  return (
    <div style={{ position: 'absolute', top: 230, left: 60, right: 60, opacity: show }}>
      <div style={{ ...txt(26, 500, C.muted), marginBottom: 14 }}>
        Skills <span style={{ color: C.ink }}>{n}</span> / 7
      </div>
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10 }}>
        {SKILLS.map((s) => {
          const p = interpolate(f, [ST[s], ST[s] + 10], [0, 1], { ...clamp, easing: easeOut });
          const flash = interpolate(f, [ST[s], ST[s] + 20], [1, 0], clamp);
          return (
            <div key={s} style={{
              ...txt(24, 500, p > 0.5 ? C.ink : '#3a4253'), fontFamily: MONO, letterSpacing: 0,
              padding: '8px 14px', borderRadius: 999,
              border: `2px solid ${p > 0.5 ? C.blue : '#1b1f27'}`,
              background: `rgba(78,112,255,${0.12 * p + 0.5 * flash * p})`,
              transform: `scale(${1 + 0.08 * flash * p})`,
            }}>{s}</div>
          );
        })}
      </div>
    </div>
  );
};

/** One line of output, as printed. */
const Term: React.FC<{ lines: string[]; hi?: number; at: number }> = ({ lines, hi, at }) => {
  const f = useCurrentFrame();
  return (
    <div style={{
      background: 'rgba(12,14,18,0.92)', border: `2px solid ${C.line}`, borderRadius: 22, padding: '28px 30px',
      fontFamily: MONO, fontSize: 27, lineHeight: 1.5, color: C.muted,
    }}>
      {lines.map((l, i) => {
        const t = at + i * 8;
        const o = interpolate(f, [t, t + 4], [0, 1], clamp);
        const isHi = i === hi && f > t + 6;
        return (
          <div key={i} style={{
            opacity: o, whiteSpace: 'pre', color: i === 0 ? C.orange : isHi ? C.ink : C.muted,
            background: isHi ? 'rgba(78,112,255,0.35)' : 'transparent', borderRadius: 6,
          }}>{l}</div>
        );
      })}
    </div>
  );
};

const MediaBox: React.FC<{ m: Media; at: number }> = ({ m, at }) => {
  const f = useCurrentFrame();
  const zoom = interpolate(f, [0, sec(CHLEN)], [1.0, 1.08]);
  const box: React.CSSProperties = {
    position: 'relative', width: 960, height: 560, borderRadius: 36, overflow: 'hidden',
    border: `2px solid ${C.line}`, background: C.panel, margin: '0 auto',
  };
  const fill: React.CSSProperties = { width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${zoom})` };
  if (m.kind === 'img') return <div style={box}><Img src={staticFile(m.src)} style={fill} /></div>;
  if (m.kind === 'video') {
    return <div style={box}><OffthreadVideo src={staticFile(m.src)} muted style={fill} /></div>;
  }
  if (m.kind === 'split') {
    const wipe = interpolate(f, [at + 20, at + 50], [100, 50], { ...clamp, easing: easeOut });
    return (
      <div style={box}>
        <OffthreadVideo src={staticFile(m.a)} muted style={{ ...fill, position: 'absolute' }} />
        <div style={{ position: 'absolute', inset: 0, clipPath: `inset(0 0 0 ${wipe}%)` }}>
          <OffthreadVideo src={staticFile(m.b)} muted style={fill} />
        </div>
        <div style={{ position: 'absolute', top: 0, bottom: 0, left: `${wipe}%`, width: 4, background: C.ink }} />
        <div style={{ ...txt(24, 600), position: 'absolute', bottom: 22, left: 18, padding: '6px 12px', borderRadius: 10, background: 'rgba(5,7,11,0.75)' }}>{m.la}</div>
        <div style={{ ...txt(24, 600), position: 'absolute', bottom: 22, right: 18, padding: '6px 12px', borderRadius: 10, background: 'rgba(78,112,255,0.85)', opacity: wipe < 60 ? 1 : 0 }}>{m.lb}</div>
      </div>
    );
  }
  if (m.kind === 'term') {
    return (
      <div style={{ ...box, display: 'flex', alignItems: 'center', padding: 0 }}>
        {m.bg && <Img src={staticFile(m.bg)} style={{ ...fill, position: 'absolute', inset: 0, opacity: 0.45 }} />}
        <div style={{ position: 'relative', width: '100%', padding: 24 }}><Term lines={m.lines} hi={m.hi} at={at} /></div>
      </div>
    );
  }
  return (
    <div style={{ ...box, display: 'flex', flexDirection: 'column', justifyContent: 'center', padding: 60, background: '#0c0e12' }}>
      <In at={at}><div style={{ ...txt(58, 600), marginBottom: 36 }}>{m.title}</div></In>
      {m.lines.map((l, i) => (
        <In key={i} at={at + 10 + i * 8}><div style={{ ...txt(36, 400, C.muted), marginBottom: 18 }}>{l}</div></In>
      ))}
      {m.foot && <In at={at + 40}><div style={{ fontFamily: MONO, fontSize: 26, color: C.blue, marginTop: 28 }}>{m.foot}</div></In>}
    </div>
  );
};

const Who: React.FC<{ who: 'You' | 'Claude'; text: string; at: number }> = ({ who, text, at }) => (
  <In at={at} style={{ display: 'flex', gap: 22, alignItems: 'flex-start', marginBottom: 26 }}>
    <div style={{
      ...txt(28, 600, who === 'You' ? C.midnight : '#fff'), padding: '8px 18px', borderRadius: 999, flex: 'none',
      background: who === 'You' ? C.orange : C.blue, letterSpacing: 0,
    }}>{who}</div>
    <div style={{ ...txt(40, 500), paddingTop: 2 }}>{text}</div>
  </In>
);

const ChapterScene: React.FC<{ c: Chapter; i: number }> = ({ c, i }) => {
  const f = useCurrentFrame();
  const you = sec(PART.you), cl = sec(PART.claude), land = sec(PART.land);
  // Problem: big in the middle for 2 s, then it moves up as a header.
  const up = interpolate(f, [you - 8, you + 6], [0, 1], { ...clamp, easing: easeOut });
  const dim = interpolate(f, [land - 6, land + 4], [0, 1], clamp);
  const pop = interpolate(f, [land, land + 10], [0, 1], { ...clamp, easing: easeOut });
  return (
    <AbsoluteFill>
      <div style={{ position: 'absolute', left: 60, right: 60, top: interpolate(up, [0, 1], [760, 420]) }}>
        <In at={-10}>
          <div style={{ ...txt(26, 500, C.blue), marginBottom: 14, letterSpacing: 0 }}>
            Chapter {i + 1} · {c.date} · {c.pr}
          </div>
          <div style={{ ...txt(interpolate(up, [0, 1], [92, 54]), 500) }}>{c.problem}</div>
        </In>
      </div>
      {/* picture */}
      <div style={{ position: 'absolute', top: 580, left: 60, right: 60, opacity: interpolate(f, [you, you + 10], [0, 1], clamp) * (1 - 0.85 * dim) }}>
        <MediaBox m={c.media} at={you + 6} />
      </div>
      {/* you / Claude, under the picture, inside the safe zone */}
      <div style={{ position: 'absolute', top: 1170, left: 60, right: 60, opacity: 1 - dim }}>
        <Who who="You" text={c.you} at={you + 8} />
        <Who who="Claude" text={c.claude} at={cl} />
      </div>
      {/* proof number */}
      <div style={{ position: 'absolute', top: 700, left: 60, right: 60, textAlign: 'center', opacity: pop }}>
        <div style={{ ...txt(220, 300), letterSpacing: '-0.05em', transform: `scale(${1.15 - 0.15 * pop})` }}>{c.num}</div>
        <div style={{ ...txt(44, 500, C.orange), marginTop: 18 }}>{c.label}</div>
      </div>
      <Sweep at={land - 4} />
    </AbsoluteFill>
  );
};

const Open: React.FC = () => {
  const words = ['A director.', 'A 3D artist.', 'A sound designer.', 'A critic.'];
  const at = [sec(0.3), sec(1.0), sec(1.5), sec(2.0)];
  const f = useCurrentFrame();
  const strike = interpolate(f, [sec(3.0), sec(3.4)], [0, 1], { ...clamp, easing: easeOut });
  return (
    <AbsoluteFill style={{ padding: '420px 60px 0' }}>
      <In at={0}><div style={{ ...txt(40, 500, C.muted), marginBottom: 30 }}>A film needs a crew:</div></In>
      {words.map((w, k) => (
        <In key={w} at={at[k]}>
          <div style={{ ...txt(96, 500), marginBottom: 8, position: 'relative', opacity: 1 - 0.55 * strike }}>
            {w}
            <div style={{ position: 'absolute', left: 0, top: '55%', height: 6, background: C.orange, width: `${strike * 100}%` }} />
          </div>
        </In>
      ))}
      <In at={sec(3.0)}><div style={{ ...txt(96, 600, C.orange), marginTop: 60 }}>I had one prompt.</div></In>
      <Sweep at={sec(3.6)} />
    </AbsoluteFill>
  );
};

const ProofScene: React.FC = () => {
  const f = useCurrentFrame();
  const wallOut = interpolate(f, [sec(3.8), sec(4.2)], [1, 0], clamp);
  return (
    <AbsoluteFill>
      <div style={{ position: 'absolute', top: 500, left: 60, right: 60, opacity: wallOut }}>
        <In at={0}><div style={{ ...txt(72, 500), marginBottom: 40 }}>Every step is checked.</div></In>
        {PASS_WALL.map(([cmd, res], k) => (
          <In key={cmd} at={8 + k * 8}>
            <div style={{
              display: 'flex', justifyContent: 'space-between', fontFamily: MONO, fontSize: 32, padding: '22px 26px',
              border: `2px solid ${C.line}`, borderRadius: 16, marginBottom: 14, background: '#0c0e12',
            }}>
              <span style={{ color: C.muted }}>{cmd}</span>
              <span style={{ color: res === 'measured' ? C.ink : '#6be39a', fontWeight: 700 }}>{res}</span>
            </div>
          </In>
        ))}
      </div>
      <div style={{ position: 'absolute', top: 470, left: 60, right: 60, display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 14 }}>
        {MOSAIC.map((m, k) => {
          const t = sec(4 + k * 0.5);
          const p = interpolate(f, [t, t + 10], [0, 1], { ...clamp, easing: easeOut });
          const st: React.CSSProperties = { width: '100%', height: '100%', objectFit: 'cover' };
          return (
            <div key={m.label} style={{ opacity: p, transform: `translateY(${(1 - p) * 60}px)`, position: 'relative' }}>
              <div style={{ height: 400, borderRadius: 18, overflow: 'hidden', border: `2px solid ${C.line}` }}>
                {m.video ? <OffthreadVideo src={staticFile(m.src)} muted style={{ ...st, filter: m.blur ? 'blur(14px)' : undefined }} /> : <Img src={staticFile(m.src)} style={{ ...st, filter: m.blur ? 'blur(14px)' : undefined }} />}
              </div>
              <div style={{ ...txt(22, 500, C.muted), marginTop: 8, letterSpacing: 0 }}>{m.label}</div>
            </div>
          );
        })}
      </div>
      <In at={sec(7.5)} style={{ position: 'absolute', top: 1400, left: 60, right: 60 }}>
        <div style={{ ...txt(48, 500) }}>8 films. 11 pull requests. 7 days.</div>
      </In>
    </AbsoluteFill>
  );
};

const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const push = interpolate(f, [0, sec(5)], [1, 1.04]);
  return (
    <AbsoluteFill style={{ padding: '640px 60px 0', transform: `scale(${push})` }}>
      <In at={0}><div style={{ ...txt(140, 500, C.orange), letterSpacing: '-0.055em' }}>You direct.</div></In>
      <In at={12}><div style={{ ...txt(140, 500, C.blue), letterSpacing: '-0.055em' }}>Claude crafts.</div></In>
      <In at={30}><div style={{ ...txt(40, 400, C.muted), marginTop: 50 }}>How we built an AI video studio, one film at a time.</div></In>
    </AbsoluteFill>
  );
};

export const Film: React.FC = () => (
  <AbsoluteFill style={{ background: `radial-gradient(120% 60% at 70% 0%, #0f1630 0%, ${C.midnight} 55%)` }}>
    <style>{fontFace}</style>
    <Audio src={staticFile('music.wav')} />
    <Sequence durationInFrames={sec(5)}><Open /></Sequence>
    {CHAPTERS.map((c, i) => (
      <Sequence key={i} from={sec(chStart(i))} durationInFrames={sec(CHLEN)}><ChapterScene c={c} i={i} /></Sequence>
    ))}
    <Sequence from={sec(PROOF)} durationInFrames={sec(END - PROOF)}><ProofScene /></Sequence>
    <Sequence from={sec(END)}><EndCard /></Sequence>
    <Sequence durationInFrames={sec(END)}><SkillBar /></Sequence>
  </AbsoluteFill>
);

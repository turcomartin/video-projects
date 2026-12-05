import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Img,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
} from 'remotion';
import { C, FONT, T, TOTAL, easeInOut, easeOut, sec } from './theme';
import { Glow, Headline, Label, Reveal, gradientText } from './ui';

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;

const fontFace = [500, 600]
  .map(
    (w) => `
@font-face {
  font-family: 'Poppins';
  src: url('${staticFile(`fonts/poppins-${w}.woff2`)}') format('woff2');
  font-weight: ${w};
}`,
  )
  .join('\n');


/* All on-screen text, per language. Lines come from openkx.ai (en) and openkx.ai (es). */
type Lang = 'en' | 'es';
const COPY = {
  en: {
    intro: 'Introducing.',
    tagline: ['Knowledge', 'that performs.'],
    statement: { size: 104, a: ['Hours of training'], b: ['don’t mean growth.'] },
    phone: { size: 80, lines: ['A different experience'], grad: ['for every person.'] },
    desktop: ['All in', 'one place.'],
    cards: ['Personalize the experience', 'Activate your AI Coach', 'Measure progress'],
    end: ['From course', 'to result.'],
    cta: 'Request a demo ↗',
    shots: 'shots/',
  },
  es: {
    intro: 'Presentamos.',
    tagline: ['Conocimiento', 'que rinde.'],
    statement: { size: 88, a: ['Las horas cursadas'], b: ['no significan', 'crecimiento.'] },
    phone: { size: 76, lines: ['Una experiencia', 'diferente para'], grad: ['cada persona.'] },
    desktop: ['Todo en un', 'solo lugar.'],
    cards: ['Personaliza la experiencia', 'Activa tu Coach AI', 'Mide la evolución'],
    end: ['Del curso', 'al resultado.'],
    cta: 'Solicitar demo ↗',
    shots: 'shots/es/',
  },
};
type Copy = (typeof COPY)['en'];
const lines = (l: string[]) => l.map((x, i) => <React.Fragment key={i}>{i > 0 && <br />}{x}</React.Fragment>);

/* 0 - 2.5 s: "Introducing." on black */
const Intro: React.FC<{ c: Copy }> = ({ c }) => (
  <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
    <Reveal at={12} dur={30} out={sec(2.5) - 12}>
      <Headline size={120} style={{ fontWeight: 500 }}>
        {c.intro}
      </Headline>
    </Reveal>
  </AbsoluteFill>
);

/* 2.5 - 6 s: light sweep reveals the logo, then the tagline */
const NameReveal: React.FC<{ c: Copy }> = ({ c }) => {
  const f = useCurrentFrame();
  const sweep = interpolate(f, [0, 26], [-20, 120], { ...clamp, easing: easeInOut });
  const lineOpacity = interpolate(f, [0, 6, 22, 34], [0, 1, 1, 0], clamp);
  const out = interpolate(f, [sec(3.5) - 12, sec(3.5)], [1, 0], clamp);
  const mask = `linear-gradient(90deg, #000 ${sweep - 15}%, transparent ${sweep}%)`;
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', opacity: out }}>
      <Glow color={C.violet} size={1000} opacity={0.4 * interpolate(f, [10, 40], [0, 1], clamp)} y="46%" />
      <div style={{ WebkitMaskImage: mask, maskImage: mask, transform: `scale(${1 + f * 0.0006})`, marginTop: -120 }}>
        <Img src={staticFile('logo.png')} style={{ width: 860, display: 'block' }} />
      </div>
      <div
        style={{
          position: 'absolute',
          top: '46%',
          left: `${sweep}%`,
          width: 260,
          height: 4,
          marginLeft: -260,
          borderRadius: 4,
          background: `linear-gradient(90deg, transparent, ${C.ink})`,
          boxShadow: `0 0 30px 8px ${C.violet}`,
          opacity: lineOpacity,
        }}
      />
      <div style={{ position: 'absolute', top: 1060, width: '100%' }}>
        <Reveal at={28}>
          <Headline size={96} style={{ ...gradientText, paddingBottom: 14 }}>
            {lines(c.tagline)}
          </Headline>
        </Reveal>
      </div>
    </AbsoluteFill>
  );
};

/* 6 - 9 s: statement, line by line on the beat, then black */
const Statement: React.FC<{ c: Copy }> = ({ c }) => {
  const f = useCurrentFrame();
  const out = interpolate(f, [sec(2.5), sec(2.8)], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', opacity: out }}>
      <Reveal at={0}>
        <Headline size={c.statement.size}>{lines(c.statement.a)}</Headline>
      </Reveal>
      <Reveal at={30}>
        <Headline size={c.statement.size} style={{ color: C.lilac }}>
          {lines(c.statement.b)}
        </Headline>
      </Reveal>
    </AbsoluteFill>
  );
};

/* Generic phone frame (no brand details) */
const Phone: React.FC<{ scroll: number; shots: string }> = ({ scroll, shots }) => {
  const W = 640;
  const H = 1350;
  const bezel = 18;
  const screenW = W - bezel * 2;
  return (
    <div
      style={{
        width: W,
        height: H,
        borderRadius: 100,
        padding: bezel,
        background: 'linear-gradient(145deg, #3a3f4a, #0c0e12 40%, #1b1f27)',
        boxShadow: `0 0 0 2px #50566280, 0 60px 160px #000, 0 0 120px ${C.violet}66`,
      }}
    >
      <div style={{ width: screenW, height: H - bezel * 2, borderRadius: 84, overflow: 'hidden', position: 'relative', background: '#fff' }}>
        <Img src={staticFile(`${shots}mobile-full.png`)} style={{ width: screenW, transform: `translateY(${-scroll}px)` }} />
        <div style={{ position: 'absolute', top: 22, left: '50%', width: 22, height: 22, marginLeft: -11, borderRadius: 11, background: '#000' }} />
      </div>
    </div>
  );
};

/* 9 - 15 s: hero phone rises out of the dark */
const PhoneHero: React.FC<{ c: Copy }> = ({ c }) => {
  const f = useCurrentFrame();
  const rise = interpolate(f, [0, 45], [0, 1], { ...clamp, easing: easeOut });
  const scroll = interpolate(f, [40, sec(6)], [0, 3600], { ...clamp, easing: easeInOut });
  const flash = interpolate(f, [0, 3, 18], [0, 0.55, 0], clamp);
  const out = interpolate(f, [sec(6) - 10, sec(6)], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <Glow color={C.violet} size={1400} y="62%" opacity={0.6 * rise} />
      <Glow color={C.cyan} size={700} x="72%" y="82%" opacity={0.22 * rise} />
      <div style={{ position: 'absolute', top: 250, width: '100%' }}>
        <Reveal at={14}>
          <Headline size={c.phone.size}>
            {lines(c.phone.lines)}
            <br />
            <span style={gradientText}>{lines(c.phone.grad)}</span>
          </Headline>
        </Reveal>
      </div>
      <div style={{ position: 'absolute', top: 560, left: 220, perspective: 1600 }}>
        <div
          style={{
            transform: `translateY(${(1 - rise) * 900}px) rotateX(${(1 - rise) * 28}deg) scale(${0.9 + rise * 0.1})`,
            transformOrigin: '50% 0%',
          }}
        >
          <Phone scroll={scroll} shots={c.shots} />
        </div>
      </div>
      <AbsoluteFill style={{ background: C.ink, opacity: flash, mixBlendMode: 'overlay' }} />
    </AbsoluteFill>
  );
};

/* 15 - 19 s: app screens from the site's demo, one per 1.5 s */

const Desktop: React.FC<{ c: Copy }> = ({ c }) => {
  const f = useCurrentFrame();
  const cards = ['app-1', 'app-3', 'app-4'].map((n, i) => ({ src: `${c.shots}${n}.png`, label: c.cards[i] }));
  const step = 45; // 3 beats
  const pos = interpolate(f, [0, step, step + 18, 2 * step, 2 * step + 18], [0, 0, 1, 1, 2], { ...clamp, easing: easeInOut });
  const enter = interpolate(f, [0, 24], [0, 1], { ...clamp, easing: easeOut });
  const out = interpolate(f, [sec(4) - 10, sec(4)], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ opacity: out * enter }}>
      <Glow color={C.violet} size={1300} y="52%" opacity={0.4} />
      <div style={{ position: 'absolute', top: 250, width: '100%' }}>
        <Reveal at={0}>
          <Headline size={96}>
            {lines(c.desktop)}
          </Headline>
        </Reveal>
      </div>
      <div style={{ position: 'absolute', inset: 0, perspective: 2000 }}>
        {cards.map((c, i) => {
          const d = i - pos; // 0 = centered
          const W = 940;
          const H = (W * 910) / 1482 + 44;
          return (
            <div
              key={c.src}
              style={{
                position: 'absolute',
                left: (1080 - W) / 2,
                top: 760,
                width: W,
                height: H,
                transform: `translateX(${d * 1000}px) translateZ(${-Math.abs(d) * 400}px) rotateY(${-d * 22}deg) translateY(${(1 - enter) * 120}px)`,
                opacity: interpolate(Math.abs(d), [0, 1], [1, 0.25], clamp),
                borderRadius: 22,
                overflow: 'hidden',
                background: C.midnight,
                boxShadow: `0 0 0 2px #2a3150, 0 50px 120px #000, 0 0 90px ${C.violet}40`,
              }}
            >
              <div style={{ height: 44, display: 'flex', alignItems: 'center', gap: 10, paddingLeft: 20, background: '#141a2a' }}>
                {[0, 1, 2].map((k) => (
                  <span key={k} style={{ width: 13, height: 13, borderRadius: 7, background: '#333b55' }} />
                ))}
              </div>
              <Img src={staticFile(c.src)} style={{ width: W, display: 'block' }} />
            </div>
          );
        })}
      </div>
      <div style={{ position: 'absolute', top: 1400, width: '100%' }}>
        {cards.map((c, i) => (
          <div key={c.label} style={{ position: 'absolute', width: '100%', opacity: interpolate(Math.abs(i - pos), [0, 0.4], [1, 0], clamp) }}>
            <Label style={{ color: C.ink }}>{c.label}</Label>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

/* 19 - 22 s: end card */
const EndCard: React.FC<{ c: Copy }> = ({ c }) => {
  const f = useCurrentFrame();
  const glow = interpolate(f, [0, 30], [0, 1], { ...clamp, easing: easeOut });
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
      <Glow color={C.violet} size={1100} y="44%" opacity={0.35 * glow} />
      <Reveal at={0}>
        <Img src={staticFile('logo.png')} style={{ width: 620, display: 'block', margin: '0 auto 90px' }} />
      </Reveal>
      <Reveal at={6}>
        <Headline size={92}>
          {c.end[0]}
          <br />
          <span style={gradientText}>{c.end[1]}</span>
        </Headline>
      </Reveal>
      <Reveal at={14}>
        <Label style={{ marginTop: 50, letterSpacing: '0.16em' }}>openkx.ai</Label>
      </Reveal>
      <Reveal at={30}>
        <div
          style={{
            marginTop: 80,
            padding: '26px 56px',
            borderRadius: 999,
            background: C.violet,
            boxShadow: `0 0 60px ${C.violet}88`,
            fontFamily: FONT,
            fontSize: 40,
            fontWeight: 600,
            color: '#fff',
          }}
        >
          {c.cta}
        </div>
      </Reveal>
    </AbsoluteFill>
  );
};

export const Reel: React.FC<{ lang?: Lang }> = ({ lang = 'en' }) => {
  const c = COPY[lang];
  return (
  <AbsoluteFill style={{ background: C.black }}>
    <style>{fontFace}</style>
    <Audio src={staticFile('music.wav')} />
    <Sequence from={T.intro} durationInFrames={T.name - T.intro}>
      <Intro c={c} />
    </Sequence>
    <Sequence from={T.name} durationInFrames={T.statement - T.name}>
      <NameReveal c={c} />
    </Sequence>
    <Sequence from={T.statement} durationInFrames={T.phone - T.statement}>
      <Statement c={c} />
    </Sequence>
    <Sequence from={T.phone} durationInFrames={T.desktop - T.phone}>
      <PhoneHero c={c} />
    </Sequence>
    <Sequence from={T.desktop} durationInFrames={T.end - T.desktop}>
      <Desktop c={c} />
    </Sequence>
    <Sequence from={T.end} durationInFrames={TOTAL - T.end}>
      <EndCard c={c} />
    </Sequence>
  </AbsoluteFill>
);
};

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

const fontFace = `
@font-face {
  font-family: 'Work Sans';
  src: url('${staticFile('fonts/WorkSans-Variable.ttf')}') format('truetype');
  font-weight: 100 900;
}`;

/* 0 - 2.5 s: "Introducing." on black */
const Intro: React.FC = () => (
  <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
    <Reveal at={12} dur={30} out={sec(2.5) - 12}>
      <Headline size={120} style={{ fontWeight: 500 }}>
        Introducing.
      </Headline>
    </Reveal>
  </AbsoluteFill>
);

/* 2.5 - 6 s: light sweep reveals the name */
const NameReveal: React.FC = () => {
  const f = useCurrentFrame();
  const sweep = interpolate(f, [0, 26], [-20, 120], { ...clamp, easing: easeInOut });
  const lineOpacity = interpolate(f, [0, 6, 22, 34], [0, 1, 1, 0], clamp);
  const out = interpolate(f, [sec(3.5) - 12, sec(3.5)], [1, 0], clamp);
  const mask = `linear-gradient(90deg, #000 ${sweep - 15}%, transparent ${sweep}%)`;
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', opacity: out }}>
      <Glow color={C.blue} size={900} opacity={0.35 * interpolate(f, [10, 40], [0, 1], clamp)} y="46%" />
      <div style={{ WebkitMaskImage: mask, maskImage: mask, transform: `scale(${1 + f * 0.0006})` }}>
        <Headline size={150}>Martín</Headline>
        <Headline size={150} style={{ ...gradientText, paddingBottom: 12 }}>
          Rodríguez
          <br />
          Turco
        </Headline>
      </div>
      <div
        style={{
          position: 'absolute',
          top: '50%',
          left: `${sweep}%`,
          width: 260,
          height: 4,
          marginLeft: -260,
          borderRadius: 4,
          background: `linear-gradient(90deg, transparent, ${C.ink})`,
          boxShadow: `0 0 30px 8px ${C.blue}`,
          opacity: lineOpacity,
        }}
      />
      <div style={{ position: 'absolute', top: 1280 }}>
        <Reveal at={30}>
          <Label>AI Engineer · Founder</Label>
        </Reveal>
      </div>
    </AbsoluteFill>
  );
};

/* 6 - 9 s: statement, word by word on the beat, then black */
const Statement: React.FC = () => {
  const f = useCurrentFrame();
  const out = interpolate(f, [sec(2.5), sec(2.8)], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', opacity: out }}>
      <Reveal at={0}>
        <Headline size={130}>From prototype</Headline>
      </Reveal>
      <Reveal at={30}>
        <Headline size={130} style={{ color: C.orange }}>
          to production.
        </Headline>
      </Reveal>
    </AbsoluteFill>
  );
};

/* Generic phone frame (no brand details) */
const Phone: React.FC<{ scroll: number }> = ({ scroll }) => {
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
        boxShadow: `0 0 0 2px #50566280, 0 60px 160px #000, 0 0 120px ${C.blue}55`,
      }}
    >
      <div style={{ width: screenW, height: H - bezel * 2, borderRadius: 84, overflow: 'hidden', position: 'relative', background: C.midnight }}>
        <Img src={staticFile('shots/mobile-full.png')} style={{ width: screenW, transform: `translateY(${-scroll}px)` }} />
        <div style={{ position: 'absolute', top: 22, left: '50%', width: 22, height: 22, marginLeft: -11, borderRadius: 11, background: '#000' }} />
      </div>
    </div>
  );
};

/* 9 - 15 s: hero phone rises out of the dark */
const PhoneHero: React.FC = () => {
  const f = useCurrentFrame();
  const rise = interpolate(f, [0, 45], [0, 1], { ...clamp, easing: easeOut });
  const scroll = interpolate(f, [40, sec(6)], [0, 2900], { ...clamp, easing: easeInOut });
  const flash = interpolate(f, [0, 3, 18], [0, 0.55, 0], clamp);
  const out = interpolate(f, [sec(6) - 10, sec(6)], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <Glow color={C.blue} size={1400} y="62%" opacity={0.55 * rise} />
      <Glow color={C.orange} size={700} x="70%" y="80%" opacity={0.25 * rise} />
      <div style={{ position: 'absolute', top: 250, width: '100%' }}>
        <Reveal at={14}>
          <Headline size={92}>
            A new home
            <br />
            <span style={gradientText}>for the work.</span>
          </Headline>
        </Reveal>
      </div>
      <div
        style={{
          position: 'absolute',
          top: 560,
          left: 220,
          perspective: 1600,
        }}
      >
        <div
          style={{
            transform: `translateY(${(1 - rise) * 900}px) rotateX(${(1 - rise) * 28}deg) scale(${0.9 + rise * 0.1})`,
            transformOrigin: '50% 0%',
          }}
        >
          <Phone scroll={scroll} />
        </div>
      </div>
      <AbsoluteFill style={{ background: C.ink, opacity: flash, mixBlendMode: 'overlay' }} />
    </AbsoluteFill>
  );
};

/* 15 - 19 s: desktop sections, one per 1.5 s */
const cards = [
  { src: 'shots/desktop-work.png', label: 'Selected work' },
  { src: 'shots/desktop-experience.png', label: 'Experience' },
  { src: 'shots/desktop-about.png', label: 'About' },
];

const Desktop: React.FC = () => {
  const f = useCurrentFrame();
  const step = 45; // 3 beats
  const pos = interpolate(f, [0, step, step + 18, 2 * step, 2 * step + 18], [0, 0, 1, 1, 2], { ...clamp, easing: easeInOut });
  const enter = interpolate(f, [0, 24], [0, 1], { ...clamp, easing: easeOut });
  const out = interpolate(f, [sec(4) - 10, sec(4)], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ opacity: out * enter }}>
      <Glow color={C.blue} size={1200} y="52%" opacity={0.35} />
      <div style={{ position: 'absolute', top: 250, width: '100%' }}>
        <Reveal at={0}>
          <Headline size={92}>
            Built for
            <br />
            every screen.
          </Headline>
        </Reveal>
      </div>
      <div style={{ position: 'absolute', inset: 0, perspective: 2000 }}>
        {cards.map((c, i) => {
          const d = i - pos; // 0 = centered
          const W = 940;
          const H = (W * 1800) / 2880 + 44;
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
                background: '#0b0f18',
                boxShadow: `0 0 0 2px #2a3140, 0 50px 120px #000`,
              }}
            >
              <div style={{ height: 44, display: 'flex', alignItems: 'center', gap: 10, paddingLeft: 20, background: '#11151f' }}>
                {[0, 1, 2].map((k) => (
                  <span key={k} style={{ width: 13, height: 13, borderRadius: 7, background: '#323a4a' }} />
                ))}
              </div>
              <Img src={staticFile(c.src)} style={{ width: W, display: 'block' }} />
            </div>
          );
        })}
      </div>
      <div style={{ position: 'absolute', top: 1430, width: '100%' }}>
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
const Symbol: React.FC = () => (
  <div style={{ position: 'relative', width: 150, height: 100 }}>
    <div style={{ position: 'absolute', left: 0, top: 0, width: 100, height: 100, borderRadius: 50, border: `12px solid ${C.blue}` }} />
    <div style={{ position: 'absolute', left: 50, top: 0, width: 100, height: 100, borderRadius: 50, border: `12px solid ${C.orange}` }} />
    <div style={{ position: 'absolute', left: 88, top: 38, width: 24, height: 24, borderRadius: 12, background: C.ink }} />
  </div>
);

const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const glow = interpolate(f, [0, 30], [0, 1], { ...clamp, easing: easeOut });
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
      <Glow color={C.blue} size={1000} y="44%" opacity={0.3 * glow} />
      <Reveal at={0}>
        <div style={{ display: 'flex', justifyContent: 'center', marginBottom: 70 }}>
          <Symbol />
        </div>
      </Reveal>
      <Reveal at={6}>
        <Headline size={84}>Martín Rodríguez Turco</Headline>
      </Reveal>
      <Reveal at={14}>
        <Label style={{ marginTop: 40, letterSpacing: '0.16em' }}>Senior AI Engineer · Founder of Cepstrum</Label>
      </Reveal>
      <Reveal at={30}>
        <div
          style={{
            marginTop: 90,
            padding: '26px 54px',
            borderRadius: 999,
            border: `2px solid ${C.orange}`,
            fontFamily: FONT,
            fontSize: 40,
            fontWeight: 550,
            color: C.orange,
          }}
        >
          Link in bio ↗
        </div>
      </Reveal>
    </AbsoluteFill>
  );
};

export const Reel: React.FC = () => (
  <AbsoluteFill style={{ background: C.black }}>
    <style>{fontFace}</style>
    <Audio src={staticFile('music.wav')} />
    <Sequence from={T.intro} durationInFrames={T.name - T.intro}>
      <Intro />
    </Sequence>
    <Sequence from={T.name} durationInFrames={T.statement - T.name}>
      <NameReveal />
    </Sequence>
    <Sequence from={T.statement} durationInFrames={T.phone - T.statement}>
      <Statement />
    </Sequence>
    <Sequence from={T.phone} durationInFrames={T.desktop - T.phone}>
      <PhoneHero />
    </Sequence>
    <Sequence from={T.desktop} durationInFrames={T.end - T.desktop}>
      <Desktop />
    </Sequence>
    <Sequence from={T.end} durationInFrames={TOTAL - T.end}>
      <EndCard />
    </Sequence>
  </AbsoluteFill>
);

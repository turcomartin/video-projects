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
import { Caption, Glow, Headline, Label, Reveal, gradientText } from './ui';

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;

const fontFace = `
@font-face {
  font-family: 'Work Sans';
  src: url('${staticFile('fonts/WorkSans-Variable.ttf')}') format('truetype');
  font-weight: 100 900;
}`;

/* 0 - 2.5 s: "les presento..." with a small native-style caption */
const Intro: React.FC = () => (
  <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
    <Reveal at={4} dur={20} out={sec(2.5) - 12}>
      <Caption size={38} style={{ marginBottom: 46, color: C.muted }}>
        bueno, arranquemos
      </Caption>
    </Reveal>
    <Reveal at={14} dur={30} out={sec(2.5) - 12}>
      <Headline size={124} style={{ fontWeight: 500 }}>
        les presento...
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
      <Glow color={C.pink} size={950} opacity={0.4 * interpolate(f, [10, 40], [0, 1], clamp)} y="46%" />
      <div style={{ WebkitMaskImage: mask, maskImage: mask, transform: `scale(${1 + f * 0.0006})` }}>
        <Headline size={190}>chiara</Headline>
        <Headline size={190} style={{ ...gradientText, paddingBottom: 16 }}>
          comini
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
          boxShadow: `0 0 30px 8px ${C.pink}`,
          opacity: lineOpacity,
        }}
      />
      <div style={{ position: 'absolute', top: 1250 }}>
        <Reveal at={30}>
          <Label>creadora de contenido · freelancer</Label>
        </Reveal>
      </div>
    </AbsoluteFill>
  );
};

/* 6 - 9 s: statement, line by line on the beat, then a short silence */
const Statement: React.FC = () => {
  const f = useCurrentFrame();
  const out = interpolate(f, [sec(2.5), sec(2.8)], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', opacity: out }}>
      <Reveal at={0}>
        <Headline size={124}>vlogs,</Headline>
      </Reveal>
      <Reveal at={15}>
        <Headline size={124}>skincare,</Headline>
      </Reveal>
      <Reveal at={30}>
        <Headline size={124} style={{ color: C.pink }}>
          y mucho mate!!!
        </Headline>
      </Reveal>
    </AbsoluteFill>
  );
};

/* Generic phone frame (no brand details) with a simple profile feed */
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
        background: 'linear-gradient(145deg, #4a3f43, #120d0f 40%, #261c1f)',
        boxShadow: `0 0 0 2px #6a5a6080, 0 60px 160px #000, 0 0 120px ${C.pink}55`,
      }}
    >
      <div style={{ width: screenW, height: H - bezel * 2, borderRadius: 84, overflow: 'hidden', position: 'relative', background: '#fff' }}>
        <div style={{ transform: `translateY(${-scroll}px)` }}>
          <div style={{ height: 290, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'flex-end', paddingBottom: 26 }}>
            <div
              style={{
                width: 128,
                height: 128,
                borderRadius: 64,
                padding: 5,
                background: `linear-gradient(135deg, ${C.pink}, ${C.peach})`,
              }}
            >
              <Img
                src={staticFile('covers/RRssFqC2HCI.jpg')}
                style={{ width: 118, height: 118, borderRadius: 59, objectFit: 'cover', objectPosition: '50% 18%', border: '4px solid #fff' }}
              />
            </div>
            <div style={{ fontFamily: FONT, fontSize: 30, fontWeight: 600, color: '#1a1416', marginTop: 16 }}>chiaracomini._</div>
          </div>
          <Img src={staticFile('covers/feed.jpg')} style={{ width: screenW, display: 'block' }} />
        </div>
        <div style={{ position: 'absolute', top: 22, left: '50%', width: 22, height: 22, marginLeft: -11, borderRadius: 11, background: '#000' }} />
      </div>
    </div>
  );
};

/* 9 - 15 s: hero phone rises out of the dark */
const PhoneHero: React.FC = () => {
  const f = useCurrentFrame();
  const rise = interpolate(f, [0, 45], [0, 1], { ...clamp, easing: easeOut });
  const scroll = interpolate(f, [40, sec(6)], [0, 560], { ...clamp, easing: easeInOut });
  const flash = interpolate(f, [0, 3, 18], [0, 0.55, 0], clamp);
  const out = interpolate(f, [sec(6) - 10, sec(6)], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <Glow color={C.pink} size={1400} y="62%" opacity={0.55 * rise} />
      <Glow color={C.peach} size={700} x="70%" y="80%" opacity={0.3 * rise} />
      <div style={{ position: 'absolute', top: 250, width: '100%' }}>
        <Reveal at={14}>
          <Headline size={92}>
            una semana
            <br />
            <span style={gradientText}>conmigo!!!</span>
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
          <Phone scroll={scroll} />
        </div>
      </div>
      <AbsoluteFill style={{ background: C.ink, opacity: flash, mixBlendMode: 'overlay' }} />
    </AbsoluteFill>
  );
};

/* 15 - 19 s: three of her reels slide in 3D, one per 1.5 s */
const cards = [
  { src: 'covers/T8l4LG1xigU.jpg', label: 'festivales' },
  { src: 'covers/I9Bvv6TVwUo.jpg', label: 'skincare' },
  { src: 'covers/glF-zoDkwFg.jpg', label: 'helado con mamá' },
];

const Reels: React.FC = () => {
  const f = useCurrentFrame();
  const step = 45; // 3 beats
  const pos = interpolate(f, [0, step, step + 18, 2 * step, 2 * step + 18], [0, 0, 1, 1, 2], { ...clamp, easing: easeInOut });
  const enter = interpolate(f, [0, 24], [0, 1], { ...clamp, easing: easeOut });
  const out = interpolate(f, [sec(4) - 10, sec(4)], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ opacity: out * enter }}>
      <Glow color={C.pink} size={1200} y="52%" opacity={0.35} />
      <div style={{ position: 'absolute', top: 250, width: '100%' }}>
        <Reveal at={0}>
          <Headline size={92}>
            todo me
            <br />
            <span style={gradientText}>fascina!!!</span>
          </Headline>
        </Reveal>
      </div>
      <div style={{ position: 'absolute', inset: 0, perspective: 2000 }}>
        {cards.map((c, i) => {
          const d = i - pos; // 0 = centered
          const W = 500;
          const H = (W * 16) / 9;
          return (
            <div
              key={c.src}
              style={{
                position: 'absolute',
                left: (1080 - W) / 2,
                top: 520,
                width: W,
                height: H,
                transform: `translateX(${d * 640}px) translateZ(${-Math.abs(d) * 400}px) rotateY(${-d * 24}deg) translateY(${(1 - enter) * 120}px)`,
                opacity: interpolate(Math.abs(d), [0, 1], [1, 0.3], clamp),
                borderRadius: 36,
                overflow: 'hidden',
                boxShadow: `0 0 0 2px #ffffff22, 0 50px 120px #000`,
              }}
            >
              <Img src={staticFile(c.src)} style={{ width: W, height: H, display: 'block', objectFit: 'cover' }} />
            </div>
          );
        })}
      </div>
      <div style={{ position: 'absolute', top: 1440, width: '100%' }}>
        {cards.map((c, i) => (
          <div key={c.label} style={{ position: 'absolute', width: '100%', opacity: interpolate(Math.abs(i - pos), [0, 0.4], [1, 0], clamp) }}>
            <Label style={{ color: C.ink, letterSpacing: '0.12em' }}>{c.label}</Label>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

/* 19 - 22 s: end card */
const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const glow = interpolate(f, [0, 30], [0, 1], { ...clamp, easing: easeOut });
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
      <Glow color={C.pink} size={1000} y="44%" opacity={0.32 * glow} />
      <Reveal at={0}>
        <div
          style={{
            width: 200,
            height: 200,
            borderRadius: 100,
            padding: 7,
            margin: '0 auto 64px',
            background: `linear-gradient(135deg, ${C.pink}, ${C.peach})`,
          }}
        >
          <Img
            src={staticFile('covers/RRssFqC2HCI.jpg')}
            style={{ width: 186, height: 186, borderRadius: 93, objectFit: 'cover', objectPosition: '50% 18%', border: `6px solid ${C.black}` }}
          />
        </div>
      </Reveal>
      <Reveal at={6}>
        <Headline size={110}>chiara comini</Headline>
      </Reveal>
      <Reveal at={14}>
        <Label style={{ marginTop: 40, letterSpacing: '0.12em' }}>instagram · tiktok · youtube</Label>
      </Reveal>
      <Reveal at={30}>
        <div
          style={{
            marginTop: 90,
            padding: '26px 54px',
            borderRadius: 999,
            border: `2px solid ${C.pink}`,
            fontFamily: FONT,
            fontSize: 44,
            fontWeight: 550,
            color: C.pink,
          }}
        >
          seguime @chiaracomini._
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
      <Reels />
    </Sequence>
    <Sequence from={T.end} durationInFrames={TOTAL - T.end}>
      <EndCard />
    </Sequence>
  </AbsoluteFill>
);

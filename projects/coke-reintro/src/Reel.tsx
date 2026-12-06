import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
} from 'remotion';
import { C, FONT, T, TOTAL, easeInOut, easeOut, sec } from './theme';
import { Glow, Headline, Label, Reveal, gradientText } from './ui';

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;

const fontFace = `
@font-face { font-family: 'Work Sans'; src: url('${staticFile('fonts/WorkSans-Variable.ttf')}') format('truetype'); font-weight: 100 900; }`;

/** The script logo: glyph "C" of the Loki Cola pack font (cocacola.ttf), saved as SVG. */
const Logo: React.FC<{ width: number; style?: React.CSSProperties }> = ({ width, style }) => (
  <div style={{ display: 'flex', justifyContent: 'center', ...style }}>
    <Img src={staticFile('logo.svg')} style={{ width }} />
  </div>
);

/* 0 - 2.5 s: "Introducing." then "Re-" pushes in */
const Intro: React.FC = () => {
  const f = useCurrentFrame();
  const re = interpolate(f, [40, 56], [0, 1], { ...clamp, easing: easeOut });
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
      <Reveal at={8} dur={26} out={sec(2.5) - 12}>
        <Headline size={116} style={{ fontWeight: 500, display: 'flex', justifyContent: 'center' }}>
          <span
            style={{
              display: 'inline-block',
              maxWidth: re * 200,
              overflow: 'hidden',
              whiteSpace: 'nowrap',
              color: C.red,
              filter: `blur(${(1 - re) * 12}px)`,
              opacity: re,
            }}
          >
            Re-
          </span>
          <span>{re > 0.5 ? 'introducing.' : 'Introducing.'}</span>
        </Headline>
      </Reveal>
    </AbsoluteFill>
  );
};

/* 2.5 - 6 s: light sweep reveals the logo */
const NameReveal: React.FC = () => {
  const f = useCurrentFrame();
  const sweep = interpolate(f, [0, 26], [-20, 120], { ...clamp, easing: easeInOut });
  const lineOpacity = interpolate(f, [0, 6, 22, 34], [0, 1, 1, 0], clamp);
  const out = interpolate(f, [sec(3.5) - 12, sec(3.5)], [1, 0], clamp);
  const mask = `linear-gradient(90deg, #000 ${sweep - 15}%, transparent ${sweep}%)`;
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', opacity: out }}>
      <Glow color={C.red} size={1000} opacity={0.45 * interpolate(f, [10, 40], [0, 1], clamp)} y="48%" />
      <div style={{ WebkitMaskImage: mask, maskImage: mask, transform: `scale(${1 + f * 0.0006})` }}>
        <Logo width={820} />
      </div>
      <div
        style={{
          position: 'absolute', top: '50%', left: `${sweep}%`, width: 260, height: 4, marginLeft: -260, borderRadius: 4,
          background: `linear-gradient(90deg, transparent, ${C.ink})`, boxShadow: `0 0 30px 8px ${C.red}`, opacity: lineOpacity,
        }}
      />
      <div style={{ position: 'absolute', top: 1240, width: '100%' }}>
        <Reveal at={30}>
          <Label>The all-new original.</Label>
        </Reveal>
      </div>
    </AbsoluteFill>
  );
};

/* 6 - 9 s: statement, on the beat, then black (silence before the hit) */
const Statement: React.FC = () => {
  const f = useCurrentFrame();
  const out = interpolate(f, [sec(2.5), sec(2.8)], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', opacity: out }}>
      <Reveal at={0}>
        <Headline size={130}>We changed</Headline>
      </Reveal>
      <Reveal at={30}>
        <Headline size={130} style={gradientText}>nothing.</Headline>
      </Reveal>
      <div style={{ position: 'absolute', top: 1250, width: '100%' }}>
        <Reveal at={52}>
          <Label>Not even the bottle.</Label>
        </Reveal>
      </div>
    </AbsoluteFill>
  );
};

/* Caption that enters and leaves at given local frames */
const Cap: React.FC<{ from: number; to: number; top: number; children: React.ReactNode }> = ({ from, to, top, children }) => (
  <div style={{ position: 'absolute', top, width: '100%' }}>
    <Reveal at={from} out={to - 12}>
      {children}
    </Reveal>
  </div>
);

/* 9 - 19 s: the 3D shot (Blender/Cycles), front view, then the crane up to the cap */
const BottleShot: React.FC = () => {
  const f = useCurrentFrame();
  const flash = interpolate(f, [0, 3, 18], [0, 0.35, 0], clamp);
  const crane = T.crane - T.bottle;
  const top = T.capTop - T.bottle;
  return (
    <AbsoluteFill>
      <OffthreadVideo src={staticFile('bottle.mp4')} style={{ width: 1080, height: 1920 }} muted />
      {/* soft vignette so text stays readable */}
      <AbsoluteFill style={{ background: 'linear-gradient(180deg, #000c 0%, #0000 26%, #0000 78%, #0009 100%)' }} />
      <Cap from={14} to={sec(3)} top={250}>
        <Headline size={96}>
          Now in <span style={gradientText}>glass.</span>
        </Headline>
      </Cap>
      <Cap from={sec(3)} to={crane} top={250}>
        <Headline size={96}>Like in 1915.</Headline>
        <Label style={{ marginTop: 28 }}>And every year since.</Label>
      </Cap>
      <Cap from={top} to={sec(10) + 20} top={250}>
        <Headline size={96}>
          The <span style={gradientText}>cap.</span>
        </Headline>
      </Cap>
      <Cap from={top + 15} to={sec(10) + 20} top={1440}>
        <Label style={{ color: C.ink }}>21 crimps. Hand-counted.</Label>
        <Label style={{ marginTop: 18 }}>Twist-off? Never heard of her.</Label>
      </Cap>
      <AbsoluteFill style={{ background: C.ink, opacity: flash, mixBlendMode: 'overlay' }} />
    </AbsoluteFill>
  );
};

/* 19 - 22 s: end card over the cap, darkened */
const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const bg = interpolate(f, [0, 20], [1, 0.22], { ...clamp, easing: easeOut });
  const blur = interpolate(f, [0, 20], [0, 18], clamp);
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
      <Img
        src={staticFile('cap-top.png')}
        style={{ position: 'absolute', width: 1080, height: 1920, opacity: bg, filter: `blur(${blur}px)`, transform: `scale(${1 + f * 0.0015})` }}
      />
      <Glow color={C.red} size={1000} y="44%" opacity={0.3 * (1 - bg)} />
      <Reveal at={6}>
        <Logo width={700} style={{ marginBottom: 34 }} />
      </Reveal>
      <Reveal at={14}>
        <Headline size={84} style={{ marginTop: 10 }}>Re-introduced.</Headline>
      </Reveal>
      <Reveal at={22}>
        <Label style={{ marginTop: 36, letterSpacing: '0.16em' }}>Available everywhere. It always was.</Label>
      </Reveal>
      <Reveal at={32}>
        <div
          style={{
            marginTop: 80, padding: '24px 52px', borderRadius: 999, border: `2px solid ${C.red}`,
            fontFamily: FONT, fontSize: 40, fontWeight: 550, color: C.ink, background: '#f4000922',
          }}
        >
          Already in your fridge ↗
        </div>
      </Reveal>
      <div style={{ position: 'absolute', top: 1450, width: '100%' }}>
        <Reveal at={36}>
          <Label style={{ fontSize: 20, letterSpacing: '0.12em', color: '#7d7874' }}>
            Parody. Not affiliated with The Coca-Cola Company.
          </Label>
        </Reveal>
      </div>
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
    <Sequence from={T.statement} durationInFrames={T.bottle - T.statement}>
      <Statement />
    </Sequence>
    <Sequence from={T.bottle} durationInFrames={T.end - T.bottle}>
      <BottleShot />
    </Sequence>
    <Sequence from={T.end} durationInFrames={TOTAL - T.end}>
      <EndCard />
    </Sequence>
  </AbsoluteFill>
);

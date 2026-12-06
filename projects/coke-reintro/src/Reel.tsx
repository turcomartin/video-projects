import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Easing,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
} from 'remotion';
import { C, FONT, T, TOTAL, easeInOut, easeOut, sec } from './theme';
import { Glow, Headline, Label, Reveal, gradientText } from './ui';
import { LOGO_PATHS, LOGO_TRANSFORM, LOGO_VIEWBOX, LOGO_X } from './logoPath';

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;

const fontFace = `
@font-face { font-family: 'Work Sans'; src: url('${staticFile('fonts/WorkSans-Variable.ttf')}') format('truetype'); font-weight: 100 900; }
@font-face { font-family: 'Playfair Display'; src: url('${staticFile('fonts/PlayfairDisplay-Variable.woff2')}') format('woff2'); font-weight: 400 900; font-style: normal; }
@font-face { font-family: 'Playfair Display'; src: url('${staticFile('fonts/PlayfairDisplay-Italic-Variable.woff2')}') format('woff2'); font-weight: 400 900; font-style: italic; }`;

const SERIF = "'Playfair Display', Georgia, serif";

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

/** The logo writes itself: outlines draw left to right behind a glowing pen tip, then the fill follows. */
const WritingLogo: React.FC<{ width: number }> = ({ width }) => {
  const f = useCurrentFrame();
  const [, , vw, vh] = LOGO_VIEWBOX.split(' ').map(Number);
  const height = (width * vh) / vw;
  const W0 = 4; const W1 = 50; // pen travel, local frames
  const pen = interpolate(f, [W0, W1], [-0.03, 1.03], { ...clamp, easing: Easing.bezier(0.45, 0, 0.55, 1) });
  const fillEdge = interpolate(f, [W0 + 8, W1 + 10], [-5, 110], { ...clamp, easing: Easing.bezier(0.45, 0, 0.55, 1) });
  const strokeFade = interpolate(f, [W1 - 4, W1 + 12], [1, 0], clamp);
  const tip = interpolate(f, [W0, W0 + 4, W1 - 2, W1 + 6], [0, 1, 1, 0], clamp);
  const mask = `linear-gradient(90deg, #000 ${fillEdge - 10}%, transparent ${fillEdge}%)`;
  return (
    <div style={{ position: 'relative', width, height }}>
      {/* fill, wiped in behind the pen */}
      <svg viewBox={LOGO_VIEWBOX} style={{ position: 'absolute', inset: 0, width, height, WebkitMaskImage: mask, maskImage: mask }}>
        <g transform={LOGO_TRANSFORM}>
          {/* one path: inner contours (counters, ribbon gaps) must cut holes, not fill */}
          <path d={LOGO_PATHS.join(' ')} fill={C.ink} />
        </g>
      </svg>
      {/* outlines, each stroke starts when the pen reaches it */}
      <svg viewBox={LOGO_VIEWBOX} style={{ position: 'absolute', inset: 0, width, height, opacity: strokeFade, overflow: 'visible' }}>
        <g transform={LOGO_TRANSFORM}>
          {LOGO_PATHS.map((d, i) => {
            const start = W0 + (W1 - W0) * (LOGO_X[i] / vw) - 2;
            const prog = interpolate(f, [start, start + 16], [0, 1], { ...clamp, easing: easeInOut });
            return (
              <path
                key={i} d={d} fill="none" stroke={C.ink} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round"
                pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - prog}
                style={{ filter: `drop-shadow(0 0 10px ${C.red})` }}
              />
            );
          })}
        </g>
      </svg>
      {/* pen tip */}
      <div
        style={{
          position: 'absolute', left: pen * width - 40, top: height * 0.45 - 40, width: 80, height: 80, borderRadius: 40,
          background: `radial-gradient(circle, #fff 0%, ${C.redHi} 25%, transparent 70%)`, opacity: tip, filter: 'blur(2px)',
        }}
      />
    </div>
  );
};

/* 2.5 - 6 s: the logo writes itself */
const NameReveal: React.FC = () => {
  const f = useCurrentFrame();
  const out = interpolate(f, [sec(3.5) - 12, sec(3.5)], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', opacity: out }}>
      <Glow color={C.red} size={1000} opacity={0.45 * interpolate(f, [10, 60], [0, 1], clamp)} y="48%" />
      <div style={{ transform: `scale(${1 + f * 0.0006})` }}>
        <WritingLogo width={820} />
      </div>
      <div style={{ position: 'absolute', top: 1240, width: '100%' }}>
        <Reveal at={62}>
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

/* The "ting": glow that hugs the crimped contour of the cap (per-frame masks from Blender),
   a glint sweep clipped to the cap, and a star sparkle on the rim */
const Ting: React.FC<{ at: number }> = ({ at }) => {
  const f = useCurrentFrame() - at;
  if (f < 0) return null;
  const n = String(Math.min(299, 225 + f)).padStart(4, '0'); // 3D frame index (top view starts at 225)
  const glow = interpolate(f, [0, 3, 16, 40], [0, 1, 0.5, 0.35], clamp);
  const pulse = 1 + 0.06 * Math.sin(f / 6);
  const sweep = interpolate(f, [1, 17], [-1.2, 1.2], { ...clamp, easing: easeInOut });
  const star = interpolate(f, [2, 6, 18], [0, 1, 0], clamp);
  const starScale = interpolate(f, [2, 8, 18], [0.3, 1.1, 0.6], clamp);
  const mask = `url(${staticFile(`glow/m${n}.png`)})`;
  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      <Img src={staticFile(`glow/g${n}.png`)} style={{ position: 'absolute', width: 1080, height: 1920, opacity: glow * pulse, mixBlendMode: 'screen' }} />
      <Img src={staticFile(`glow/g${n}.png`)} style={{ position: 'absolute', width: 1080, height: 1920, opacity: glow * 0.6, mixBlendMode: 'screen', filter: 'blur(18px)' }} />
      <AbsoluteFill style={{ WebkitMaskImage: mask, maskImage: mask, WebkitMaskSize: '100% 100%', maskSize: '100% 100%', mixBlendMode: 'screen' }}>
        <div
          style={{
            position: 'absolute', left: 540 - 700, top: 960 - 700, width: 1400, height: 1400,
            background: 'linear-gradient(115deg, transparent 42%, #ffffffaa 50%, transparent 58%)',
            transform: `translateX(${sweep * 50}%)`, opacity: interpolate(f, [0, 2, 15, 17], [0, 1, 1, 0], clamp),
          }}
        />
      </AbsoluteFill>
      <div style={{ position: 'absolute', left: 295 - 120, top: 723 - 120, width: 240, height: 240, opacity: star, transform: `scale(${starScale}) rotate(${f * 2}deg)`, mixBlendMode: 'screen' }}>
        <div style={{ position: 'absolute', left: 0, top: 116, width: 240, height: 8, borderRadius: 4, background: 'linear-gradient(90deg, transparent, #fff, transparent)' }} />
        <div style={{ position: 'absolute', left: 116, top: 0, width: 8, height: 240, borderRadius: 4, background: 'linear-gradient(180deg, transparent, #fff, transparent)' }} />
        <div style={{ position: 'absolute', left: 90, top: 90, width: 60, height: 60, borderRadius: 30, background: 'radial-gradient(circle, #fff, #ffe6e088 40%, transparent 70%)' }} />
      </div>
    </AbsoluteFill>
  );
};

/* 9 - 19 s: the 3D shot (Blender/Cycles), front view, then the crane up to the cap */
const BottleShot: React.FC = () => {
  const f = useCurrentFrame();
  const flash = interpolate(f, [0, 3, 18], [0, 0.35, 0], clamp);
  const crane = T.crane - T.bottle;
  const top = T.capTop - T.bottle;
  return (
    <AbsoluteFill>
      <OffthreadVideo src={staticFile('bottle.mp4')} style={{ width: 1080, height: 1920, filter: 'contrast(1.05) brightness(1.03)' }} muted />
      {/* vignette so white text stays readable on the icy backdrop */}
      <AbsoluteFill style={{ background: 'linear-gradient(180deg, #000a 0%, #0004 20%, #0000 32%, #0000 70%, #0007 86%, #000a 100%)' }} />
      <Ting at={top} />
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
        <Label style={{ color: '#2a0b06', fontWeight: 600 }}>21 crimps. Hand-counted.</Label>
        <Label style={{ marginTop: 18, color: '#5a2a20' }}>Twist-off? Never heard of her.</Label>
      </Cap>
      <AbsoluteFill style={{ background: C.ink, opacity: flash, mixBlendMode: 'overlay' }} />
    </AbsoluteFill>
  );
};

/* 19 - 22 s: end card over the cap, darkened */
const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const bg = interpolate(f, [0, 20], [1, 0.12], { ...clamp, easing: easeOut });
  const blur = interpolate(f, [0, 20], [0, 18], clamp);
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
      <Img
        src={staticFile('cap-top.png')}
        style={{ position: 'absolute', width: 1080, height: 1920, opacity: bg, filter: `blur(${blur}px)`, transform: `scale(${1 + f * 0.0015})` }}
      />
      <Glow color={C.red} size={1000} y="44%" opacity={0.3 * (1 - bg)} />
      <Reveal at={6}>
        <Logo width={640} style={{ marginBottom: 56 }} />
      </Reveal>
      <Reveal at={14}>
        <div style={{ fontFamily: SERIF, fontSize: 96, fontWeight: 500, color: C.ink, letterSpacing: '-0.01em', lineHeight: 1.05, textAlign: 'center' }}>
          It’s the Real Thing.
        </div>
      </Reveal>
      <Reveal at={22}>
        <div style={{ fontFamily: SERIF, fontStyle: 'italic', fontSize: 96, fontWeight: 400, color: C.redHi, textShadow: '0 4px 24px #000a', lineHeight: 1.15, textAlign: 'center' }}>
          Always was.
        </div>
      </Reveal>
      <div
        style={{
          marginTop: 56, height: 2, background: C.red,
          width: interpolate(f, [30, 46], [0, 160], { ...clamp, easing: easeOut }),
        }}
      />
      <Reveal at={36}>
        <div style={{ marginTop: 44, fontFamily: SERIF, fontStyle: 'italic', fontSize: 42, color: C.ink, opacity: 0.8, textAlign: 'center' }}>
          Coke is it. Coke was it.{' '}
          <span style={{ color: C.redHi, opacity: interpolate(f, [50, 56], [0, 1], clamp), fontWeight: 600 }}>Relax.</span>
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

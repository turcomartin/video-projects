import React from 'react';
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { C, DONUTS, FONT, easeOut } from './theme';

/*
 * End-card alternatives (v1..v6). Each one evolves from the critique of the one before.
 * Fixed rules: official logo unchanged (size/position/one flat color only); 6 donuts in ONE row below the logo;
 * safe area x 60-960, y 220-1500.
 * Preview: npx remotion still src/index.ts EndAlt out/v3.png --props='{"v":3}' --frame=150
 */

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
const LOGO = staticFile('logo-source.svg');
const ASPECT = 352.85 / 68.356;
const SAFE_CX = 510; // center of x 60-960

const Logo: React.FC<{ width: number; cx: number; cy: number; scale?: number; style?: React.CSSProperties }> = ({
  width,
  cx,
  cy,
  scale = 1,
  style,
}) => (
  <Img
    src={LOGO}
    style={{
      position: 'absolute',
      left: cx - width / 2,
      top: cy - width / ASPECT / 2,
      width,
      height: width / ASPECT,
      transform: `scale(${scale})`,
      ...style,
    }}
  />
);

const FlatLogo: React.FC<{ width: number; color: string }> = ({ width, color }) => (
  <div
    style={{
      width,
      height: width / ASPECT,
      backgroundColor: color,
      WebkitMaskImage: `url(${LOGO})`,
      maskImage: `url(${LOGO})`,
      WebkitMaskSize: '100% 100%',
      maskSize: '100% 100%',
      WebkitMaskRepeat: 'no-repeat',
      maskRepeat: 'no-repeat',
      flexShrink: 0,
    }}
  />
);

/** One donut from the 3D table stills (900 px PNG, donut about 54 % of its width). `w` = visible donut width. */
const Donut: React.FC<{ i: number; w: number; cx: number; cy: number; style?: React.CSSProperties; shadow?: boolean }> = ({
  i,
  w,
  cx,
  cy,
  style,
  shadow = true,
}) => {
  const size = w / 0.54;
  const m = shadow
    ? 'radial-gradient(ellipse 48% 34% at 50% 52%, #000 72%, transparent 100%)'
    : 'radial-gradient(ellipse 30% 22% at 50% 48%, #000 85%, transparent 100%)';
  return (
    <Img
      src={staticFile(`spin/rest${i}.png`)}
      style={{
        position: 'absolute',
        left: cx - size / 2,
        top: cy - size / 2,
        width: size,
        height: size,
        WebkitMaskImage: m,
        maskImage: m,
        ...style,
      }}
    />
  );
};

/** Back-out easing for a pop (0 -> 1.08 -> 1). */
const pop = (f: number, start: number, dur: number) => {
  const t = Math.min(1, Math.max(0, (f - start) / dur));
  const c = 1.9;
  return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2);
};

/* v1: from critique of v0. Safe area, solid brand colors, no glow, pop-in logo, donuts drop with squash, final pulse. */
const V1: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const logoS = pop(f, 0, 12);
  const pulse = 1 + 0.05 * Math.sin(Math.PI * Math.min(1, Math.max(0, (f - 90) / 10)));
  const panel = interpolate(f, [0, 10], [1920, 880], { ...clamp, easing: easeOut });
  return (
    <AbsoluteFill style={{ background: '#fff4ea' }}>
      <div style={{ position: 'absolute', left: 0, right: 0, top: panel, bottom: 0, background: C.pink }} />
      <Logo width={800} cx={SAFE_CX} cy={600} scale={logoS * pulse} />
      {DONUTS.map((_, i) => {
        const t0 = 10 + i * 3;
        const s = spring({ frame: f - t0, fps, config: { damping: 12, mass: 0.5 } });
        const land = interpolate(f - t0, [8, 11, 15], [0, 1, 0], clamp);
        return (
          <Donut
            key={i}
            i={i}
            w={150}
            cx={SAFE_CX - 375 + i * 150}
            cy={1060}
            style={{
              transform: `translateY(${(1 - s) * -500}px) scale(${1 + 0.12 * land}, ${1 - 0.15 * land})`,
              transformOrigin: '50% 60%',
              opacity: f < t0 ? 0 : 1,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};


/** Shared row: 6 donuts, `w` wide, `gap` apart, centered on SAFE_CX, dropping straight down left to right. */
const Row: React.FC<{ w: number; gap: number; cy: number; start: number; stagger: number; fall: number; dropFrom?: number; squash?: number }> = ({
  w,
  gap,
  cy,
  start,
  stagger,
  fall,
  dropFrom = 260,
  squash = 0.06,
}) => {
  const f = useCurrentFrame();
  const step = w + gap;
  return (
    <>
      {DONUTS.map((_, i) => {
        const t0 = start + i * stagger;
        const y = interpolate(f, [t0, t0 + fall], [-dropFrom, 0], { ...clamp, easing: (t) => t * t });
        const land = interpolate(f - t0 - fall, [0, 3, 7], [0, 1, 0], clamp);
        return (
          <Donut
            key={i}
            i={i}
            w={w}
            cx={SAFE_CX - 2.5 * step + i * step}
            cy={cy}
            style={{
              transform: `translateY(${y}px) scale(${1 + squash * land}, ${1 - squash * land})`,
              transformOrigin: '50% 58%',
              opacity: interpolate(f, [t0, t0 + 3], [0, 1], clamp),
            }}
          />
        );
      })}
    </>
  );
};

const Tagline: React.FC<{ at: number; y: number; color: string; size?: number; text?: string; cx?: number }> = ({
  at,
  y,
  color,
  size = 60,
  text = "America Runs on Dunkin'",
  cx = SAFE_CX,
}) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [at, at + 12], [0, 1], { ...clamp, easing: easeOut });
  return (
    <div
      style={{
        position: 'absolute',
        left: cx - 450,
        width: 900,
        top: y,
        textAlign: 'center',
        fontFamily: FONT,
        fontWeight: 700,
        fontSize: size,
        letterSpacing: '-0.03em',
        color,
        opacity: p,
        transform: `translateY(${(1 - p) * 20}px)`,
      }}
    >
      {text}
    </div>
  );
};

/* v2: orange top + white logo (continuity with the spins), pink table, clean left-to-right drop, tagline, slow push-in. */
const V2: React.FC = () => {
  const f = useCurrentFrame();
  const logoS = interpolate(f, [0, 15], [0.85, 1], { ...clamp, easing: easeOut });
  const logoO = interpolate(f, [0, 6], [0, 1], clamp);
  const push = interpolate(f, [66, 160], [1, 1.04], clamp);
  return (
    <AbsoluteFill style={{ background: C.orange, transform: `scale(${push})` }}>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 980, bottom: 0, background: C.pink }} />
      <div style={{ position: 'absolute', left: SAFE_CX - 420, top: 600, transform: `scale(${logoS})`, opacity: logoO }}>
        <FlatLogo width={840} color={C.white} />
      </div>
      <Row w={138} gap={12} cy={1090} start={6} stagger={3} fall={10} />
      <Tagline at={54} y={1290} color={C.white} />
    </AbsoluteFill>
  );
};

/** Back-out curve with overshoot k (0 -> 1). */
const backOut = (t: number, k = 1.4) => {
  const x = Math.min(1, Math.max(0, t)) - 1;
  return 1 + (k + 1) * x * x * x + k * x * x;
};

/** Scrolling rows of the logo in one flat color. */
const Wall: React.FC<{ color: string; opacity: number; speed?: number; top?: number; height?: number }> = ({
  color,
  opacity,
  speed = 0.67,
  top = 0,
  height = 1920,
}) => {
  const f = useCurrentFrame();
  const w = 420;
  return (
    <div style={{ position: 'absolute', left: 0, right: 0, top, height, overflow: 'hidden', opacity }}>
      <div style={{ transform: 'rotate(-12deg) scale(1.4)', transformOrigin: '50% 50%', paddingTop: 40 }}>
        {Array.from({ length: 16 }, (_, r) => {
          const dir = r % 2 ? 1 : -1;
          const x = ((f * speed * dir + r * 150) % (w + 70)) - (w + 70);
          return (
            <div key={r} style={{ display: 'flex', gap: 70, transform: `translateX(${x}px)`, marginBottom: 55 }}>
              {Array.from({ length: 6 }, (_, k) => (
                <FlatLogo key={k} width={w} color={color} />
              ))}
            </div>
          );
        })}
      </div>
    </div>
  );
};

/** Row v3+: centered at cx, overlap allowed, alternating y-stagger, short drop with fade and settle. */
const Row2: React.FC<{ w: number; step: number; cx: number; cy: number; zig: number; start: number; stagger: number; drop?: number }> = ({
  w,
  step,
  cx,
  cy,
  zig,
  start,
  stagger,
  drop = 60,
}) => {
  const f = useCurrentFrame();
  return (
    <>
      {DONUTS.map((_, i) => {
        const t0 = start + i * stagger;
        const t = (f - t0) / 9;
        const y = (1 - backOut(t, 1.2)) * -drop;
        return (
          <Donut
            key={i}
            i={i}
            w={w}
            cx={cx - 2.5 * step + i * step}
            cy={cy + (i % 2 ? zig : -zig)}
            style={{ transform: `translateY(${y}px)`, opacity: interpolate(f, [t0, t0 + 5], [0, 1], clamp), zIndex: i % 2 ? 2 : 1 }}
          />
        );
      })}
    </>
  );
};

/* v3: real "logo grows" moment, logo wall fills the orange, centered row with overlap + zig-zag, bigger tagline. */
const V3: React.FC = () => {
  const f = useCurrentFrame();
  const logoS = 0.55 + 0.45 * backOut(f / 13.5, 1.4);
  const push = interpolate(f, [66, 160], [1, 1.04], clamp);
  return (
    <AbsoluteFill style={{ background: C.orange, transform: `scale(${push})` }}>
      <Wall color={C.white} opacity={0.1} top={0} height={1000} />
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1000, bottom: 0, background: C.pink }} />
      <div style={{ position: 'absolute', left: 540 - 420, top: 700 - 840 / ASPECT / 2, transform: `scale(${logoS})` }}>
        <FlatLogo width={840} color={C.white} />
      </div>
      <Row2 w={156} step={134} cx={540} cy={1110} zig={12} start={10} stagger={2} />
      <Tagline at={40} y={1295} color={C.white} size={64} text="America Runs on Dunkin’" />
    </AbsoluteFill>
  );
};

/** Row v4+: big overlapping donuts, drop-in, then a left-to-right "wave" bounce at `waveAt`. */
const HeroRow: React.FC<{ w: number; step: number; cx: number; cy: number; start: number; stagger: number; waveAt: number; wave?: number }> = ({
  w,
  step,
  cx,
  cy,
  start,
  stagger,
  waveAt,
  wave = 24,
}) => {
  const f = useCurrentFrame();
  return (
    <>
      {DONUTS.map((_, i) => {
        const t0 = start + i * stagger;
        const y = (1 - backOut((f - t0) / 9, 1.2)) * -80;
        const wt = (f - waveAt - i * 2) / 10;
        const wy = wt > 0 && wt < 1 ? -wave * Math.sin(Math.PI * wt) : 0;
        return (
          <Donut
            key={i}
            i={i}
            w={w}
            cx={cx - 2.5 * step + i * step}
            cy={cy}
            style={{ transform: `translateY(${y + wy}px)`, opacity: interpolate(f, [t0, t0 + 5], [0, 1], clamp) }}
          />
        );
      })}
    </>
  );
};

/* v4: donuts become the hero (200 px, overlapping) on a pink tabletop, logo moves up, ends on a wave beat. */
const V4: React.FC = () => {
  const f = useCurrentFrame();
  const logoS = 0.55 + 0.45 * backOut(f / 13.5, 1.4);
  const push = interpolate(f, [60, 160], [1, 1.04], clamp);
  return (
    <AbsoluteFill style={{ background: C.orange, transform: `scale(${push})` }}>
      <Wall color={C.white} opacity={0.1} top={0} height={880} />
      <div style={{ position: 'absolute', left: 0, right: 0, top: 880, bottom: 0, background: C.pink }} />
      <div
        style={{
          position: 'absolute',
          left: SAFE_CX - 430,
          top: 1010 - 60,
          width: 860,
          height: 150,
          borderRadius: '50%',
          background: '#8f2148',
          opacity: 0.35 * interpolate(f, [10, 30], [0, 1], clamp),
          filter: 'blur(30px)',
        }}
      />
      <div style={{ position: 'absolute', left: SAFE_CX - 450, top: 415 - 900 / ASPECT / 2, transform: `scale(${logoS})` }}>
        <FlatLogo width={900} color={C.white} />
      </div>
      <HeroRow w={200} step={140} cx={SAFE_CX} cy={1010} start={10} stagger={2} waveAt={60} />
      <Tagline at={40} y={1230} color={C.white} size={56} text="America Runs on Dunkin’" />
    </AbsoluteFill>
  );
};

/* v5: back to v3 (critique: v4 worse). Tabletop band, separate donuts with zig-zag, all inside the safe area,
   one shared center x 525, panel slides in, final beat at 4.2 s (logo pulse + donut lift wave). */
const V5: React.FC = () => {
  const f = useCurrentFrame();
  const CX = 525;
  const logoS = 0.55 + 0.45 * backOut(f / 13.5, 1.4);
  const beat = Math.min(1, Math.max(0, (f - 126) / 12));
  const pulse = 1 + 0.04 * Math.sin(Math.PI * beat);
  const panel = interpolate(f, [0, 9], [1920, 900], { ...clamp, easing: easeOut });
  const W = 150, STEP = 142;
  return (
    <AbsoluteFill style={{ background: C.orange }}>
      <Wall color={C.white} opacity={0.1} top={0} height={900} />
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          top: panel,
          bottom: 0,
          background: `linear-gradient(180deg, #d94a7a 0px, #d94a7a 20px, ${C.pink} 110px, ${C.pink} 100%)`,
        }}
      />
      <div style={{ position: 'absolute', left: CX - 420, top: 555 - 840 / ASPECT / 2, transform: `scale(${logoS * pulse})` }}>
        <FlatLogo width={840} color={C.white} />
      </div>
      {DONUTS.map((_, i) => {
        const t0 = 10 + i * 2;
        const y = (1 - backOut((f - t0) / 9, 1.2)) * -70;
        const lt = (f - 126 - i * 2) / 8;
        const lift = lt > 0 && lt < 1 ? -12 * Math.sin(Math.PI * lt) : 0;
        return (
          <Donut
            key={i}
            i={i}
            w={W}
            cx={CX - 2.5 * STEP + i * STEP}
            cy={1060 + (i % 2 ? 24 : -24)}
            style={{ transform: `translateY(${y + lift}px)`, opacity: interpolate(f, [t0, t0 + 4], [0, 1], clamp), zIndex: i % 2 ? 2 : 1 }}
          />
        );
      })}
      <Tagline at={30} y={1240} color={C.white} size={54} cx={CX} text="America Runs on Dunkin’" />
    </AbsoluteFill>
  );
};

/* v6 (final round): straight row of bigger donuts (175 px, 30 px overlap) on one baseline, everything on x 510,
   split at y 1000, deeper table gradient, bigger tagline, stronger final beat (logo 1.06 pulse + 28 px lift wave). */
const V6: React.FC = () => {
  const f = useCurrentFrame();
  const CX = 510;
  const logoIn = 0.55 + 0.45 * backOut(f / 13.5, 1.4);
  const bt = Math.min(1, Math.max(0, (f - 126) / 12));
  const pulse = 1 + 0.06 * Math.sin(Math.PI * bt);
  const panel = interpolate(f, [0, 9], [1920, 1000], { ...clamp, easing: easeOut });
  const W = 175, STEP = 145;
  return (
    <AbsoluteFill style={{ background: C.orange }}>
      <Wall color={C.white} opacity={0.1} top={0} height={1000} />
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          top: panel,
          bottom: 0,
          background: `linear-gradient(180deg, #d94a7a 0px, #d94a7a 18px, ${C.pink} 120px, ${C.pink} 500px, #a82a55 920px)`,
        }}
      />
      <div style={{ position: 'absolute', left: CX - 420, top: 600 - 840 / ASPECT / 2, transform: `scale(${logoIn * pulse})` }}>
        <FlatLogo width={840} color={C.white} />
      </div>
      {DONUTS.map((_, i) => {
        const t0 = 10 + i * 2;
        const y = (1 - backOut((f - t0) / 9, 1.2)) * -80;
        const lt = (f - 126 - i * 2) / 10;
        const lift = lt > 0 && lt < 1 ? -28 * Math.sin(Math.PI * Math.min(1, lt * 1.15)) : 0;
        return (
          <Donut
            key={i}
            i={i}
            w={W}
            cx={CX - 2.5 * STEP + i * STEP}
            cy={1150}
            style={{ transform: `translateY(${y + lift}px)`, opacity: interpolate(f, [t0, t0 + 4], [0, 1], clamp), zIndex: 6 - Math.abs(2.5 - i) }}
          />
        );
      })}
      <Tagline at={30} y={1342} color={C.white} size={64} cx={CX} text="America Runs on Dunkin’" />
    </AbsoluteFill>
  );
};

export const VARIANTS: Record<number, React.FC> = { 1: V1, 2: V2, 3: V3, 4: V4, 5: V5, 6: V6 };

export const EndAlt: React.FC<{ v: number }> = ({ v }) => {
  const V = VARIANTS[v] ?? V1;
  return (
    <AbsoluteFill style={{ fontFamily: FONT }}>
      <style>{`@font-face { font-family: 'Work Sans'; src: url('${staticFile('fonts/WorkSans-Variable.ttf')}') format('truetype'); font-weight: 100 900; }`}</style>
      <V />
    </AbsoluteFill>
  );
};
export { FlatLogo, Donut, Logo, pop, SAFE_CX, clamp, ASPECT, easeOut };

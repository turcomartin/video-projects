import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Img,
  Sequence,
  interpolate,
  random,
  staticFile,
  useCurrentFrame,
} from 'remotion';
import { C, F, GRADE, T, TOTAL, easeInOut, easeOut, sec } from './theme';

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;

const fontFace = `
@font-face { font-family: 'Lobster'; src: url('${staticFile('fonts/Lobster-Regular.ttf')}') format('truetype'); }
@font-face { font-family: 'Bebas Neue'; src: url('${staticFile('fonts/BebasNeue-Regular.ttf')}') format('truetype'); }
@font-face { font-family: 'Raleway'; src: url('${staticFile('fonts/Raleway.ttf')}') format('truetype'); font-weight: 100 900; }`;

/* ---------- shared pieces ---------- */

/** Full-frame photo plate. Scale never goes under 1 (no box edges). */
const Plate: React.FC<{
  src: string;
  scale: number;
  filter: string;
  origin?: string;
  blur?: number;
  x?: number;
  y?: number;
}> = ({ src, scale, filter, origin = '50% 50%', blur = 0, x = 0, y = 0 }) => (
  <AbsoluteFill style={{ overflow: 'hidden' }}>
    <Img
      src={staticFile(src)}
      style={{
        width: '100%',
        height: '100%',
        objectFit: 'cover',
        transform: `translate(${x}px, ${y}px) scale(${Math.max(1, scale)})`,
        transformOrigin: origin,
        filter: `${filter} blur(${blur}px)`,
      }}
    />
  </AbsoluteFill>
);

/** Dark gradient so the lower-third text reads on any photo. */
const LowerShade: React.FC<{ strength?: number }> = ({ strength = 0.85 }) => (
  <AbsoluteFill
    style={{
      background: `linear-gradient(180deg, transparent 52%, rgba(0,0,0,${strength * 0.6}) 68%, rgba(0,0,0,${strength}) 100%)`,
    }}
  />
);

/** Dish name + price tag. Same position on every food shot; the price stamps in on the beat. */
const PriceBlock: React.FC<{ name: string; price: string; from?: boolean; at?: number }> = ({
  name,
  price,
  from = false,
  at = 4,
}) => {
  const f = useCurrentFrame();
  const n = interpolate(f, [at, at + 10], [0, 1], { ...clamp, easing: easeOut });
  const p = interpolate(f, [at + 8, at + 13], [0, 1], { ...clamp, easing: easeOut });
  return (
    <div style={{ position: 'absolute', left: 80, right: 140, top: 1180, textAlign: 'left' }}>
      <div
        style={{
          fontFamily: F.bold,
          fontSize: 128,
          lineHeight: 0.9,
          color: C.ink,
          letterSpacing: '0.01em',
          opacity: n,
          transform: `translateX(${(1 - n) * -60}px)`,
          filter: `blur(${(1 - n) * 10}px)`,
          textShadow: '0 4px 24px rgba(0,0,0,0.6)',
        }}
      >
        {name}
      </div>
      <div
        style={{
          display: 'inline-flex',
          alignItems: 'baseline',
          gap: 18,
          marginTop: 22,
          padding: '8px 30px 0 30px',
          background: C.red,
          transform: `rotate(-3deg) scale(${1.5 - 0.5 * p})`,
          transformOrigin: '0% 50%',
          opacity: p,
          boxShadow: '0 12px 40px rgba(0,0,0,0.5)',
        }}
      >
        {from && <span style={{ fontFamily: F.bold, fontSize: 64, color: C.cream }}>ab</span>}
        <span style={{ fontFamily: F.bold, fontSize: 150, lineHeight: 1, color: '#fff' }}>{price}</span>
      </div>
    </div>
  );
};

/** Film grain (new seed each frame) + vignette, on top of everything. */
const FilmLook: React.FC = () => {
  const f = useCurrentFrame();
  const seed = Math.floor(random(`g${f}`) * 1000);
  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      <AbsoluteFill
        style={{ background: 'radial-gradient(ellipse at 50% 45%, transparent 55%, rgba(0,0,0,0.55) 100%)' }}
      />
      <svg width="1080" height="1920" style={{ position: 'absolute', opacity: 0.1, mixBlendMode: 'overlay' }}>
        <filter id="grain">
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={seed} />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="1080" height="1920" filter="url(#grain)" />
      </svg>
    </AbsoluteFill>
  );
};

/* ---------- 0 - 2 s: the red sign lights up over the dark street ---------- */

// Neon flicker: frame -> on (1) / off (0). Matches the zaps in soundtrack.py (0.05, 0.16, 0.22, 0.38 s) and full on at 0.5 s.
const FLICK: Record<number, number> = { 2: 1, 3: 0.3, 5: 1, 6: 0.2, 7: 0.8, 8: 0.3, 11: 1, 12: 0.4 };
const neonOn = (f: number) => (f >= 15 ? 1 : (FLICK[f] ?? 0.6));

const NeonText: React.FC<{ on: number; size: number; color: string; font: string; children: React.ReactNode }> = ({
  on,
  size,
  color,
  font,
  children,
}) => (
  <div
    style={{
      fontFamily: font,
      fontSize: size,
      lineHeight: 1,
      color: on > 0.5 ? '#fff0ec' : on > 0 ? '#c97a72' : '#3a1414',
      textShadow:
        on > 0
          ? `0 0 ${6 * on}px ${color}, 0 0 ${22 * on}px ${color}, 0 0 ${60 * on}px ${color}, 0 0 ${120 * on}px ${color}`
          : 'none',
      opacity: 0.35 + 0.65 * on,
    }}
  >
    {children}
  </div>
);

const Sign: React.FC = () => {
  const f = useCurrentFrame();
  const on = neonOn(f);
  const on24 = f >= 30 ? 1 : f === 28 ? 0.6 : 0;
  const push = interpolate(f, [0, sec(2)], [1.13, 1.2], { ...clamp, easing: easeInOut });
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <Plate src="img/street.jpg" scale={push} filter={GRADE.street} origin="80% 30%" />
      {/* other shops' signs (y 1150-1350) go soft and dark: our sign is the only readable one */}
      <div
        style={{
          position: 'absolute', left: 0, right: 0, top: 1080, height: 360,
          backdropFilter: 'blur(14px) brightness(0.6)',
          WebkitMaskImage: 'linear-gradient(180deg, transparent, #000 25%, #000 75%, transparent)',
          maskImage: 'linear-gradient(180deg, transparent, #000 25%, #000 75%, transparent)',
        }}
      />
      {/* red spill of the sign on the street and facades */}
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse 70% 35% at 55% 28%, rgba(255,40,40,${0.42 * on}) 0%, transparent 70%)`,
          mixBlendMode: 'screen',
        }}
      />
      <AbsoluteFill
        style={{
          background: `linear-gradient(180deg, transparent 70%, rgba(255,40,40,${0.12 * on}) 100%)`,
          mixBlendMode: 'screen',
        }}
      />
      <div
        style={{
          position: 'absolute',
          top: 300,
          left: 0,
          right: 0,
          textAlign: 'center',
          transform: `rotate(-4deg) scale(${1 + f * 0.0007})`,
        }}
      >
        <NeonText on={on} size={190} color={C.neon} font={F.script}>
          Rosenthaler
        </NeonText>
        <div style={{ marginTop: -10 }}>
          <NeonText on={on} size={210} color={C.neon} font={F.script}>
            Grill
          </NeonText>
        </div>
        <div style={{ marginTop: 30 }}>
          <NeonText on={on24} size={150} color={C.gold} font={F.bold}>
            24h
          </NeonText>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 2 - 4.5 s: döner, punch-in on the drop ---------- */

const Doner: React.FC = () => {
  const f = useCurrentFrame();
  const punch = interpolate(f, [0, 7], [1.18, 1.04], { ...clamp, easing: easeOut });
  const push = interpolate(f, [7, sec(2.5)], [0, 0.07], clamp);
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <Plate src="img/doner.jpg" scale={punch + push + 0.13} filter="brightness(0.84) contrast(1.28) saturate(0.95)" origin="50% 50%" y={-120} />
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 42%, transparent 45%, rgba(0,0,0,0.5) 100%)' }} />
      <LowerShade />
      <PriceBlock name="Döner Kebab" price="7,90 €" />
    </AbsoluteFill>
  );
};

/* ---------- dark street, defocused, for the plates ---------- */

const StreetBokeh: React.FC<{ drift: number }> = ({ drift }) => (
  <>
    <Plate src="img/street.jpg" scale={1.3} filter="brightness(0.95) contrast(1.15) saturate(0.8)" blur={18} x={drift} />
    {/* hard top light: a pool on the counter */}
    <AbsoluteFill
      style={{
        background: 'radial-gradient(ellipse 60% 30% at 50% 44%, rgba(255,230,200,0.20) 0%, transparent 70%)',
        mixBlendMode: 'screen',
      }}
    />
  </>
);

/* ---------- 4.5 - 6.5 s: Adana, whip in from the right ---------- */

const Adana: React.FC = () => {
  const f = useCurrentFrame();
  const w = interpolate(f, [0, 8], [0.6, 0], { ...clamp, easing: easeOut });
  const rot = interpolate(f, [0, sec(2)], [-14, -4], clamp);
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <StreetBokeh drift={-40 * (f / 60)} />
      <AbsoluteFill style={{ alignItems: 'center', top: 330 }}>
        <Img
          src={staticFile('img/adana.png')}
          style={{
            width: 1060,
            transform: `translateX(${w * 900}px) rotate(${rot}deg) scale(${1 + f * 0.0012})`,
            filter: `${GRADE.food} blur(${w * 14}px) drop-shadow(0 40px 50px rgba(0,0,0,0.8))`,
          }}
        />
      </AbsoluteFill>
      <LowerShade strength={0.6} />
      <PriceBlock name="Adana Kebab" price="16,90 €" />
    </AbsoluteFill>
  );
};

/* ---------- 6.5 - 8.5 s: pizza, zoom out of blur and turn ---------- */

const Pizza: React.FC = () => {
  const f = useCurrentFrame();
  const z = interpolate(f, [0, 9], [0.35, 1], { ...clamp, easing: easeOut });
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <StreetBokeh drift={30 * (f / 60)} />
      <AbsoluteFill style={{ alignItems: 'center', top: 300 }}>
        <Img
          src={staticFile('img/pizza.png')}
          style={{
            width: 1000,
            transform: `scale(${1.6 - 0.6 * z + f * 0.001}) rotate(${f * 0.35}deg)`,
            filter: `${GRADE.food} blur(${(1 - z) * 20}px) drop-shadow(0 40px 50px rgba(0,0,0,0.8))`,
            opacity: Math.min(1, z * 2),
          }}
        />
      </AbsoluteFill>
      <LowerShade strength={0.6} />
      <PriceBlock name="Pizza Prosciutto" price="7,90 €" from />
    </AbsoluteFill>
  );
};

/* ---------- 8.5 - 10 s: the idea, word by word on the beat ---------- */

const Slam: React.FC<{ at: number; color: string; children: React.ReactNode }> = ({ at, color, children }) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [at - 2, at + 5], [0, 1], { ...clamp, easing: easeOut });
  return (
    <div
      style={{
        fontFamily: F.bold,
        fontSize: 230,
        lineHeight: 0.88,
        color,
        opacity: p,
        transform: `scale(${1.25 - 0.25 * p})`,
        filter: `blur(${(1 - p) * 12}px)`,
        textShadow: '0 6px 30px rgba(0,0,0,0.7)',
      }}
    >
      {children}
    </div>
  );
};

const Fair: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <Plate src="img/doner.jpg" scale={1.25 + f * 0.002} filter="brightness(0.45) contrast(1.3) saturate(0.7)" blur={8} />
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', textAlign: 'center', top: -60 }}>
        <Slam at={1} color={C.ink}>Echter</Slam>
        <Slam at={1} color={C.ink}>Döner.</Slam>
        <div style={{ height: 40 }} />
        <Slam at={15} color={C.red}>Fairer</Slam>
        <Slam at={15} color={C.red}>Preis.</Slam>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ---------- 10 - 13 s: trust ---------- */

const Reviews: React.FC = () => {
  const f = useCurrentFrame();
  const a = interpolate(f, [-3, 7], [0, 1], { ...clamp, easing: easeOut });
  const q = interpolate(f, [28, 36], [0, 1], { ...clamp, easing: easeOut });
  const h = interpolate(f, [58, 64], [0, 1], { ...clamp, easing: easeOut });
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <Plate src="img/doner.jpg" scale={1.15 + f * 0.0015} filter="brightness(0.5) contrast(1.2) saturate(0.7)" blur={10} y={-120} />
      <AbsoluteFill style={{ background: 'rgba(0,0,0,0.25)' }} />
      <AbsoluteFill style={{ alignItems: 'center', top: 470, textAlign: 'center' }}>
        <div
          style={{
            fontFamily: F.bold,
            fontSize: 330,
            lineHeight: 0.85,
            color: '#fff',
            opacity: a,
            transform: `scale(${1.2 - 0.2 * a})`,
            textShadow: `0 0 60px rgba(248,67,67,0.45)`,
          }}
        >
          2.281
        </div>
        <div
          style={{
            fontFamily: F.text,
            fontWeight: 700,
            fontSize: 46,
            letterSpacing: '0.18em',
            textTransform: 'uppercase',
            color: C.cream,
            opacity: a,
            marginTop: 10,
          }}
        >
          Google-Bewertungen
        </div>
        <div
          style={{
            marginTop: 110,
            fontFamily: F.text,
            fontStyle: 'italic',
            fontWeight: 600,
            fontSize: 74,
            color: '#fff',
            opacity: q,
            transform: `translateY(${(1 - q) * 30}px)`,
            filter: `blur(${(1 - q) * 8}px)`,
          }}
        >
          „Top Preis, Top Döner.“
        </div>
        <div style={{ fontFamily: F.text, fontSize: 34, fontWeight: 500, color: '#cfc6c2', opacity: q, marginTop: 14 }}>
          — Gast auf Google
        </div>
        <div
          style={{
            marginTop: 120,
            display: 'inline-block',
            padding: '10px 34px 2px',
            border: `4px solid ${C.red}`,
            fontFamily: F.bold,
            fontSize: 96,
            color: '#fff',
            opacity: h,
            transform: `scale(${1.2 - 0.2 * h})`,
          }}
        >
          Mo – So · 24h
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ---------- 13 - 15 s: warm welcome ---------- */

const Welcome: React.FC = () => {
  const f = useCurrentFrame();
  const warm = interpolate(f, [0, 12], [0, 1], { ...clamp, easing: easeOut });
  const logo = interpolate(f, [0, 10], [0, 1], { ...clamp, easing: easeOut });
  const t1 = interpolate(f, [6, 16], [0, 1], { ...clamp, easing: easeOut });
  const t2 = interpolate(f, [12, 22], [0, 1], { ...clamp, easing: easeOut });
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <Plate src="img/street.jpg" scale={1.12 + f * 0.0008} filter={GRADE.warm} blur={6} origin="60% 30%" />
      {/* golden light grows over the street */}
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse 90% 60% at 50% 40%, rgba(255,185,80,${0.45 * warm}) 0%, rgba(150,70,0,${0.22 * warm}) 60%, rgba(0,0,0,0.35) 100%)`,
          mixBlendMode: 'screen',
        }}
      />
      <AbsoluteFill style={{ background: `rgba(20,6,0,${0.3 - 0.12 * warm})` }} />
      <AbsoluteFill style={{ alignItems: 'center', top: 250, textAlign: 'center' }}>
        <Img
          src={staticFile('img/logo.png')}
          style={{
            width: 700,
            opacity: logo,
            transform: `scale(${1.08 - 0.08 * logo + f * 0.0006})`,
            filter: 'drop-shadow(0 20px 40px rgba(0,0,0,0.55))',
          }}
        />
        <div
          style={{
            fontFamily: F.script,
            fontSize: 150,
            color: C.cream,
            marginTop: 30,
            opacity: t1,
            transform: `translateY(${(1 - t1) * 30}px)`,
            textShadow: '0 4px 30px rgba(120,40,0,0.8)',
          }}
        >
          Willkommen.
        </div>
        <div
          style={{
            fontFamily: F.text,
            fontWeight: 700,
            fontSize: 44,
            letterSpacing: '0.06em',
            color: '#fff',
            marginTop: 40,
            opacity: t2,
            textShadow: '0 2px 16px rgba(0,0,0,0.8)',
          }}
        >
          Torstraße 125 · Rosenthaler Platz
        </div>
        <div
          style={{
            fontFamily: F.text,
            fontWeight: 500,
            fontSize: 36,
            letterSpacing: '0.2em',
            color: C.cream,
            marginTop: 14,
            opacity: t2,
            textTransform: 'uppercase',
            textShadow: '0 2px 16px rgba(0,0,0,0.8)',
          }}
        >
          10119 Berlin · 24h
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ---------- transitions ---------- */

/** Background-only flash on a hit (no white over text). */
const Flash: React.FC<{ at: number; color: string; peak?: number }> = ({ at, color, peak = 0.35 }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [at, at + 1, at + 4], [peak, peak, 0], clamp);
  if (f < at || f > at + 4) return null;
  return <AbsoluteFill style={{ background: color, opacity: o, mixBlendMode: 'screen' }} />;
};

/** Golden light leak sweeping across the cut into the welcome. */
const Leak: React.FC<{ at: number }> = ({ at }) => {
  const f = useCurrentFrame();
  const x = interpolate(f, [at - 6, at + 10], [-60, 160], clamp);
  const o = interpolate(f, [at - 6, at, at + 10], [0, 0.85, 0], clamp);
  if (o <= 0) return null;
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(ellipse 50% 80% at ${x}% 50%, rgba(255,190,90,1) 0%, rgba(255,120,40,0.6) 35%, transparent 70%)`,
        opacity: o,
        mixBlendMode: 'screen',
      }}
    />
  );
};

/* ---------- edit ---------- */

const shots: [number, number, React.FC][] = [
  [T.sign, T.doner, Sign],
  [T.doner, T.adana, Doner],
  [T.adana, T.pizza, Adana],
  [T.pizza, T.fair, Pizza],
  [T.fair, T.reviews, Fair],
  [T.reviews, T.welcome, Reviews],
  [T.welcome, TOTAL, Welcome],
];

export const Reel: React.FC = () => (
  <AbsoluteFill style={{ background: '#000' }}>
    <style>{fontFace}</style>
    {shots.map(([a, b, S]) => (
      <Sequence key={a} from={a} durationInFrames={b - a}>
        <S />
      </Sequence>
    ))}
    <Flash at={T.doner} color={C.red} peak={0.3} />
    <Flash at={T.reviews} color={C.red} peak={0.2} />
    <Leak at={T.welcome} />
    <FilmLook />
    <Audio src={staticFile('music.wav')} />
  </AbsoluteFill>
);

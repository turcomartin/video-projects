import React from 'react';
import { AbsoluteFill, Audio, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { C, FONT, TOTAL, easeInOut, sec } from './theme';

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;

const fontFace = [500, 600, 700, 800]
  .map(
    (w) => `@font-face {
  font-family: 'TikTok Sans';
  src: url('${staticFile(`fonts/tiktok-sans-latin-${w}-normal.woff2`)}') format('woff2');
  font-weight: ${w};
}`,
  )
  .join('\n');

type Trans = 'push' | 'pushR' | 'swipe' | 'zoom' | 'flash';

type Clip = {
  id: string;
  at: number; // seconds; cuts are on the beat (120 BPM)
  trans: Trans; // how this clip comes in
  caption?: string; // her own words, from her post titles
};

// Covers of her public Shorts. Clips with no caption already show her own text.
const CLIPS: Clip[] = [
  { id: '17ZO6Z0WB70', at: 0, trans: 'zoom' },
  { id: 'TbOeydgfpOw', at: 2, trans: 'swipe' },
  { id: '-Jb5aRin8i0', at: 3, trans: 'push', caption: 'me gusta manejarme mis tiempos' },
  { id: 'I9Bvv6TVwUo', at: 4, trans: 'zoom' },
  { id: '73xQyi4HxVQ', at: 5, trans: 'push' },
  { id: 'pfJeAH6M0BY', at: 5.5, trans: 'pushR', caption: 'qué opinan?????' },
  { id: 'NEtn_sefNKc', at: 6, trans: 'swipe', caption: 'todo riquísimo!!!!!' },
  { id: 'UWYmBjb-lWo', at: 7, trans: 'push' },
  { id: 'RRssFqC2HCI', at: 8, trans: 'flash', caption: 'no me considero ice cold pero bueno' },
  { id: '7zo7ddajQ5w', at: 9, trans: 'push' },
  { id: '5KIowKVlPyo', at: 9.5, trans: 'push' },
  { id: 'axIOcgpZa5o', at: 10, trans: 'swipe', caption: 'ella solo quiere jugar con su prima' },
  { id: 'glF-zoDkwFg', at: 11, trans: 'zoom' },
  { id: 'pvuh2xogq0o', at: 12, trans: 'pushR' },
  { id: '0_QEHyXL1ss', at: 13, trans: 'swipe' },
  { id: 'lFvSOQXOXqA', at: 14, trans: 'push' },
  { id: 'uGffzi-rEiA', at: 15, trans: 'zoom' },
];

const TR = 4; // half the length of a transition, in frames

/** Offset of one clip for a transition at progress p (0 = start, 1 = done). */
const move = (t: Trans, p: number, incoming: boolean) => {
  const q = incoming ? 1 - p : -p; // incoming: from +1 to 0, outgoing: from 0 to -1
  const blur = Math.sin(p * Math.PI) * 14;
  switch (t) {
    case 'push':
      return { x: q * 1080, y: 0, s: 1, o: 1, blur };
    case 'pushR':
      return { x: -q * 1080, y: 0, s: 1, o: 1, blur };
    case 'swipe':
      return { x: 0, y: q * 1920, s: 1, o: 1, blur };
    case 'zoom':
    case 'flash':
      return incoming
        ? { x: 0, y: 0, s: 1 + (1 - p) * 0.5, o: p, blur: (1 - p) * 18 }
        : { x: 0, y: 0, s: 1 + p * 0.5, o: 1, blur: p * 18 };
  }
};

/* Small white text, centered, like the captions on her reels */
const Caption: React.FC<{ text: string; from: number }> = ({ text, from }) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [from, from + 5], [0, 1], clamp);
  return (
    <div style={{ position: 'absolute', top: 560, left: 140, right: 140, display: 'flex', justifyContent: 'center' }}>
      <div
        style={{
          fontFamily: FONT,
          fontSize: 46,
          fontWeight: 600,
          lineHeight: 1.22,
          color: C.white,
          textAlign: 'center',
          textShadow: '0 2px 10px #000000b3, 0 0 3px #00000099',
          opacity: p,
          transform: `scale(${0.92 + p * 0.08})`,
        }}
      >
        {text}
      </div>
    </div>
  );
};

/* TikTok "classic" text: white box behind each line, dark text */
const BoxText: React.FC<{ lines: string[]; from: number; top: number; size?: number }> = ({ lines, from, top, size = 66 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <div style={{ position: 'absolute', top, left: 120, right: 140, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 0 }}>
      {lines.map((l, i) => {
        const s = spring({ frame: f - from - i * 5, fps, config: { damping: 14, stiffness: 180 } });
        return (
          <div
            key={l}
            style={{
              fontFamily: FONT,
              fontSize: size,
              fontWeight: 700,
              lineHeight: 1.05,
              color: C.ink,
              background: C.white,
              padding: '10px 26px 14px',
              borderRadius: 18,
              marginTop: i ? -6 : 0,
              transform: `scale(${s})`,
              opacity: Math.min(1, s * 2),
            }}
          >
            {l}
          </div>
        );
      })}
    </div>
  );
};

/* Hook (0 - 2 s) */
const HookText: React.FC = () => (
  <>
    <BoxText lines={['vlog de mi', 'semana!!!']} from={3} top={250} size={84} />
    <div style={{ position: 'absolute', top: -100, width: '100%' }}>
      <Caption text="siendo creadora de contenido" from={18} />
    </div>
  </>
);

/* End card (15 - 18 s): follow chip, the button gets a tap */
const EndText: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const start = sec(15);
  const chip = spring({ frame: f - start - 10, fps, config: { damping: 16, stiffness: 160 } });
  const tap = sec(16.5);
  const press = interpolate(f, [tap - 3, tap, tap + 5], [1, 0.88, 1], clamp);
  const done = f >= tap;
  return (
    <>
      <BoxText lines={['seguime para', 'más vlogs!!!']} from={start + 2} top={230} size={70} />
      <div
        style={{
          position: 'absolute',
          top: 1170,
          left: 0,
          right: 0,
          display: 'flex',
          justifyContent: 'center',
          transform: `translateY(${(1 - chip) * 60}px)`,
          opacity: chip,
        }}
      >
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 22,
            padding: '18px 20px 18px 18px',
            borderRadius: 999,
            background: '#ffffffee',
            boxShadow: '0 20px 60px #00000055',
          }}
        >
          <Img
            src={staticFile('clips/RRssFqC2HCI.jpg')}
            style={{ width: 92, height: 92, borderRadius: 46, objectFit: 'cover', objectPosition: '50% 22%', border: `4px solid ${C.pink}` }}
          />
          <div style={{ fontFamily: FONT, fontSize: 40, fontWeight: 700, color: C.ink }}>@chiaracomini._</div>
          <div
            style={{
              fontFamily: FONT,
              fontSize: 36,
              fontWeight: 700,
              color: done ? C.ink : C.white,
              background: done ? '#e9e4e6' : C.pink,
              padding: '16px 34px',
              borderRadius: 999,
              transform: `scale(${press})`,
            }}
          >
            {done ? 'siguiendo' : 'seguir'}
          </div>
        </div>
      </div>
    </>
  );
};

export const Reel: React.FC = () => {
  const f = useCurrentFrame();

  // small "camera bump" on every beat (every 15 frames)
  const sinceBeat = f % 15;
  const bump = 1 + 0.018 * Math.exp(-sinceBeat / 3);

  // white flash for 'flash' cuts
  const flash = CLIPS.filter((c) => c.trans === 'flash')
    .map((c) => interpolate(f, [sec(c.at) - 2, sec(c.at), sec(c.at) + 8], [0, 0.85, 0], clamp))
    .reduce((a, b) => Math.max(a, b), 0);

  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <style>{fontFace}</style>
      <Audio src={staticFile('music.wav')} />
      <AbsoluteFill style={{ transform: `scale(${bump})` }}>
        {CLIPS.map((c, i) => {
          const s = sec(c.at);
          const e = i + 1 < CLIPS.length ? sec(CLIPS[i + 1].at) : TOTAL;
          if (f < s - TR || f >= e + TR) return null;
          const inP = i === 0 ? 1 : interpolate(f, [s - TR, s + TR], [0, 1], { ...clamp, easing: easeInOut });
          const outP = i + 1 < CLIPS.length ? interpolate(f, [e - TR, e + TR], [0, 1], { ...clamp, easing: easeInOut }) : 0;
          const a = move(c.trans, inP, true);
          const b = i + 1 < CLIPS.length ? move(CLIPS[i + 1].trans, outP, false) : { x: 0, y: 0, s: 1, o: 1, blur: 0 };
          // slow push-in, alternating anchor, like a handheld zoom
          const k = interpolate(f, [s, e], [0, 1], clamp);
          const ken = 1.04 + k * 0.06;
          const origin = i % 2 ? '50% 35%' : '50% 60%';
          return (
            <AbsoluteFill
              key={c.id}
              style={{
                transform: `translate(${a.x + b.x}px, ${a.y + b.y}px) scale(${a.s * b.s})`,
                opacity: a.o * b.o,
                filter: `blur(${a.blur + b.blur}px)`,
                overflow: 'hidden',
              }}
            >
              <Img
                src={staticFile(`clips/${c.id}.jpg`)}
                style={{
                  width: 1080,
                  height: 1920,
                  objectFit: 'cover',
                  transform: `scale(${ken})`,
                  transformOrigin: origin,
                  filter: 'saturate(1.06) contrast(1.03) brightness(1.02)',
                }}
              />
              {c.caption ? <Caption text={c.caption} from={s + 3} /> : null}
              {i === 0 ? <HookText /> : null}
              {i === CLIPS.length - 1 ? <EndText /> : null}
            </AbsoluteFill>
          );
        })}
      </AbsoluteFill>
      <AbsoluteFill style={{ background: C.white, opacity: flash }} />
    </AbsoluteFill>
  );
};

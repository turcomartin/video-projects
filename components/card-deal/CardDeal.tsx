import React from 'react';
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from 'remotion';
import { Key, World, easeInOut } from './camera';

export type { Key } from './camera';
export { World, camAt, easeInOut } from './camera';

export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
/** 0 -> 1 from frame a to frame b. */
export const ramp = (f: number, a: number, b: number, ease = easeOut) => interpolate(f, [a, b], [0, 1], { ...clamp, easing: ease });

/** Text that slams in: scale 1.6 -> 1 and blur -> sharp in 6 frames. */
export const Slam: React.FC<{ at: number; style?: React.CSSProperties; children: React.ReactNode }> = ({ at, style, children }) => {
  const f = useCurrentFrame();
  const p = ramp(f, at, at + 6);
  return <div style={{ opacity: p, transform: `scale(${1.6 - 0.6 * p})`, filter: `blur(${(1 - p) * 8}px)`, ...style }}>{children}</div>;
};

export type Card = { kicker: string; title: string; note?: string };
export type CardDealColors = { ground: string; card: string; line: string; accent: string; ink: string; muted: string };

export const DEFAULT_COLORS: CardDealColors = {
  ground: '#05070b', card: '#0f1422', line: '#2a3140', accent: '#4e70ff', ink: '#f1f3f5', muted: '#a0aab8',
};

export type CardDealProps = {
  cards: Card[];
  /** Card indices the camera visits, in order. */
  focus?: number[];
  columns?: number;
  /** Frames between two cards in the deal. */
  dealEvery?: number;
  /** Frame where the first whip starts. */
  whipStart?: number;
  /** Frames for one whip move. */
  move?: number;
  /** Frames the camera holds on each card (the last hold is what is left before the pull-back). */
  hold?: number;
  /** Frames for the pull-back to the overview. */
  pullBack?: number;
  /** Frame where the cards start to stack. The pull-back ends here. */
  stackAt?: number;
  /** Frames for the stack move. */
  stackDur?: number;
  /** Zoom on a focus card, and on the overview. */
  zoom?: number;
  overviewZoom?: number;
  /** Line that slams in after the stack (screen space). */
  payoff?: React.ReactNode;
  /** Frame for the payoff. Default: stackAt + stackDur. */
  payoffAt?: number;
  /** Top of the payoff line, in px. */
  payoffTop?: number;
  colors?: Partial<CardDealColors>;
  font?: string;
  /** Background of the frame. Default: colors.ground. Use 'transparent' to put it over your own scene. */
  background?: string;
};

const CW = 240, CH = 320, GX = 280, GY = 400, X0 = 20, Y0 = 200;

/** N cards are dealt into a grid; the camera whips to some of them; they stack into one pile; a line slams in. */
export const CardDeal: React.FC<CardDealProps> = ({
  cards, focus = [0, 6, 3], columns = 4, dealEvery = 4,
  whipStart = 40, move = 10, hold = 12, pullBack = 12, stackAt = 112, stackDur = 12,
  zoom = 2.2, overviewZoom = 0.95, payoff, payoffAt, payoffTop = 1060,
  colors, font = "'Work Sans', system-ui, sans-serif", background,
}) => {
  const f = useCurrentFrame();
  const c = { ...DEFAULT_COLORS, ...colors };
  const n = cards.length;
  const rows = Math.ceil(n / columns);
  const worldW = columns * GX, worldH = Y0 + rows * GY;
  const cx = worldW / 2, cy = Y0 + (rows * GY - (GY - CH)) / 2;
  const pos = (k: number) => ({ x: X0 + (k % columns) * GX, y: Y0 + Math.floor(k / columns) * GY });
  const on = (k: number) => ({ x: pos(k).x + CW / 2, y: pos(k).y + CH / 2, z: zoom });
  const home = { x: cx, y: cy, z: overviewZoom };

  const keys: Key[] = [{ f: 0, ...home }, { f: whipStart, ...home }];
  const visits = focus.filter((k) => k >= 0 && k < n);
  visits.forEach((k, i) => {
    const arrive = whipStart + move + i * (move + hold);
    const leave = i === visits.length - 1 ? Math.max(arrive, stackAt - pullBack) : arrive + hold;
    keys.push({ f: arrive, ...on(k) }, { f: leave, ...on(k) });
  });
  keys.push({ f: Math.max(stackAt, keys[keys.length - 1].f), ...home });

  const stack = ramp(f, stackAt, stackAt + stackDur, easeInOut);
  const sx = cx - CW / 2, sy = cy - 180, mid = (n - 1) / 2;
  const txt = (size: number, weight: number, color: string, tight = true): React.CSSProperties => ({
    fontFamily: font, fontSize: size, fontWeight: weight, color, lineHeight: 1.1, letterSpacing: tight ? '-0.03em' : 0,
  });

  return (
    <AbsoluteFill style={{ overflow: 'hidden', background: background ?? c.ground }}>
      <World keys={keys} w={worldW} h={worldH}>
        {cards.map((card, k) => {
          const d = ramp(f, k * dealEvery, k * dealEvery + 12);
          const p = pos(k);
          const tx = p.x + (sx - p.x) * stack, ty = p.y + (sy - p.y) * stack + k * 14 * stack;
          return (
            <div key={k} style={{
              position: 'absolute', left: tx, top: ty + (1 - d) * 900, width: CW, height: CH, boxSizing: 'border-box',
              borderRadius: 22, background: c.card, border: `3px solid ${k % 2 ? c.accent : c.line}`, padding: 22,
              transform: `rotate(${(1 - d) * (k % 2 ? 20 : -20) + (1 - stack) * (k - mid) * 1.5}deg)`, opacity: d,
            }}>
              <div style={txt(22, 600, c.accent, false)}>{card.kicker}</div>
              <div style={{ ...txt(34, 600, c.ink), marginTop: 14 }}>{card.title}</div>
              {card.note ? <div style={{ ...txt(20, 400, c.muted, false), marginTop: 18 }}>{card.note}</div> : null}
            </div>
          );
        })}
      </World>
      {payoff ? (
        <div style={{ position: 'absolute', top: payoffTop, left: 60, right: 60, textAlign: 'center' }}>
          <Slam at={payoffAt ?? stackAt + stackDur}><div style={txt(64, 600, c.ink)}>{payoff}</div></Slam>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

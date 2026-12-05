import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { C, FONT, easeOut } from './theme';

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;

/** Keynote-style text entrance: blur to sharp, slight rise, tight tracking. */
export const Reveal: React.FC<{
  at: number;
  out?: number;
  dur?: number;
  style?: React.CSSProperties;
  children: React.ReactNode;
}> = ({ at, out, dur = 24, style, children }) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [at, at + dur], [0, 1], { ...clamp, easing: easeOut });
  const q = out === undefined ? 0 : interpolate(f, [out, out + 12], [0, 1], { ...clamp, easing: easeOut });
  return (
    <div
      style={{
        opacity: p * (1 - q),
        filter: `blur(${(1 - p) * 18 + q * 14}px)`,
        transform: `translateY(${(1 - p) * 40 - q * 20}px) scale(${1.04 - p * 0.04})`,
        ...style,
      }}
    >
      {children}
    </div>
  );
};

export const Headline: React.FC<{ size?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({
  size = 140,
  children,
  style,
}) => (
  <div
    style={{
      fontFamily: FONT,
      fontSize: size,
      fontWeight: 560,
      letterSpacing: '-0.055em',
      lineHeight: 0.95,
      color: C.ink,
      textAlign: 'center',
      ...style,
    }}
  >
    {children}
  </div>
);

export const Label: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <div
    style={{
      fontFamily: FONT,
      fontSize: 28,
      fontWeight: 500,
      letterSpacing: '0.22em',
      textTransform: 'lowercase',
      color: C.muted,
      textAlign: 'center',
      ...style,
    }}
  >
    {children}
  </div>
);

export const gradientText: React.CSSProperties = {
  backgroundImage: `linear-gradient(100deg, ${C.pink} 10%, ${C.blush} 50%, ${C.peach} 90%)`,
  WebkitBackgroundClip: 'text',
  backgroundClip: 'text',
  color: 'transparent',
};

/** Soft colored light behind an object. */
export const Glow: React.FC<{ color: string; size: number; x?: string; y?: string; opacity: number }> = ({
  color,
  size,
  x = '50%',
  y = '50%',
  opacity,
}) => (
  <div
    style={{
      position: 'absolute',
      left: x,
      top: y,
      width: size,
      height: size,
      marginLeft: -size / 2,
      marginTop: -size / 2,
      borderRadius: '50%',
      background: `radial-gradient(circle, ${color} 0%, transparent 65%)`,
      opacity,
      filter: 'blur(40px)',
    }}
  />
);

/** Small white caption, like the native text on her reels. */
export const Caption: React.FC<{ children: React.ReactNode; size?: number; style?: React.CSSProperties }> = ({
  children,
  size = 40,
  style,
}) => (
  <div
    style={{
      fontFamily: FONT,
      fontSize: size,
      fontWeight: 500,
      letterSpacing: '-0.01em',
      lineHeight: 1.2,
      color: '#ffffff',
      textAlign: 'center',
      textShadow: '0 2px 10px #000000aa',
      ...style,
    }}
  >
    {children}
  </div>
);

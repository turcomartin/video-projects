import React from 'react';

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

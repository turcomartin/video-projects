import { Composition } from 'remotion';
import { Reel, ReelProps } from './Reel';
import { ReelV2 } from './ReelV2';
import { FPS, SUN_A, SUN_B, SUN_FINAL, TOTAL } from './theme';

const base = { durationInFrames: TOTAL, fps: FPS, width: 1080, height: 1920, component: Reel } as const;

export const Root = () => (
  <>
    <Composition id="Reel" {...base} defaultProps={{ spin: 'lollipop.mp4', sky: 'lollipop.mp4', sun: SUN_FINAL } as ReelProps} />
    <Composition id="PrevizA" {...base} defaultProps={{ spin: 'previz_A.mp4', sky: 'previz_A.mp4', sun: SUN_A } as ReelProps} />
    <Composition id="PrevizB" {...base} defaultProps={{ spin: 'previz_B.mp4', sky: 'previz_B.mp4', sun: SUN_B } as ReelProps} />
    <Composition id="ReelV2" component={ReelV2} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} defaultProps={{ blur: 10 }} />
  </>
);

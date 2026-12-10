import { Composition } from 'remotion';
import { Reel } from './Reel';
import { FPS, TOTAL } from './theme';

export const Root = () => (
  <>
    <Composition id="PrevizA" component={Reel} defaultProps={{ globe: 'A', end: 'navy' } as const} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />
    <Composition id="PrevizB" component={Reel} defaultProps={{ globe: 'B', end: 'photo' } as const} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />
  </>
);

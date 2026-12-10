import { Composition } from 'remotion';
import { Reel } from './Reel';
import { FPS, TOTAL } from './theme';

export const Root = () => (
  <Composition id="Previz" component={Reel} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />
);

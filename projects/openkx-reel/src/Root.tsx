import { Composition } from 'remotion';
import { Reel } from './Reel';
import { FPS, TOTAL } from './theme';

export const Root = () => (
  <>
    <Composition id="Reel" component={Reel} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} defaultProps={{ lang: 'en' as const }} />
    <Composition id="ReelES" component={Reel} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} defaultProps={{ lang: 'es' as const }} />
  </>
);

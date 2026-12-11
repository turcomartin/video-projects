import { Composition } from 'remotion';
import { Film } from './Film';
import { FPS, TOTAL } from './theme';

export const Root = () => (
  <Composition id="Film" component={Film} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />
);

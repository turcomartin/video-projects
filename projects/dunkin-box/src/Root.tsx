import { Composition } from 'remotion';
import { Reel } from './Reel';
import { EndAlt } from './EndAlts';
import { FPS, TOTAL, sec } from './theme';

export const Root = () => (
  <>
    <Composition id="Reel" component={Reel} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />
    <Composition
      id="EndAlt"
      component={EndAlt}
      durationInFrames={sec(5.5)}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{ v: 1 }}
    />
  </>
);

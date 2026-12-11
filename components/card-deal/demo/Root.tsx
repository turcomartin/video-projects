import React from 'react';
import { Composition } from 'remotion';
import { Demo } from '../Demo';

export const Root: React.FC = () => (
  <Composition id="CardDealDemo" component={Demo} durationInFrames={150} fps={30} width={1080} height={1920} />
);

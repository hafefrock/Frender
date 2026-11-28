import React from 'react';
import {Composition} from 'remotion';
import Scene, * as S from './scene';

const c = (S as any).config || {};

export const Root = () => (
  <Composition
    id="Main"
    component={Scene as any}
    durationInFrames={c.durationInFrames ?? 150}
    fps={c.fps ?? 30}
    width={c.width ?? 720}
    height={c.height ?? 1280}
  />
);

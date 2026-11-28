// engine: remotion
import React from 'react';
import {AbsoluteFill, spring, useCurrentFrame, useVideoConfig} from 'remotion';

export const config = {durationInFrames: 150, fps: 30, width: 720, height: 1280};

export default function Scene() {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  const pop = spring({frame, fps, config: {damping: 8}});
  const phase = Math.abs(Math.sin(frame / 12));
  const ballY = 880 - phase * 380;
  const squash = 1 + (1 - phase) * 0.35;
  const stretch = 1 - (1 - phase) * 0.25;

  return (
    <AbsoluteFill style={{background: 'linear-gradient(#5ec8ff, #c9f0ff)'}}>
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          top: 160,
          textAlign: 'center',
          fontFamily: 'Impact, sans-serif',
          fontSize: 96,
          color: '#ffffff',
          WebkitTextStroke: '8px #000000',
          paintOrder: 'stroke fill',
          transform: `scale(${pop})`,
        }}
      >
        HALO FRENDER!
      </div>

      <div
        style={{
          position: 'absolute',
          left: 310,
          top: ballY,
          width: 100,
          height: 100,
          borderRadius: '50%',
          background: '#ffd600',
          border: '8px solid #000000',
          transform: `scale(${squash}, ${stretch})`,
        }}
      />

      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          bottom: 0,
          height: 300,
          background: '#3ecf5a',
          borderTop: '10px solid #000000',
        }}
      />
    </AbsoluteFill>
  );
}

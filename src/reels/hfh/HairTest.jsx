import {ThreeCanvas} from '@remotion/three';
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {Person, Cam} from '../Blocky.jsx';
export const HairTest = () => (
  <AbsoluteFill style={{background: '#8fb8d8'}}>
    <ThreeCanvas width={1080} height={1920} shadows>
      <Cam pos={[0, 2.35, 3.4]} look={[0, 2.3, 0]} fov={34} />
      <hemisphereLight args={['#ffffff', '#776655', 1.1]} />
      <directionalLight position={[3, 6, 5]} intensity={2.4} castShadow />
      {[['side', '#2a1d14', '#c68b59'], ['spiky', '#111', '#f5cd8a'], ['messy', '#c9a14a', '#f2c79b'], ['bun', '#5a3a20', '#8d5a3b']].map(([st, c, sk], i) => (
        <Person key={st} p={[-0.5 + (i % 2) * 1.0, i < 2 ? 1.25 : 0.15, 0]} ry={(i % 2 ? -1 : 1) * 0.35} hairStyle={st} hair={c} skin={sk} mood={['happy', 'calm', 'surprised', 'neutral'][i]} scale={0.62} />
      ))}
    </ThreeCanvas>
  </AbsoluteFill>
);

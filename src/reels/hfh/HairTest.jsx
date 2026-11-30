import {ThreeCanvas} from '@remotion/three';
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {Person, Cam} from '../Blocky.jsx';
// Close-up of Noah's hair from four angles
const NOAH = {skin: '#c68b59', shirt: '#2f6fd6', pants: '#2b2f3a', hair: '#2b1b12', hairStyle: 'spiky', shoes: '#e9e6df'};
export const HairTest = () => (
  <AbsoluteFill style={{background: '#8fb8d8'}}>
    <ThreeCanvas width={1080} height={1920} shadows>
      <Cam pos={[0, 2.0, 9]} look={[0, 1.9, 0]} fov={40} />
      <hemisphereLight args={['#ffffff', '#776655', 1.1]} />
      <directionalLight position={[3, 6, 5]} intensity={2.4} castShadow />
      {[0.35, -0.5, 1.5, 3.14].map((ry, i) => <Person key={i} {...NOAH} p={[-1.65 + i * 1.1, 0, 0]} ry={ry} mood="calm" armR={i === 1 ? -1.4 : 0} walk={i === 2 ? 1.2 : 0} />)}
    </ThreeCanvas>
  </AbsoluteFill>
);

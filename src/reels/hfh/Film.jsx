// The "camera film" for Heroes for Hire: soft reflections from a studio environment, then
// ambient occlusion (contact shadows in corners), depth of field on the shot's subject, bloom on
// lights and glows, ACES tone mapping, a warm grade and a vignette. Drop <Film focus={[x,y,z]} />
// inside a ThreeCanvas; focus is usually the shot's look-at point.
import React, {useLayoutEffect} from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {EffectComposer, N8AO, DepthOfField, Bloom, ToneMapping, HueSaturation, BrightnessContrast, Vignette} from '@react-three/postprocessing';
import {ToneMappingMode} from 'postprocessing';
import {Dust} from './worldKit.jsx';

let envTex = null; // one PMREM environment per renderer is plenty
const Env = ({intensity}) => {
  const {gl, scene} = useThree();
  useLayoutEffect(() => {
    if (!envTex) { const pm = new THREE.PMREMGenerator(gl); envTex = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); }
    scene.environment = envTex; scene.environmentIntensity = intensity;
  });
  return null;
};

export const Film = ({focus = [0, 1.5, 0], blur = 1.6, env = 0.22, warm = 0.06, bloom = 0.6, ao = 1, dust = 1}) => (
  <>
    <Env intensity={env} />
    {dust ? <Dust at={focus} /> : null}
    <EffectComposer multisampling={0} enableNormalPass={false}>
      {ao ? <N8AO aoRadius={0.45} intensity={1.8 * ao} distanceFalloff={0.5} quality="high" /> : <></>}
      <DepthOfField target={focus} focalLength={0.035} bokehScale={blur} />
      <Bloom intensity={bloom} luminanceThreshold={0.95} luminanceSmoothing={0.2} mipmapBlur />
      <ToneMapping mode={ToneMappingMode.ACES_FILMIC} />
      <HueSaturation saturation={0.22} hue={-warm * 0.15} />
      <BrightnessContrast brightness={-0.03} contrast={0.16} />
      <Vignette offset={0.32} darkness={0.55} />
    </EffectComposer>
  </>
);

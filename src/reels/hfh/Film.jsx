// The "camera film" for Heroes for Hire: soft reflections from a studio environment, then
// ambient occlusion (contact shadows in corners), depth of field on the shot's subject, bloom on
// lights and glows, ACES tone mapping, a warm grade and a vignette. Drop <Film focus={[x,y,z]} />
// inside a ThreeCanvas; focus is usually the shot's look-at point.
import React, {useLayoutEffect} from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {HDRLoader} from 'three/examples/jsm/loaders/HDRLoader.js';
import {useLoader} from '@react-three/fiber';
import {staticFile} from 'remotion';
import {EffectComposer, N8AO, DepthOfField, Bloom, ToneMapping, HueSaturation, BrightnessContrast, Vignette} from '@react-three/postprocessing';
import {ToneMappingMode} from 'postprocessing';
import {Dust} from './worldKit.jsx';

// Real photographed skies (Poly Haven, CC0) light every scene, picked by the shot's mood from its background colour.
const HDR = {day: 'pedestrian_overpass_1k.hdr', bridge: 'san_giuseppe_bridge_2k.hdr', sunset: 'venice_sunset_1k.hdr', dawn: 'blouberg_sunrise_2_1k.hdr', night: 'moonless_golf_1k.hdr', overcast: 'quarry_01_1k.hdr'};
export const moodOf = (bg = '#8fb8d8') => { const c = new THREE.Color(bg), hsl = c.getHSL({}); if (hsl.l < 0.16) return 'night'; if (hsl.h < 0.12 && hsl.s > 0.35) return 'sunset'; return 'day'; };
const pm = new WeakMap();
const Env = ({mood, intensity, background}) => {
  const {gl, scene} = useThree();
  const hdr = useLoader(HDRLoader, staticFile(`hfh-assets/${HDR[mood]}`));
  useLayoutEffect(() => {
    let byRenderer = pm.get(gl); if (!byRenderer) pm.set(gl, (byRenderer = {}));
    if (!byRenderer[mood]) { const g = new THREE.PMREMGenerator(gl); hdr.mapping = THREE.EquirectangularReflectionMapping; byRenderer[mood] = g.fromEquirectangular(hdr).texture; g.dispose(); }
    scene.environment = byRenderer[mood]; scene.environmentIntensity = intensity;
    if (background) { hdr.mapping = THREE.EquirectangularReflectionMapping; scene.background = hdr; scene.backgroundIntensity = 0.9; scene.backgroundBlurriness = 0.02; }
  });
  return null;
};

export const Film = ({focus = [0, 1.5, 0], blur = 1.6, env = 0.55, warm = 0.06, bloom = 0.6, ao = 1, dust = 1, bg, mood, sky = false}) => (
  <>
    <Env mood={mood || moodOf(bg)} intensity={env} background={sky} />
    {dust ? <Dust at={focus} /> : null}
    <EffectComposer multisampling={0} enableNormalPass={false}>
      {ao ? <N8AO aoRadius={0.45} intensity={1.8 * ao} distanceFalloff={0.5} quality="low" halfRes /> : <></>}
      <DepthOfField target={focus} focalLength={0.035} bokehScale={blur} />
      <Bloom intensity={bloom} luminanceThreshold={0.95} luminanceSmoothing={0.2} mipmapBlur />
      <ToneMapping mode={ToneMappingMode.ACES_FILMIC} />
      <HueSaturation saturation={0.22} hue={-warm * 0.15} />
      <BrightnessContrast brightness={-0.03} contrast={0.16} />
      <Vignette offset={0.32} darkness={0.55} />
    </EffectComposer>
  </>
);

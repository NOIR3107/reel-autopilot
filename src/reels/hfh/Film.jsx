// The "camera film" for Heroes for Hire: soft reflections from a studio environment, then
// ambient occlusion (contact shadows in corners), depth of field on the shot's subject, bloom on
// lights and glows, ACES tone mapping, a warm grade and a vignette. Drop <Film focus={[x,y,z]} />
// inside a ThreeCanvas; focus is usually the shot's look-at point.
import React, {useLayoutEffect, useEffect} from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {HDRLoader} from 'three/examples/jsm/loaders/HDRLoader.js';
import {useLoader} from '@react-three/fiber';
import {staticFile, delayRender, continueRender} from 'remotion';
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

// Bright, sharp, Roblox-story look: soft contact shadows, gentle glow on lights, clean colour. No blur, no heavy vignette.
// The effect stack draws nothing on the very first frame a browser tab renders, which left blank frames at the
// start of every render chunk. On mount, run the canvas a few times before Remotion takes the picture.
const WarmUp = () => {
  const advance = useThree((s) => s.advance);
  useEffect(() => {
    const h = delayRender('film warm-up'); let n = 0;
    const tick = () => { advance(performance.now()); if (++n < 4) requestAnimationFrame(tick); else continueRender(h); };
    requestAnimationFrame(tick);
  }, [advance]);
  return null;
};
export const Film = ({focus=[0,1.5,0], env=0.9, bloom=0.35, ao=1, dust=0, bg, mood, sky=false}) => {
  const m = mood || moodOf(bg);
  return (<>
    <Env mood={m === 'night' ? 'overcast' : m} intensity={m === 'night' ? env * 0.12 : env} background={sky}/>{dust ? <Dust at={focus}/> : null}
    {m === 'night' ? <hemisphereLight args={['#5f7fc0', '#1a1424', 0.35]} /> : null}
    <WarmUp />
    <EffectComposer multisampling={0} enableNormalPass={false}>
      {ao ? <N8AO aoRadius={0.35} intensity={1.1*ao} distanceFalloff={0.5} quality="low" halfRes /> : <></>}
      <Bloom intensity={bloom} luminanceThreshold={1.0} luminanceSmoothing={0.2} mipmapBlur />
      <ToneMapping mode={ToneMappingMode.AGX} />
      <HueSaturation saturation={0.28} />
      <BrightnessContrast brightness={0.02} contrast={0.08} />
      <Vignette offset={0.5} darkness={0.25} />
    </EffectComposer></>);
};

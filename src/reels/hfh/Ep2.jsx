// Heroes for Hire, episode 2: "I Am Captain Halo". Narrator: Halo (Doctor Ordinal speaks lines 28-29).
// Scenes are keyed to voiceover line starts (series/hfh/ep2-timing.json), captions to word starts.
import {ThreeCanvas} from '@remotion/three';
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame} from 'remotion';
import '@fontsource/montserrat/900.css';
import {Person, Cape, Cam, M, S, Car, Tree, textTex} from '../Blocky.jsx';
import {Halo, GoldRing, useStreet, Sun, Room, Table, Chair, Lamp, RiverBridge, SchoolBus, Backdrop, Shelf, Plant, Rug, Frame, NOAH, THEO, HALO_LOOK, K, scoreTex} from './Ep1.jsx';
import {Film} from './Film.jsx';
import {glowTex, StreetLife} from './worldKit.jsx';
import timing from '../../../series/hfh/ep2-timing.json';

const FPS = 30, clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'};
export const ep2Seconds = () => timing.dur;
const L = timing.lines;
const lt = (i) => L[Math.min(i, L.length - 1)];

// young Halo, the intern: lab coat, no cape, no ring
const INTERN = {...HALO_LOOK, shirt: '#f4f6f8', jacket: '#ffffff', pants: '#3a4150', shoes: '#2a2523', belt: '#2a2523', print: undefined};
const ORDINAL = {skin: '#d9b48f', shirt: '#2b1f46', pants: '#1c1530', hair: '#9a9aa6', hairStyle: 'side', shoes: '#111', belt: '#7d5cff'};
const SEVEN = [ // the rest of the Bright Seven: Ironvein, Gale, Hush, Mirror, Lantern
  {skin: '#a7b0ba', shirt: '#6f7a86', pants: '#4b545e', hair: '#3a3f46', hairStyle: 'none', cape: null},
  {skin: '#f2c79b', shirt: '#59c7e0', pants: '#2c6e8a', hair: '#e8eef2', hairStyle: 'messy', cape: '#bfeaf5'},
  {skin: '#8d5a3b', shirt: '#1d1d22', pants: '#1d1d22', hair: '#111', hairStyle: 'bun', cape: '#3a3a44'},
  {skin: '#e8c4a0', shirt: '#cfd6de', pants: '#9aa4ae', hair: '#d0d6dc', hairStyle: 'side', cape: null},
  {skin: '#c68b59', shirt: '#ffcf3a', pants: '#8a5a12', hair: '#2a1d14', hairStyle: 'spiky', cape: '#ffe9a0'},
];

// Doctor Ordinal: purple suit, silver mask with a violet eye slit, branching light behind him
const Ordinal = ({p, ry = 0, time, talk = 0, branches = 1}) => (
  <group position={p} rotation={[0, ry, 0]}>
    <group scale={K}>
      <Person {...ORDINAL} time={time} seed={11} talk={0} mood="neutral" />
      <Cape color="#3b2a5a" time={time} speed={0.3} />
      <mesh position={[0, 4.72 * S, 0.66 * S]}><boxGeometry args={[1.16 * S, 0.95 * S, 0.08 * S]} /><M c="#b9bec6" m={0.8} r={0.25} /></mesh>
      <mesh position={[0, 4.86 * S, 0.71 * S]}><boxGeometry args={[0.9 * S, 0.12 * S, 0.02 * S]} /><meshBasicMaterial color="#b28cff" toneMapped={false} /></mesh>
      <mesh position={[0, 4.42 * S, 0.71 * S]} scale={[1, 0.3 + talk * Math.abs(Math.sin(time * 14)) * 0.9, 1]}><boxGeometry args={[0.36 * S, 0.1 * S, 0.02 * S]} /><M c="#1a1a1f" /></mesh>
    </group>
    {/* every choice splitting: thin violet branches growing behind him */}
    {Array.from({length: 14}, (_, k) => { const a = (k / 14) * Math.PI - Math.PI / 2 + Math.sin(k * 7) * 0.1, len = (0.6 + (k % 4) * 0.35) * branches; return (
      <group key={k} position={[0, 1.6, -0.5]} rotation={[0, 0, a]}>
        <mesh position={[0, len / 2, 0]}><boxGeometry args={[0.02, len, 0.02]} /><meshBasicMaterial color="#9d7bff" toneMapped={false} transparent opacity={0.7} /></mesh>
        {[-0.5, 0.5].map((b) => <mesh key={b} position={[Math.sin(b) * len * 0.25, len + Math.cos(b) * len * 0.25, 0]} rotation={[0, 0, -b]}><boxGeometry args={[0.015, len * 0.5, 0.015]} /><meshBasicMaterial color="#c9b3ff" toneMapped={false} transparent opacity={0.55} /></mesh>)}
      </group>); })}
    <pointLight position={[0, 1.8, 0.6]} color="#a17bff" intensity={2.5} distance={4} />
  </group>
);

// The Loop: a curved tunnel under Geneva, blue magnets along a beam pipe, ring lights on the walls
const LOOP_R = 30;
const LoopTunnel = ({t, overload = 0}) => (
  <group position={[-LOOP_R, 0, 0]}>
    <mesh rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[LOOP_R, 2.6, 24, 160]} /><meshStandardMaterial color="#9aa3ad" side={THREE.BackSide} roughness={0.7} /></mesh>
    <mesh position={[0, -2.15, 0]} rotation={[-Math.PI / 2, 0, 0]}><ringGeometry args={[LOOP_R - 1.6, LOOP_R + 1.6, 160]} /><M c="#5f666e" r={0.9} /></mesh>
    {Array.from({length: 40}, (_, k) => { const a = (k / 40) * Math.PI * 2; return (
      <group key={k} position={[Math.cos(a) * LOOP_R, 0, Math.sin(a) * LOOP_R]} rotation={[0, -a, 0]}>
        <mesh position={[1.35, -1.1, 0]}><boxGeometry args={[0.9, 0.9, 2.6]} /><M c="#2f6fd6" m={0.4} r={0.35} /></mesh>
        <mesh position={[1.35, -1.1, 1.35]}><boxGeometry args={[0.65, 0.65, 0.08]} /><M c="#c9ced4" m={0.7} /></mesh>
        <mesh position={[0, 2.35, 0]}><boxGeometry args={[0.9, 0.08, 0.3]} /><meshBasicMaterial color={overload > 0.5 && (k + Math.floor(t * 12)) % 3 === 0 ? '#ff3a3a' : '#e8f4ff'} toneMapped={false} /></mesh>
        <mesh position={[-2.25, 0.2, 0]}><boxGeometry args={[0.25, 0.5, 0.4]} /><M c="#f2c418" /></mesh>
      </group>); })}
    {/* beam pipe */}
    <mesh position={[0, -0.5, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[LOOP_R + 1.35, 0.16, 10, 200]} /><M c="#c9ced4" m={0.8} r={0.25} /></mesh>
    <mesh position={[0, -0.3, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[LOOP_R + 1.35, 0.05 + overload * 0.1, 6, 200]} /><meshBasicMaterial color={overload > 0 ? '#bfe6ff' : '#5ab0ff'} toneMapped={false} transparent opacity={0.5 + overload * 0.5} /></mesh>
    {[0, 1, 2, 3].map((k) => <pointLight key={k} position={[Math.cos((k - 1.5) * 0.08) * LOOP_R, 1.8, Math.sin((k - 1.5) * 0.08) * LOOP_R]} intensity={overload ? 3 + Math.sin(t * 30) * 2 : 4} distance={9} color={overload > 0.5 ? '#ff7a6a' : '#dceeff'} />)}
  </group>
);
// the open core of the Loop: a gold ring of light where time runs in a circle (used for the push)
const LoopCore = ({p, t}) => (
  <group position={p}>
    {[0, 1, 2].map((k) => <mesh key={k} rotation={[0, 0, t * (0.6 + k * 0.4) * (k % 2 ? -1 : 1)]}><torusGeometry args={[1.5 + k * 0.25, 0.06, 10, 64]} /><meshBasicMaterial color={['#ffd86b', '#ffe9b0', '#ff9a3a'][k]} toneMapped={false} /></mesh>)}
    <mesh><circleGeometry args={[1.45, 48]} /><meshBasicMaterial color="#fff6d8" toneMapped={false} transparent opacity={0.85} /></mesh>
    <pointLight intensity={14} distance={10} color="#ffd86b" />
  </group>
);

const Night = ({i = 0.5}) => (
  <>
    <hemisphereLight args={['#8fa4d8', '#1a1420', i]} />
    <directionalLight position={[-8, 14, 6]} intensity={0.9} color="#9fb6ff" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-20} shadow-camera-right={20} shadow-camera-top={20} shadow-camera-bottom={-20} />
  </>
);
// lit windows on the city's far towers at night
const NightCity = () => (
  <>
    {Array.from({length: 26}, (_, i) => { const x = ((i * 37) % 13 - 6) * 9, z = -30 - Math.floor(i / 13) * 22, h = 18 + (i * 7) % 20; return (
      <group key={i} position={[x, h / 2 - 6, z]}>
        <mesh><boxGeometry args={[7, h, 7]} /><M c={['#1d2233', '#252b3f', '#1a1e2c'][i % 3]} r={0.9} /></mesh>
        {Array.from({length: 18}, (_, w) => ((w * 13 + i * 5) % 7 < 3) && <mesh key={w} position={[-2.4 + (w % 4) * 1.6, -h / 2 + 2 + Math.floor(w / 4) * 3.2, 3.52]}><planeGeometry args={[0.8, 1.1]} /><meshBasicMaterial color={w % 5 ? '#ffd78a' : '#9fd0ff'} toneMapped={false} /></mesh>)}
      </group>); })}
  </>
);
const Rooftop = ({w = 8, d = 8}) => (
  <group>
    <mesh position={[0, -0.25, 0]} receiveShadow><boxGeometry args={[w, 0.5, d]} /><M c="#4a4f5a" r={0.95} /></mesh>
    {[[0, 0.35, d / 2, w, 0.7, 0.2], [0, 0.35, -d / 2, w, 0.7, 0.2], [w / 2, 0.35, 0, 0.2, 0.7, d], [-w / 2, 0.35, 0, 0.2, 0.7, d]].map(([x, y, z, a, b, c], k) => <mesh key={k} position={[x, y, z]} castShadow><boxGeometry args={[a, b, c]} /><M c="#5b616c" /></mesh>)}
    <mesh position={[-2.2, 0.6, -2.4]} castShadow><boxGeometry args={[1.6, 1.2, 1.2]} /><M c="#6c727d" m={0.3} /></mesh>
    {[0, 1, 2].map((k) => <mesh key={k} position={[-2.2 - 0.5 + k * 0.5, 1.25, -2.4]}><cylinderGeometry args={[0.18, 0.18, 0.1, 16]} /><M c="#3a3f46" /></mesh>)}
    <mesh position={[2.6, 1.6, -2.8]}><cylinderGeometry args={[0.04, 0.04, 3.2, 6]} /><M c="#8a8f98" m={0.6} /></mesh>
    <mesh position={[2.6, 3.25, -2.8]}><sphereGeometry args={[0.08, 8, 8]} /><meshBasicMaterial color="#ff3a3a" toneMapped={false} /></mesh>
  </group>
);
// Halo's apartment: penthouse with a city window, trophies, a TV
const Apartment = ({tex, children}) => (
  <Room wall="#2c2f3a" floor="#3a2c22" windowLight="#16203a">
    <Shelf p={[-3.4, 0, -3.6]} /><Plant p={[3.6, 0, -3.4]} /><Rug p={[0, 0.004, 0.3]} c="#7a5a2a" />
    <Frame p={[-1.6, 2.1, -3.92]} c="#d9a53a" /><Lamp p={[0, 2.9, 0]} i={3} />
    {[-0.8, -0.4, 0].map((x, k) => <mesh key={k} position={[-3.4 + x * 0.6 + 0.3, 1.55, -3.55]}><cylinderGeometry args={[0.06, 0.1, 0.3, 12]} /><M c="#e0b23a" m={0.8} r={0.25} /></mesh>)}
    <mesh position={[3.2, 1.4, -1]} rotation={[0, -Math.PI / 2, 0]}><boxGeometry args={[2.2, 1.3, 0.08]} /><M c="#111" /></mesh>
    <mesh position={[3.15, 1.4, -1]} rotation={[0, -Math.PI / 2, 0]}><planeGeometry args={[2.05, 1.15]} /><meshBasicMaterial map={tex.score} toneMapped={false} /></mesh>
    <mesh position={[0, 0.35, 1.6]}><boxGeometry args={[2.8, 0.5, 0.9]} /><M c="#e8e2d6" r={0.9} /></mesh>
    <mesh position={[0, 0.75, 2.0]}><boxGeometry args={[2.8, 0.8, 0.2]} /><M c="#e8e2d6" r={0.9} /></mesh>
    {children}
  </Room>
);
const Crane = ({t}) => (
  <group>
    {Array.from({length: 14}, (_, k) => <group key={k} position={[0, k * 1.2, 0]}>
      {[[-0.45, -0.45], [0.45, -0.45], [-0.45, 0.45], [0.45, 0.45]].map(([x, z], j) => <mesh key={j} position={[x, 0.6, z]}><boxGeometry args={[0.1, 1.2, 0.1]} /><M c="#f2c418" /></mesh>)}
      <mesh position={[0, 0.6, 0.45]} rotation={[0, 0, 0.9]}><boxGeometry args={[0.06, 1.45, 0.06]} /><M c="#e0b010" /></mesh>
      <mesh position={[0, 0.6, -0.45]} rotation={[0, 0, -0.9]}><boxGeometry args={[0.06, 1.45, 0.06]} /><M c="#e0b010" /></mesh>
    </group>)}
    <mesh position={[3.5, 17.2, 0]}><boxGeometry args={[12, 0.5, 0.8]} /><M c="#f2c418" /></mesh>
    <mesh position={[-3.2, 16.8, 0]}><boxGeometry args={[1.6, 1.2, 1.2]} /><M c="#6c727d" /></mesh>
    <mesh position={[0.9, 17.2, 0.45]}><cylinderGeometry args={[0.12, 0.12, 0.14, 6]} /><M c="#9aa0a8" m={0.8} /></mesh>
    <mesh position={[8 + Math.sin(t) * 0.1, 13, 0]}><boxGeometry args={[0.04, 8, 0.04]} /><M c="#222" /></mesh>
    <mesh position={[8 + Math.sin(t) * 0.1, 8.8, 0]}><boxGeometry args={[2.4, 0.6, 0.6]} /><M c="#8a5a34" /></mesh>
  </group>
);
const Fire = ({p, t, s = 1, a = 1}) => a <= 0 ? null : (
  <group position={p} scale={s * a}>
    {/* flames: soft additive glow sprites that rise, shrink and cool from white-yellow to deep orange */}
    {Array.from({length: 22}, (_, k) => { const u = (t * 1.8 + k * 0.137) % 1, w = Math.sin(k * 2.1 + t * 3) * 0.35 * (1 - u); return <sprite key={k} position={[w, 0.25 + u * 1.9, Math.cos(k * 1.7 + t * 2.6) * 0.3 * (1 - u)]} scale={[(1.1 - u * 0.8) * (k % 3 ? 1 : 0.7), (1.5 - u * 0.9), 1]}><spriteMaterial map={glowTex()} color={u < 0.25 ? '#ffe9a0' : u < 0.55 ? '#ffa23a' : '#ff5a14'} blending={THREE.AdditiveBlending} transparent opacity={(1 - u) * 0.75} depthWrite={false} toneMapped={false} /></sprite>; })}
    {/* bright base glow on the ground */}
    <sprite position={[0, 0.35, 0]} scale={[2.2, 1.1, 1]}><spriteMaterial map={glowTex()} color="#ffb24a" blending={THREE.AdditiveBlending} transparent opacity={0.8 + Math.sin(t * 13) * 0.1} depthWrite={false} toneMapped={false} /></sprite>
    {/* smoke rising, growing and fading */}
    {Array.from({length: 10}, (_, k) => { const u = (t * 0.35 + k * 0.1) % 1; return <mesh key={`s${k}`} position={[Math.sin(k * 3.1) * 0.4 + u * 0.8, 1.8 + u * 5, Math.cos(k * 2.3) * 0.4]} scale={0.5 + u * 1.8}><icosahedronGeometry args={[0.5, 1]} /><meshStandardMaterial color="#2a2624" roughness={1} transparent opacity={(1 - u) * 0.45} depthWrite={false} /></mesh>; })}
    {/* embers */}
    {Array.from({length: 16}, (_, k) => { const u = (t * 0.6 + k * 0.063) % 1; return <mesh key={`e${k}`} position={[Math.sin(k * 5.3 + u * 6) * (0.3 + u), 0.6 + u * 4, Math.cos(k * 4.1 + u * 5) * (0.3 + u)]}><boxGeometry args={[0.04, 0.04, 0.04]} /><meshBasicMaterial color="#ffcf6a" toneMapped={false} transparent opacity={1 - u} /></mesh>; })}
    <pointLight position={[0, 1, 0]} color="#ff8a1a" intensity={10 + Math.sin(t * 17) * 2 + Math.sin(t * 7.3) * 2} distance={8} />
  </group>
);
const Confetti = ({t}) => Array.from({length: 60}, (_, k) => <mesh key={k} position={[Math.sin(k * 3.7) * 6, 9 - ((t * (1 + (k % 5) * 0.2) + k * 0.4) % 9), -4 + Math.cos(k * 2.3) * 6]} rotation={[t * 3 + k, t * 2, k]}><planeGeometry args={[0.14, 0.08]} /><meshBasicMaterial color={['#ffd86b', '#ffffff', '#ff6b6b', '#6bc7ff'][k % 4]} side={THREE.DoubleSide} /></mesh>);

const shots = (t, tex, street) => {
  // 0-1: night; Halo stands on a rooftop edge above the glowing city
  if (t < lt(2)) {
    const k = (t - lt(0)) / (lt(2) - lt(0));
    return {bg: '#0b1020', fog: ['#141a30', 30, 120], cam: {pos: [3.2 - k * 1.2, 1.2 + k * 0.4, 6.5 - k * 2], look: [0, 1.6, 0], fov: 44}, scene: <>
      <Night /><NightCity /><Rooftop />
      <Halo p={[0, 0, 0.8]} time={t} mood="calm" look={[0.2, 0.1]} capeSpeed={0.9} />
    </>};
  }
  // 2-5: close on Halo, talking; on "a bus, a bullet, a bridge" a bullet stops and rewinds in front of him
  if (t < lt(6)) {
    const tb = lt(5), bx = t < tb ? 3 : t < tb + 0.5 ? 3 - (t - tb) * 5 : 0.5 + (t - tb - 0.5) * 6;
    return {bg: '#0b1020', fog: ['#141a30', 30, 120], cam: t < lt(4) ? {pos: [0.3, 2.1, 2.4], look: [0, 2.05, 0.8], fov: 36} : {pos: [1.6, 1.9, 3.2], look: [0.3, 1.8, 0.8], fov: 40}, scene: <>
      <Night i={0.7} /><NightCity /><Rooftop />
      <Halo p={[0, 0, 0.8]} time={t} mood={t > lt(4) ? 'happy' : 'calm'} talk={1} armR={t >= tb ? -1.5 : 0} capeSpeed={0.9} />
      {t >= tb && <mesh position={[bx, 1.95, 1.4]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.03, 0.03, 0.12, 12]} /><M c="#d6a24a" m={0.9} r={0.2} /></mesh>}
      <GoldRing p={[0.55, 1.95, 1.4]} age={t - tb - 0.5} size={1.2} />
    </>};
  }
  // 6-10: Geneva, the Loop; the intern with coffee, the overload, his heart stops, the coffee rewinds
  if (t < lt(11)) {
    const over = interpolate(t, [lt(8), lt(8) + 0.5], [0, 1], clamp) * (t < lt(10) ? 1 : 0);
    const down = t >= lt(9), rew = t >= lt(10) ? interpolate(t, [lt(10) + 0.6, lt(10) + 1.6], [0, 1], clamp) : 0;
    const flash = t > lt(8) + 0.4 && t < lt(9) ? Math.max(0, Math.sin(t * 40)) : 0;
    const cam = t < lt(8) ? {pos: [0.6, -0.5, 4.2 - (t - lt(6)) * 0.3], look: [-0.4, -0.9, -0.8], fov: 44} : t < lt(9) ? {pos: [0.4 + Math.sin(t * 50) * 0.04, -0.6, 3.0], look: [-0.2, -0.8, -0.8], fov: 46} : t < lt(10) ? {pos: [-0.2, 0.8, 0.6], look: [-0.2, -2.0, -0.5], fov: 44} : {pos: [-0.3, -0.6, 0.9], look: [-1.55, -1.15, -0.6], fov: 34};
    return {bg: '#0e1420', cam, scene: <>
      <hemisphereLight args={['#dceeff', '#1a1c22', 0.5 + flash]} />
      <LoopTunnel t={t} overload={over} />
      {down
        ? <group position={[-0.2, -2.05, -0.4]} rotation={[-Math.PI / 2, 0, 0.3]}><Person scale={K} {...INTERN} time={t} seed={9} eyes={t > lt(10) + 0.3 ? 1 : 0} mood={t > lt(10) ? 'surprised' : 'neutral'} armL={-0.3} armR={0.4} /></group>
        : <Person scale={K} {...INTERN} p={[-0.2, -2.13, -0.6]} ry={-0.6} time={t} seed={9} mood={over > 0 ? 'scared' : 'calm'} armR={-1.1} look={over > 0 ? [0.4, 0.5] : [0.3, -0.3]} />}
      {/* the coffee: on the bench, spilled, then back in the cup */}
      <mesh position={[-1.55, -1.25, -0.6]}><boxGeometry args={[0.6, 0.06, 1.4]} /><M c="#c9ced4" m={0.5} /></mesh>
      {[[-0.25, -0.6], [0.25, -0.6], [-0.25, 0.6], [0.25, 0.6]].map(([x, z], k) => <mesh key={k} position={[-1.55 + x, -1.7, -0.6 + z]}><boxGeometry args={[0.05, 0.85, 0.05]} /><M c="#8a8f98" /></mesh>)}
      {(down || rew > 0)
        ? <group position={[-1.55 + (1 - rew) * 0.2, -1.12 - (1 - rew) * 0.05, -0.6]} rotation={[0, 0, (1 - rew) * Math.PI / 2]}><mesh><cylinderGeometry args={[0.08, 0.065, 0.2, 16, 1, true]} /><meshStandardMaterial color="#f4f1ea" side={THREE.DoubleSide} /></mesh><mesh position={[0, -0.02 + rew * 0.09, 0]} scale={[1, Math.max(0.01, rew), 1]}><cylinderGeometry args={[0.075, 0.07, 0.04, 16]} /><M c="#4a2c18" /></mesh></group>
        : <group position={[-1.55, -1.12, -0.6]}><mesh><cylinderGeometry args={[0.08, 0.065, 0.2, 16, 1, true]} /><meshStandardMaterial color="#f4f1ea" side={THREE.DoubleSide} /></mesh><mesh position={[0, 0.07, 0]}><cylinderGeometry args={[0.075, 0.07, 0.04, 16]} /><M c="#4a2c18" /></mesh></group>}
      {(down && rew < 1) && <mesh position={[-1.35 + (1 - rew) * 0.15, -1.21, -0.6]} rotation={[-Math.PI / 2, 0, 0]} scale={1 - rew}><circleGeometry args={[0.3, 20]} /><M c="#3a2010" r={0.2} /></mesh>}
      <GoldRing p={[-1.55, -1.0, -0.6]} age={t - lt(10) - 0.6} size={0.9} />
    </>};
  }
  // 11-13: the early years; a parade, then the lunchbox
  if (t < lt(14)) {
    if (t >= lt(13)) return {bg: '#f4e3c2', cam: {pos: [0.4, 0.55, 1.9 - (t - lt(13)) * 0.15], look: [0, 0.22, 0], fov: 40}, scene: <>
      <hemisphereLight args={['#fff6e6', '#8a6a4a', 1.2]} /><directionalLight position={[2, 4, 3]} intensity={1.5} castShadow />
      <mesh position={[0, -0.02, 0]} receiveShadow><boxGeometry args={[4, 0.04, 3]} /><M c="#c89b6a" /></mesh>
      <mesh position={[0, 0.2, 0]} castShadow><boxGeometry args={[0.9, 0.4, 0.3]} /><M c="#d9a53a" r={0.4} /></mesh>
      <mesh position={[0, 0.2, 0.152]}><planeGeometry args={[0.78, 0.34]} /><meshBasicMaterial map={tex.lunch} toneMapped={false} /></mesh>
      <mesh position={[0, 0.46, 0]}><torusGeometry args={[0.14, 0.025, 8, 24, Math.PI]} /><M c="#8a8f98" m={0.7} /></mesh>
      <mesh position={[0.9, 0.06, 0.2]} rotation={[0, 0.6, 0]}><boxGeometry args={[0.5, 0.08, 0.35]} /><M c="#e74c3c" /></mesh>
    </>};
    return {bg: '#9fc8ee', fog: ['#c8dcef', 25, 90], cam: {pos: [-4.2, 2.6, 6 - (t - lt(11)) * 0.5], look: [0, 2.4, 0], fov: 48}, scene: <>
      <Sun /><primitive object={street} /><StreetLife t={t} /><Backdrop t={t} />
      <mesh position={[0, 0.6, (t - lt(11)) * 0.6]} castShadow><boxGeometry args={[3, 1, 5]} /><M c="#f4f1e8" /></mesh>
      <mesh position={[0, 1.15, (t - lt(11)) * 0.6 + 2.5]}><boxGeometry args={[3.04, 0.2, 0.04]} /><M c="#d9a53a" /></mesh>
      <Halo p={[0, 1.1, (t - lt(11)) * 0.6]} time={t} mood="happy" armR={-2.6 + Math.sin(t * 6) * 0.3} capeSpeed={0.6} />
      {Array.from({length: 12}, (_, k) => <Person key={k} scale={K} p={[(k % 2 ? 1 : -1) * (3.4 + (k % 3) * 0.6), 0.16, -6 + Math.floor(k / 2) * 2.2]} ry={(k % 2 ? -1 : 1) * Math.PI / 2} shirt={['#c0392b', '#2980b9', '#27ae60', '#8e44ad', '#e67e22', '#16a085'][k % 6]} hairStyle={['side', 'bun', 'messy', 'spiky'][k % 4]} time={t} seed={30 + k} mood="laugh" armR={-2.4 + Math.sin(t * 7 + k) * 0.4} armL={k % 3 ? 0 : -2.2} />)}
      <Confetti t={t} />
    </>};
  }
  // 14-16: Halo's apartment; the Scoreboard on TV, his number shrinking
  if (t < lt(17)) {
    return {bg: '#0c0d14', cam: t < lt(16) ? {pos: [-1.8, 1.6, 3.4], look: [1.5, 1.2, -0.6], fov: 44} : {pos: [1.6, 1.25, 1.2], look: [0, 1.0, 1.7], fov: 38}, scene: <>
      <hemisphereLight args={['#c9d4ff', '#0c0d14', 0.35]} />
      <Apartment tex={tex}>
        <pointLight position={[2.6, 1.4, -1]} color="#7aa6ff" intensity={5} distance={6} />
        <Person sit scale={K} {...HALO_LOOK} p={[0, 0.15, 1.6]} ry={Math.PI / 2 + 0.3} time={t} seed={9} mood={t > lt(16) ? 'sad' : 'neutral'} look={[0, -0.2]} />
      </Apartment>
    </>};
  }
  // 17-18: the Bright Seven laughing at him
  if (t < lt(19)) {
    return {bg: '#0f1424', fog: ['#141a30', 20, 90], cam: t < lt(18) ? {pos: [0, 1.5, 6.4], look: [0, 1.4, 0], fov: 48} : {pos: [-2.8, 1.9, 1.4], look: [-3.6, 1.95, -1.1], fov: 38}, scene: <>
      <Night i={0.8} /><NightCity /><Rooftop w={12} d={8} /><pointLight position={[0, 3, 3]} intensity={10} distance={12} color="#dfe6ff" />
      <Halo p={[0, 0, 1.6]} rot={[0, Math.PI, 0]} time={t} mood="sad" capeSpeed={0.4} />
      {SEVEN.map((h, k) => { const x = -3.6 + k * 1.8, big = k === 0 ? 1.18 : 1; return (
        <group key={k} position={[x, 0, -0.6 - Math.abs(x) * 0.15]} rotation={[0, -x * 0.08, 0]} scale={K * big}>
          <Person {...h} time={t} seed={40 + k} mood="laugh" talk={k === 0 && t >= lt(18) ? 1 : 0} armL={k % 2 ? -0.4 : 0} armR={k === 0 ? -1.2 : 0} headTilt={-0.15 + Math.sin(t * 9 + k) * 0.08} />
          {h.cape && <Cape color={h.cape} time={t} speed={0.4} />}
        </group>); })}
    </>};
  }
  // 19-21: his own disasters; the crane bolt at night, a gas line fire he rewinds
  if (t < lt(22)) {
    if (t < lt(20) + 1.6) return {bg: '#0b1020', fog: ['#141a30', 30, 120], cam: t < lt(20) ? {pos: [5, 14.5, 9], look: [1.5, 16, 0], fov: 46} : {pos: [2.2, 18.9, -1.6], look: [0.9, 18.5, 0.9], fov: 40}, scene: <>
      <Night /><NightCity /><Crane t={t} />
      <pointLight position={[2, 18.6, -1]} intensity={6} distance={5} color="#ffe2b0" /><group position={[0.9, 17.45, 0.95]} rotation={[0, Math.PI, 0]}><Halo p={[0, -0.05, 0]} time={t} mood="neutral" armR={-1.4} look={[0, -0.6]} capeSpeed={0.6} /></group>
      <mesh position={[0.9, 17.45, 0.6]} rotation={[0, 0, t * 4]}><boxGeometry args={[0.34, 0.05, 0.05]} /><M c="#9aa0a8" m={0.8} /></mesh>
    </>};
    const fire = interpolate(t, [lt(20) + 1.8, lt(20) + 2.2], [0, 1], clamp) * (1 - interpolate(t, [lt(21) + 0.6, lt(21) + 1.2], [0, 1], clamp));
    return {bg: '#0b1020', fog: ['#141a30', 25, 90], cam: {pos: [-3, 1.8, 7.5], look: [1.5, 1.2, -2], fov: 44}, scene: <>
      <Night i={0.6} /><primitive object={street} /><StreetLife t={t} /><NightCity />
      <mesh position={[2.6, 0.3, -2]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.16, 0.16, 3, 12]} /><M c="#e0b010" /></mesh>
      <Fire p={[2.6, 0.2, -2]} t={t} s={1.6} a={fire} />
      <Halo p={[-0.8, 0.16, 0]} time={t} mood={t > lt(21) + 1 ? 'calm' : 'neutral'} armR={t > lt(21) ? -1.5 : 0} look={[0.6, 0]} capeSpeed={0.7} />
      <GoldRing p={[2.6, 0.8, -2]} age={t - lt(21) - 0.6} size={4} />
    </>};
  }
  // 22-25: Westgate at dawn; he cuts the steel, the bus falls, the driver is thrown out first
  if (t < lt(26)) {
    if (t < lt(24)) return {bg: '#f0a868', fog: ['#e9b48a', 40, 160], cam: t < lt(23) ? {pos: [-14, 4, 22], look: [0, 0, 0], fov: 40} : {pos: [-2.2, -1.6, 7.0], look: [0.2, -1.3, 2.8], fov: 42}, scene: <>
      <Sun warm="#ffc58a" i={2.4} p={[-30, 10, 20]} />
      <RiverBridge snap={0} t={t} />
      <group position={[0.2, -2.7, 3.0]} rotation={[0, Math.PI, 0]}><Halo p={[0, 0, 0]} time={t} mood="neutral" armR={-2.4} armL={-0.6} look={[0, 0.8]} capeSpeed={0.5} /></group>
      {t >= lt(23) && Array.from({length: 16}, (_, k) => { const a = (t * 3 + k * 0.13) % 0.6; return <mesh key={k} position={[0.2 + Math.cos(k) * a * 2, -0.6 - a * a * 6, 2.5 + Math.sin(k * 1.3) * a]}><boxGeometry args={[0.03, 0.03, 0.03]} /><meshBasicMaterial color="#ffcf6a" toneMapped={false} /></mesh>; })}
      {t >= lt(23) && <pointLight position={[0.2, -0.6, 2.5]} color="#ffb84a" intensity={8} distance={4} />}
    </>};
    const tf = lt(24), fall = interpolate(t, [tf, tf + 1.2], [0, 1], clamp);
    return {bg: '#f0a868', fog: ['#e9b48a', 40, 160], cam: {pos: [-7, -1.5, 13], look: [0.5, -2.5, 0], fov: 46}, scene: <>
      <Sun warm="#ffc58a" i={2.6} p={[-30, 20, 20]} />
      <RiverBridge snap={1} t={t} />
      <SchoolBus p={[-0.3, 0.05 - fall * 4.5, 0]} rot={[0, Math.PI / 2, fall * 0.9]} />
      <group position={[-1.6 - fall * 1.2, 0.8 - fall * fall * 6.5, 0.4]} rotation={[fall * 4, 0, fall * 2]}><Person scale={K} skin="#e0ac85" shirt="#f2b51b" pants="#3a3f4b" hair="#5a3a20" hairStyle="bun" time={t} seed={7} mood="scared" armL={-2.6} armR={-2.2} /></group>
    </>};
  }
  // 26-30: Halo's apartment at night; Doctor Ordinal is waiting
  if (t < lt(31)) {
    const ordTalk = t >= lt(28) && t < lt(30);
    const cam = t < lt(28) ? {pos: [-2.2, 1.6, 3.6 - (t - lt(26)) * 0.2], look: [0.6, 1.3, -1.2], fov: 44} : ordTalk ? {pos: [0.2, 1.75, 0.8], look: [1.2, 1.7, -1.6], fov: 36} : {pos: [1.0, 1.7, -0.6], look: [-0.6, 1.7, 1.2], fov: 36};
    return {bg: '#0c0d14', cam, scene: <>
      <hemisphereLight args={['#c9d4ff', '#0c0d14', 0.35]} />
      <Apartment tex={tex}>
        <Ordinal p={[1.2, 0, -1.6]} ry={-0.5} time={t} talk={ordTalk ? 1 : 0} branches={interpolate(t, [lt(27), lt(27) + 1.2], [0, 1], clamp)} />
        <Halo p={[-0.6, 0, 1.2]} rot={[0, Math.PI - 0.6, 0]} time={t} mood={t >= lt(30) ? 'angry' : 'worried'} talk={t >= lt(30) ? 1 : 0} capeSpeed={0.3} />
      </Apartment>
    </>};
  }
  // 31-32: an alley at night; Theo hands over the photo for a stack of cash
  if (t < lt(33)) {
    return {bg: '#0b1020', fog: ['#141a30', 15, 60], cam: {pos: [4.9, 1.5, 2.6 - (t - lt(31)) * 0.2], look: [6.3, 1.2, -1.3], fov: 46}, scene: <>
      <Night i={0.45} /><primitive object={street} /><StreetLife t={t} /><NightCity />
      <pointLight position={[6.3, 3, -0.6]} color="#ffd59a" intensity={7} distance={6} castShadow />
      <Person scale={K} {...THEO} p={[5.7, 0.16, -1.2]} ry={1.2} time={t} seed={2} mood="worried" armR={-1.3} look={[0.4, -0.2]} />
      <Halo p={[7.0, 0.16, -1.4]} rot={[0, -1.6, 0]} time={t} mood="happy" armL={-1.3} capeSpeed={0.3} />
      <mesh position={[6.25, 1.05, -1.25]} rotation={[0, 1.2, 0]}><planeGeometry args={[0.26, 0.18]} /><meshBasicMaterial color="#f2efe6" side={THREE.DoubleSide} /></mesh>
      {t >= lt(32) && <mesh position={[6.5, 1.0, -1.35]}><boxGeometry args={[0.24, 0.08, 0.12]} /><M c="#2e8b57" /></mesh>}
    </>};
  }
  // 33-34: flying Noah over the city at night, then down into the Loop
  if (t < lt(35)) {
    if (t < lt(34)) return {bg: '#0b1020', fog: ['#141a30', 30, 140], cam: {pos: [1.2, 9.6, 4.0], look: [0.3, 9.0, 0], fov: 46}, scene: <>
      <Night /><primitive object={street} /><StreetLife t={t} /><NightCity />
      <group position={[0, 8.6 + Math.sin(t * 1.5) * 0.15, 0]} rotation={[0, 0.3, 0]}>
        <Halo p={[0, 0, 0]} time={t} mood="calm" armL={-1.7} capeSpeed={1.4} />
        <Person scale={K} {...NOAH} p={[0.6, -0.3, 0.4]} time={t} seed={1} mood="scared" armR={-2.0} look={[0, -0.8]} />
      </group>
    </>};
    return {bg: '#0e1420', cam: {pos: [0.2, -0.9, 3.4 - (t - lt(34)) * 0.6], look: [0, -1.3, -1], fov: 46}, scene: <>
      <hemisphereLight args={['#dceeff', '#1a1c22', 0.5]} />
      <LoopTunnel t={t} />
      <Halo p={[-0.4, -2.13, -1]} time={t} mood="calm" armL={-1.0} capeSpeed={0.3} />
      <Person scale={K} {...NOAH} p={[0.4, -2.13, -1]} time={t} seed={1} mood="worried" look={[-0.5, 0.2]} walk={(t - lt(34)) * 3} />
    </>};
  }
  // 35-37: at the core; the truth, then the push
  {
    const push = t >= lt(37), pk = interpolate(t, [lt(37) + 0.3, lt(37) + 1.4], [0, 1], clamp);
    const cam = t < lt(36) ? {pos: [0.5, -0.2, 2.0], look: [0, -1.1, -2.8], fov: 50} : !push ? {pos: [0.2, -0.45, -2.5], look: [-0.6, -0.6, -1.5], fov: 46} : {pos: [0.5, -0.2, 2.0], look: [0.2, -1.1, -3.2], fov: 50};
    return {bg: '#0e1420', cam, scene: <>
      <hemisphereLight args={['#ffe9c4', '#1a1c22', 0.5]} />
      <LoopTunnel t={t} />
      <LoopCore p={[0.3, -0.7, -4.2]} t={t} />
      <Halo p={[-0.6, -2.13, -1.5]} rot={[0, 2.4, 0]} time={t} mood={t >= lt(36) ? 'calm' : 'neutral'} talk={t >= lt(36) && t < lt(37) ? 1 : 0} armR={push && pk < 0.4 ? -1.5 : 0} capeSpeed={0.4} />
      <group position={[0.6, -2.13 + Math.sin(pk * Math.PI) * 0.8, -2.6 - pk * 1.5]} rotation={[-pk * 1.2, 0, 0]} scale={1 - pk * 0.6}>
        <Person scale={K} {...NOAH} ry={-2.2} time={t} seed={1} mood={push ? 'scared' : t >= lt(36) ? 'surprised' : 'worried'} armL={push ? -2.4 : 0} armR={push ? -2.4 : 0} look={[-0.4, 0.2]} />
      </group>
      {push && pk > 0.85 && <mesh position={[0.3, -0.7, -4.1]}><circleGeometry args={[1.5, 48]} /><meshBasicMaterial color="#ffffff" toneMapped={false} /></mesh>}
    </>};
  }
};

export const HfhEp2 = ({audio}) => {
  const f = useCurrentFrame(), t = f / FPS;
  const street = useStreet();
  const tex = useMemo(() => ({score: scoreTex(), lunch: textTex([['CAPTAIN', 120], ['HALO', 220]], '#d9a53a', '#ffffff', 900, 400)}), []);
  const s = shots(t, tex, street);
  const word = [...timing.words].reverse().find(([, st]) => t >= st);
  const wAge = word ? t - word[1] : 9;
  const end = t >= lt(38);
  const cut = timing.lines.some((x) => Math.abs(t - x) < 0.04) ? 1 : 0;
  const white = interpolate(t, [lt(37) + 1.2, lt(37) + 1.6], [0, 1], clamp) * (end ? 0 : 1);
  return (
    <AbsoluteFill style={{background: s.bg}}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{antialias: false, toneMapping: 0}}>
        <Cam pos={[s.cam.pos[0] + Math.sin(t * 1.3) * 0.02, s.cam.pos[1] + Math.cos(t * 1.1) * 0.015, s.cam.pos[2]]} look={s.cam.look} fov={s.cam.fov} />
        <color attach="background" args={[s.bg]} />
        {s.fog && <fog attach="fog" args={s.fog} />}
        {s.scene}
        <Film focus={s.cam.look} bg={s.bg} mood={s.mood} />
      </ThreeCanvas>
      {/* heart monitor: flat line for ten seconds, then a beat */}
      {t >= lt(9) && t < lt(10) && (
        <div style={{position: 'absolute', top: 260, left: 140, right: 140, height: 220, background: '#06140cdd', border: '4px solid #1f6f3f', borderRadius: 16}}>
          <svg width={792} height={212}><path d={`M 0 106 L ${Math.min(792, (t - lt(9)) * 500)} 106`} stroke="#3cff7a" strokeWidth={5} fill="none" /></svg>
          <div style={{position: 'absolute', right: 20, top: 10, fontFamily: 'Montserrat', fontWeight: 900, fontSize: 64, color: '#ff4a4a'}}>00:{String(Math.min(10, Math.floor((t - lt(9)) * 4))).padStart(2, '0')}</div>
        </div>
      )}
      {/* the Payroll Act headline */}
      {t >= lt(14) && t < lt(15) && (
        <div style={{position: 'absolute', top: 280, left: 120, right: 120, background: '#f4f0e6', padding: '30px 40px', transform: `rotate(-3deg) scale(${interpolate(t - lt(14), [0, 0.25], [1.4, 1], clamp)})`, boxShadow: '0 30px 60px #000c', fontFamily: 'Montserrat', fontWeight: 900, color: '#111', textAlign: 'center'}}>
          <div style={{fontSize: 34, borderBottom: '4px solid #111', paddingBottom: 10}}>THE DAILY HERO</div>
          <div style={{fontSize: 92, lineHeight: 1.05, marginTop: 16}}>PAYROLL ACT PASSES</div>
          <div style={{fontSize: 52, color: '#c62828', marginTop: 10}}>$1,000 PER LIFE</div>
        </div>
      )}
      {t >= lt(23) && t < lt(24) && <div style={{position: 'absolute', top: 300, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, color: '#ffcf6a', fontSize: 150, textShadow: '0 0 30px #f80a'}}>7:02</div>}
      {t >= lt(25) && t < lt(26) && (
        <div style={{position: 'absolute', top: 300, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, fontSize: 150, color: '#fff'}}>
          <span style={{color: '#ff4a4a'}}>11</span><span style={{fontSize: 90, margin: '0 30px'}}>&gt;</span><span style={{color: '#ffd86b'}}>10</span>
        </div>
      )}
      <svg width={1080} height={1920} style={{position: 'absolute', opacity: 0.14, mixBlendMode: 'overlay'}}><filter id="gr"><feTurbulence type="fractalNoise" baseFrequency="0.9" seed={f % 19} /></filter><rect width={1080} height={1920} filter="url(#gr)" /></svg>
      <AbsoluteFill style={{background: '#000', opacity: cut * 0.5}} />
      <AbsoluteFill style={{background: '#fff', opacity: white}} />
      {word && !end && (
        <div style={{position: 'absolute', top: 1180, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, fontSize: 118, color: '#fff', WebkitTextStroke: '14px #000', paintOrder: 'stroke fill', transform: `scale(${interpolate(wAge, [0, 0.07], [1.18, 1], clamp)})`}}>{word[0]}</div>
      )}
      {end && (
        <AbsoluteFill style={{background: '#000b', justifyContent: 'center', alignItems: 'center', fontFamily: 'Montserrat', fontWeight: 900, color: '#fff', textAlign: 'center'}}>
          <div style={{fontSize: 70, color: '#ffd86b'}}>HEROES FOR HIRE</div>
          <div style={{fontSize: 190, WebkitTextStroke: '14px #000', paintOrder: 'stroke fill', transform: `scale(${interpolate(t - lt(38), [0, 0.2], [1.4, 1], clamp)})`}}>PART 3</div>
          <div style={{marginTop: 40, fontSize: 64, background: t - lt(38) > 1.1 ? '#3a3f4b' : '#2f8cff', borderRadius: 40, padding: '18px 60px'}}>{t - lt(38) > 1.1 ? 'Following' : 'Follow'}</div>
        </AbsoluteFill>
      )}
      {audio && <Audio src={staticFile(audio)} />}
    </AbsoluteFill>
  );
};

export {Ordinal, LoopTunnel, LoopCore, Night, NightCity, Rooftop, Apartment, Fire, INTERN, ORDINAL};

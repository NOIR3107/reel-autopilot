// Heroes for Hire, episode 3: "We Live in Copy 41,006". Narrator: Noah, 20 years after the Loop. Theo (35) speaks lines 29-30.
import {ThreeCanvas} from '@remotion/three';
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame} from 'remotion';
import '@fontsource/montserrat/900.css';
import '@fontsource/kaushan-script/400.css';
import {Person, Cam, M, S, Car, textTex} from '../Blocky.jsx';
import {Halo, useStreet, Sun, Room, Table, Lamp, Backdrop, Frame, NOAH, THEO, HALO_LOOK, K} from './Ep1.jsx';
import {Night, NightCity, Fire} from './Ep2.jsx';
import {Film} from './Film.jsx';
import {StreetLife} from './worldKit.jsx';
import timing from '../../../series/hfh/ep3-timing.json';

const FPS = 30, clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'};
export const ep3Seconds = () => timing.dur;
const lt = (i) => timing.lines[Math.min(i, timing.lines.length - 1)];
const rnd = (i) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

// Theo at 35: taller, stubble, an army jacket; the Unpaid wear grey hoodies
const THEO_OLD = {...THEO, jacket: '#4d5a3a', shirt: '#2a2a2a', pants: '#2e2c28', hairStyle: 'messy'};
const DAD = {skin: '#c68b59', shirt: '#e8e2d4', pants: '#3a3f4b', hair: '#2a1d14', hairStyle: 'side', shoes: '#2a2523', belt: '#2a2523'};
const TheoOld = ({p, ry = 0, time, mood = 'sad', talk = 0, armR = 0, look}) => (
  <group position={p} rotation={[0, ry, 0]} scale={K * 1.08}>
    <Person {...THEO_OLD} time={time} seed={2} mood={mood} talk={talk} armR={armR} look={look} />
    <mesh position={[0, 4.18 * S, 0.6 * S]}><boxGeometry args={[1.05 * S, 0.42 * S, 0.06 * S]} /><meshStandardMaterial color="#3a2a20" transparent opacity={0.55} /></mesh>
  </group>
);

const planetTex = (kind) => {
  const c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext('2d');
  if (kind === 'earth') {
    g.fillStyle = '#2a6fb8'; g.fillRect(0, 0, 512, 256);
    for (let i = 0; i < 26; i++) { g.fillStyle = i % 3 ? '#4f9a4a' : '#c2a46a'; g.beginPath(); g.ellipse(rnd(i) * 512, 40 + rnd(i + 50) * 176, 20 + rnd(i + 9) * 60, 10 + rnd(i + 19) * 30, rnd(i) * 3, 0, 7); g.fill(); }
    g.fillStyle = '#ffffffaa'; for (let i = 0; i < 30; i++) { g.beginPath(); g.ellipse(rnd(i + 3) * 512, rnd(i + 7) * 256, 30, 6, 0, 0, 7); g.fill(); }
  } else {
    g.fillStyle = '#c9c9c4'; g.fillRect(0, 0, 512, 256);
    for (let i = 0; i < 40; i++) { g.fillStyle = '#a9a9a2'; g.beginPath(); g.arc(rnd(i) * 512, rnd(i + 40) * 256, 4 + rnd(i + 80) * 22, 0, 7); g.fill(); }
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
};
// the sky: our moon, and the "second moon" (another Earth), which grows through the episode
const Sky = ({tex, t, near = 0}) => (
  <>
    <mesh position={[-16, 44, -75]}><sphereGeometry args={[3.6, 32, 16]} /><meshBasicMaterial map={tex.moon} /></mesh>
    <group position={[10, 40 - near * 4, -75]} rotation={[0.3, t * 0.05, 0]} scale={1 + near * 1.6}>
      <mesh><sphereGeometry args={[4.4, 40, 20]} /><meshBasicMaterial map={tex.earth} /></mesh>
      <mesh><sphereGeometry args={[4.8, 32, 16]} /><meshBasicMaterial color="#8fd0ff" transparent opacity={0.18} /></mesh>
    </group>
    {Array.from({length: 80}, (_, i) => <mesh key={i} position={[(rnd(i) - 0.5) * 160, 10 + rnd(i + 5) * 50, -70]}><planeGeometry args={[0.18, 0.18]} /><meshBasicMaterial color="#ffffff" /></mesh>)}
  </>
);
// Halo Cover: gold billboard on two posts
const Billboard = ({p, ry = 0, tex}) => (
  <group position={p} rotation={[0, ry, 0]}>
    {[-2.2, 2.2].map((x) => <mesh key={x} position={[x, 2.5, 0]}><boxGeometry args={[0.2, 5, 0.2]} /><M c="#5b616c" m={0.5} /></mesh>)}
    <mesh position={[0, 6, 0]}><boxGeometry args={[6.4, 3.2, 0.2]} /><M c="#1a1a1f" /></mesh>
    <mesh position={[0, 6, 0.11]}><planeGeometry args={[6.1, 2.9]} /><meshBasicMaterial map={tex} toneMapped={false} /></mesh>
    <pointLight position={[0, 4.6, 1.2]} color="#ffd86b" intensity={8} distance={7} />
  </group>
);
const BusStop = ({tex}) => (
  <group position={[2.6, 0, -1.6]} rotation={[0, -0.5, 0]}>
    {[-1, 1].map((x) => <mesh key={x} position={[x, 1.2, 0]}><boxGeometry args={[0.08, 2.4, 0.08]} /><M c="#8a8f98" m={0.7} /></mesh>)}
    <mesh position={[0, 2.45, 0.2]}><boxGeometry args={[2.3, 0.08, 1.0]} /><M c="#6c727d" /></mesh>
    <mesh position={[0, 1.3, -0.3]}><boxGeometry args={[2.0, 1.6, 0.04]} /><meshStandardMaterial color="#9fc2d8" transparent opacity={0.35} /></mesh>
    <mesh position={[0, 0.5, 0]}><boxGeometry args={[1.6, 0.08, 0.4]} /><M c="#5a4030" /></mesh>
    <mesh position={[0.6, 1.9, 0.0]}><boxGeometry args={[0.8, 0.5, 0.06]} /><M c="#111" /></mesh>
    <mesh position={[0.6, 1.9, 0.035]}><planeGeometry args={[0.74, 0.44]} /><meshBasicMaterial map={tex} toneMapped={false} /></mesh>
  </group>
);
// the Unpaid's subway tunnel: arched walls, rails, hanging bulbs
const Subway = ({t}) => (
  <group>
    <mesh position={[0, 0, -10]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[3.4, 3.4, 30, 24, 1, true, Math.PI / 2, Math.PI]} /><meshStandardMaterial color="#5a5650" side={THREE.BackSide} roughness={0.95} /></mesh>
    <mesh position={[0, -0.01, -10]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[6.8, 30]} /><M c="#3d3a35" r={0.95} /></mesh>
    {[-0.7, 0.7].map((x) => <mesh key={x} position={[x - 1.6, 0.05, -10]}><boxGeometry args={[0.1, 0.1, 30]} /><M c="#8a6a4a" m={0.6} /></mesh>)}
    {Array.from({length: 26}, (_, i) => <mesh key={i} position={[-1.6, 0.03, 4 - i * 1.1]}><boxGeometry args={[1.8, 0.06, 0.25]} /><M c="#4a3a2a" /></mesh>)}
    {Array.from({length: 6}, (_, i) => <group key={i} position={[0.6, 2.7, 2 - i * 4]}>
      <mesh position={[0, 0.3, 0]}><boxGeometry args={[0.02, 0.6, 0.02]} /><M c="#222" /></mesh>
      <mesh><sphereGeometry args={[0.1, 10, 8]} /><meshBasicMaterial color="#ffd59a" toneMapped={false} /></mesh>
      <pointLight color="#ffc98a" intensity={4 + Math.sin(t * 9 + i) * 0.4} distance={6} castShadow={i < 2} />
    </group>)}
    {/* mattresses, crates, a drum fire */}
    {[[2.0, -1], [2.2, -3.2], [-0.2, -6]].map(([x, z], k) => <mesh key={k} position={[x, 0.1, z]}><boxGeometry args={[1.0, 0.2, 1.8]} /><M c={['#6b6a8a', '#8a6b5a', '#5a7a6a'][k]} /></mesh>)}
    {[[2.4, 0.8], [2.6, 1.5]].map(([x, z], k) => <mesh key={k} position={[x, 0.3 + k * 0.6, z - k * 0.6]}><boxGeometry args={[0.6, 0.6, 0.6]} /><M c="#8a6a3a" /></mesh>)}
    <mesh position={[-2.4, 0.4, -2]}><cylinderGeometry args={[0.3, 0.3, 0.8, 16]} /><M c="#5b616c" m={0.4} /></mesh>
    <Fire p={[-2.4, 0.75, -2]} t={t} s={0.4} />
  </group>
);
const NoteWall = ({t}) => (
  <group position={[0, 0, -2]}>
    <mesh position={[0, 1.8, 0]}><boxGeometry args={[7, 3.6, 0.1]} /><M c="#6a5a46" /></mesh>
    {Array.from({length: 44}, (_, i) => { const x = -3.1 + (i % 11) * 0.62 + rnd(i) * 0.1, y = 0.4 + Math.floor(i / 11) * 0.8 + rnd(i + 3) * 0.12; return (
      <group key={i} position={[x, y, 0.06]} rotation={[0, 0, (rnd(i + 8) - 0.5) * 0.25]}>
        <mesh><planeGeometry args={[0.46, 0.6]} /><meshStandardMaterial color={i === 27 ? '#fff6d8' : '#ece4d0'} /></mesh>
        {Array.from({length: 5}, (_, l) => <mesh key={l} position={[0, 0.2 - l * 0.09, 0.002]}><planeGeometry args={[0.36 - (l % 2) * 0.08, 0.015]} /><meshBasicMaterial color="#3a3a5a" /></mesh>)}
        <mesh position={[0, 0.27, 0.01]}><sphereGeometry args={[0.025, 8, 6]} /><M c="#c0392b" /></mesh>
        {i === 27 && <mesh position={[0, 0, 0.004]}><ringGeometry args={[0.3, 0.34, 32]} /><meshBasicMaterial color="#e02020" /></mesh>}
      </group>); })}
    {Array.from({length: 9}, (_, i) => { const a = new THREE.Vector3(-3 + rnd(i) * 6, 0.5 + rnd(i + 1) * 2.8, 0.1), b = new THREE.Vector3(-3 + rnd(i + 2) * 6, 0.5 + rnd(i + 3) * 2.8, 0.1), m = a.clone().add(b).multiplyScalar(0.5), len = a.distanceTo(b); return (
      <mesh key={i} position={m} rotation={[0, 0, Math.atan2(b.y - a.y, b.x - a.x)]}><boxGeometry args={[len, 0.012, 0.01]} /><meshBasicMaterial color="#d02a2a" /></mesh>); })}
    <Lamp p={[0, 3.4, 1.4]} i={4} />
  </group>
);
// the map of copies: thousands of glowing dots over a dark table
const CopyMap = ({t, k}) => {
  const geo = useMemo(() => { const g = new THREE.BufferGeometry(), n = 3000, pos = new Float32Array(n * 3); for (let i = 0; i < n; i++) { pos[i * 3] = (rnd(i) - 0.5) * 6; pos[i * 3 + 1] = 0.82; pos[i * 3 + 2] = (rnd(i + 3000) - 0.5) * 3.6; } g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); return g; }, []);
  return (
    <group>
      <mesh position={[0, 0.4, 0]}><boxGeometry args={[6.4, 0.8, 4]} /><M c="#1a1d24" /></mesh>
      <mesh position={[0, 0.805, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[6.2, 3.8]} /><meshBasicMaterial color="#0b1830" /></mesh>
      <points geometry={geo}><pointsMaterial color="#7fd8ff" size={0.035 + Math.sin(t * 3) * 0.004} transparent opacity={Math.min(1, k * 2)} toneMapped={false} /></points>
      <pointLight position={[0, 1.6, 0]} color="#5ac8ff" intensity={6} distance={6} />
    </group>
  );
};

const shots = (t, tex, street) => {
  const near = interpolate(t, [lt(28), lt(31)], [0, 1], clamp);
  // 0-1: a street where one house burns; gold Halo Cover signs on the others
  if (t < lt(2)) return {bg: '#0b1020', fog: ['#141a30', 30, 120], cam: {pos: [-5 + t * 0.5, 2.2, 9], look: [0, 1.6, 0], fov: 46}, scene: <>
    <Night i={0.6} /><primitive object={street} /><StreetLife t={t} /><NightCity /><Sky tex={tex} t={t} />
    <Billboard p={[-3, 0, -6]} tex={tex.cover} />
    <Fire p={[4.5, 0.2, -3.2]} t={t} s={2.2} />
    {t > lt(1) && <Person scale={K} skin="#e0ac85" shirt="#c0392b" pants="#2b2f3a" hairStyle="bun" hair="#3a2a1a" p={[2.6, 0.16, 0]} ry={-1.2} time={t} seed={21} mood="scared" armL={-2.4} armR={-2.4} />}
  </>};
  // 2-4: Geneva, wet concrete at night; Noah wakes, two moons, the bus stop screen
  if (t < lt(5)) {
    const wake = t >= lt(3);
    const cam = t < lt(3) ? {pos: [0.5, 3.4, 1.8], look: [0, 0.1, 0], fov: 46} : t < lt(4) ? {pos: [-2, 0.8, 4], look: [0, 14, -30], fov: 58} : {pos: [0.3, 1.7, 1.9], look: [2.85, 1.85, -1.55], fov: 30};
    return {bg: '#0b1020', fog: ['#141a30', 30, 140], cam, scene: <>
      <Night i={0.55} />{t < lt(3) || t >= lt(4) ? <NightCity /> : null}<Sky tex={tex} t={t} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[60, 60]} /><meshStandardMaterial color="#3a3d44" roughness={0.15} metalness={0.3} /></mesh>
      {Array.from({length: 8}, (_, i) => <mesh key={i} position={[(rnd(i) - 0.5) * 6, 0.005, (rnd(i + 9) - 0.5) * 6]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[0.3 + rnd(i) * 0.6, 16]} /><meshStandardMaterial color="#1c1f26" roughness={0.02} metalness={0.8} /></mesh>)}
      {wake ? <Person scale={K} {...NOAH} p={[0, 0, 0]} ry={-0.4} time={t} seed={1} mood="surprised" look={[0.4, 0.6]} />
        : <group position={[0, 0.12, 0]} rotation={[-Math.PI / 2, 0, 0.4]}><Person scale={K} {...NOAH} time={t} seed={1} eyes={t > lt(2) + 1 ? 1 : 0} mood="worried" /></group>}
      <BusStop tex={tex.date} />
    </>};
  }
  // 5-8: Halo Cover billboards, then a street that didn't pay
  if (t < lt(9)) {
    if (t < lt(8)) return {bg: '#0b1020', fog: ['#141a30', 30, 120], cam: {pos: [0, 4 + (t - lt(5)) * 0.2, 7], look: [0, 5.6, -6], fov: 44}, scene: <>
      <Night i={0.5} /><primitive object={street} /><StreetLife t={t} /><NightCity /><Sky tex={tex} t={t} />
      <Billboard p={[0, 0, -6]} tex={tex.cover} />
      {Array.from({length: 6}, (_, k) => <Person key={k} scale={K} p={[-3 + k * 1.2, 0.16, -1 + (k % 2)]} ry={Math.PI} shirt={['#7f8c8d', '#95a5a6', '#6b7a8a'][k % 3]} hairStyle={['side', 'bun', 'messy'][k % 3]} time={t} seed={50 + k} mood="neutral" look={[0, 0.5]} />)}
    </>};
    return {bg: '#1a0d08', fog: ['#3a1a10', 20, 80], cam: {pos: [-6, 2.4, 8 - (t - lt(8)) * 0.6], look: [1, 1.4, -2], fov: 48}, scene: <>
      <Night i={0.35} /><primitive object={street} /><StreetLife t={t} /><NightCity /><Sky tex={tex} t={t} />
      <Fire p={[3.5, 0.2, -3]} t={t} s={2.4} /><Fire p={[-2, 0.2, -5]} t={t + 0.3} s={1.8} /><Fire p={[7, 0.2, -6]} t={t + 0.6} s={2} />
      <Car p={[0.6, 0.16, 1.2]} ry={0.3} color="#2b2b2b" />
    </>};
  }
  // 9-11: the Unpaid's subway hideout; Theo, 35, sees him and cries
  if (t < lt(12)) {
    const cam = t < lt(10) ? {pos: [0.4, 1.6, 4.8 - (t - lt(9)) * 0.4], look: [0.4, 1.0, -2], fov: 50} : t < lt(11) ? {pos: [0.9, 1.6, -0.2], look: [0.3, 1.5, -2.2], fov: 38} : {pos: [0.6, 1.55, -1.1], look: [0.3, 1.58, -2.3], fov: 32};
    return {bg: '#100c0a', cam, scene: <>
      <hemisphereLight args={['#ffd9b0', '#100c0a', 0.25]} />
      <Subway t={t} />
      {[[2.0, -1.4, 'sit'], [-1.8, -4, 0], [2.4, -4.2, 0]].map(([x, z, sit], k) => <Person key={k} scale={K} sit={sit === 'sit'} p={[x, sit ? 0.15 : 0, z]} ry={-Math.PI / 2 + k} shirt="#5b5f66" pants="#2e2c28" hairStyle={['messy', 'bun', 'side'][k]} time={t} seed={60 + k} mood="neutral" />)}
      <TheoOld p={[0.3, 0, -2.4]} time={t} mood={t >= lt(11) ? 'sad' : t >= lt(10) ? 'surprised' : 'neutral'} look={[0, 0.1]} />
      {t >= lt(11) && Array.from({length: 2}, (_, k) => <mesh key={k} position={[0.3 + (k ? 0.08 : -0.08), 1.76 - ((t - lt(11)) * 0.15 + k * 0.08) % 0.16, -2.17]}><sphereGeometry args={[0.012, 6, 6]} /><meshBasicMaterial color="#bfe6ff" /></mesh>)}
      <Person scale={K} {...NOAH} p={[0.9, 0, 0.2]} ry={Math.PI + 0.25} time={t} seed={1} mood="worried" />
    </>};
  }
  // 12-16: what Theo tells him; Dad arrested under police lights, then a prison cell
  if (t < lt(17)) {
    if (t < lt(14)) return {bg: '#100c0a', cam: {pos: [-0.6, 1.6, -0.8], look: [0.3, 1.55, -2.4], fov: 36}, scene: <>
      <hemisphereLight args={['#ffd9b0', '#100c0a', 0.25]} /><Subway t={t} />
      <TheoOld p={[0.3, 0, -2.4]} ry={-0.3} time={t} mood="sad" talk={0} armR={-0.8} />
    </>};
    if (t < lt(16)) { const flash = Math.sin(t * 14) > 0; return {bg: '#0b1020', fog: ['#141a30', 20, 90], cam: {pos: [-3.5, 1.6, 4.2], look: [0, 1.1, 0], fov: 44}, scene: <>
      <Night i={0.4} /><primitive object={street} /><StreetLife t={t} /><NightCity />
      <pointLight position={[1.8, 2.2, 1.4]} color={flash ? '#ff2a2a' : '#2a5aff'} intensity={14} distance={9} />
      <Car p={[2.4, 0.16, 1.4]} ry={-0.2} color="#f4f4f4" />
      <mesh position={[2.4, 1.15, 1.4]}><boxGeometry args={[0.8, 0.12, 0.3]} /><meshBasicMaterial color={flash ? '#ff2a2a' : '#2a5aff'} toneMapped={false} /></mesh>
      <Person scale={K} {...DAD} p={[0, 0.16, 0]} ry={0.6} time={t} seed={3} mood="sad" armL={0.35} armR={0.35} look={[0, -0.4]} />
      {[-0.7, 0.7].map((x, k) => <Person key={k} scale={K} skin={['#e0ac85', '#8d5a3b'][k]} shirt="#1f2f5a" pants="#1f2f5a" hat="#1f2f5a" hairStyle="none" p={[x, 0.16, -0.5]} ry={0.6} time={t} seed={70 + k} mood="neutral" />)}
    </>}; }
    return {bg: '#151515', cam: {pos: [0.4, 1.4, 2.6], look: [-1.0, 0.9, -0.9], fov: 44}, scene: <>
      <hemisphereLight args={['#d8e0e8', '#151515', 0.7]} />
      <pointLight position={[-0.6, 2.8, 0.2]} color="#cfd8e0" intensity={10} distance={7} castShadow />
      <mesh position={[0, 1.6, -1.5]}><boxGeometry args={[4, 3.2, 0.1]} /><M c="#6b6e70" /></mesh>
      <mesh position={[0, 0, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[4, 4]} /><M c="#4a4c4e" /></mesh>
      <mesh position={[-1.1, 0.35, -0.9]}><boxGeometry args={[1.6, 0.2, 0.9]} /><M c="#8a8478" /></mesh>
      <Person sit scale={K} {...DAD} shirt="#d87a2a" pants="#d87a2a" p={[-1.1, 0.45, -0.9]} time={t} seed={3} mood="sad" look={[0.3, -0.4]} />
      {Array.from({length: 11}, (_, i) => <mesh key={i} position={[-2 + i * 0.4, 1.6, 0.8]}><cylinderGeometry args={[0.03, 0.03, 3.2, 8]} /><M c="#3a3d40" m={0.7} /></mesh>)}
      <mesh position={[0, 3.1, 0.8]}><boxGeometry args={[4.2, 0.08, 0.08]} /><M c="#3a3d40" m={0.7} /></mesh>
    </>};
  }
  // 17-23: the wall of Ordinal's notebooks; the circled page; copies of Earth
  if (t < lt(24)) {
    if (t >= lt(22)) { const k = interpolate(t, [lt(22), lt(23) - 0.3], [0, 1], clamp); return {bg: '#05060c', cam: {pos: [0, 0, 12 - k * 4], look: [0, 0, 0], fov: 50}, scene: <>
      <ambientLight intensity={0.5} /><directionalLight position={[-5, 3, 5]} intensity={2} />
      {Array.from({length: 1 + Math.floor(k * 60)}, (_, i) => <mesh key={i} position={i ? [(rnd(i) - 0.5) * 16, (rnd(i + 7) - 0.5) * 22, -rnd(i + 3) * 20] : [0, 0, 0]} rotation={[0, t * 0.3 + i, 0]}><sphereGeometry args={[i ? 0.4 : 1.2, 24, 12]} /><meshStandardMaterial map={tex.earth} /></mesh>)}
    </>}; }
    return {bg: '#100c0a', cam: t < lt(19) ? {pos: [-1.6, 1.7, 3.4 - (t - lt(17)) * 0.2], look: [0, 1.8, -2], fov: 50} : {pos: [0.4, 1.95, -0.6], look: [0.43, 2.0, -2], fov: 30}, scene: <>
      <hemisphereLight args={['#ffd9b0', '#100c0a', 0.35]} />
      <NoteWall t={t} />
      {t < lt(19) && <><TheoOld p={[-1.0, 0, -0.6]} ry={0.4} time={t} mood="neutral" armR={-1.4} look={[0.4, 0.3]} /><Person scale={K} {...NOAH} p={[0.4, 0, -0.2]} ry={Math.PI} time={t} seed={1} mood="worried" /></>}
    </>};
  }
  // 24-27: the glowing map of copies
  if (t < lt(28)) {
    const k = interpolate(t, [lt(24) + 0.5, lt(25) + 1], [0, 1], clamp);
    return {bg: '#05060c', cam: t < lt(26) ? {pos: [0, 3.6 - k, 4.2 - k], look: [0, 0.8, 0], fov: 46} : {pos: [0.3, 1.5, 0.6], look: [0.2, 0.82, -0.2], fov: 36}, scene: <>
      <hemisphereLight args={['#8fd0ff', '#05060c', 0.2]} />
      <CopyMap t={t} k={k} />
      <TheoOld p={[-1.8, 0, -2.6]} ry={0.5} time={t} mood="sad" look={[0.3, -0.5]} />
      <Person scale={K} {...NOAH} p={[1.4, 0, -2.4]} ry={-0.4} time={t} seed={1} mood={t >= lt(27) ? 'scared' : 'surprised'} look={[-0.2, -0.6]} />
    </>};
  }
  // 28-30: outside, Theo points at the second moon; it's another Earth, getting closer
  return {bg: '#0b1020', fog: ['#141a30', 40, 160], cam: t < lt(30) ? {pos: [-1.4, 0.7, 3.6], look: [3, 9, -20], fov: 60} : {pos: [-1.4, 0.7, 3.6], look: [8, 30 - near * 3, -60], fov: 48 - near * 18}, scene: <>
    <Night i={0.7} /><Sky tex={tex} t={t} near={near} /><pointLight position={[-1, 2, 2]} intensity={4} distance={6} color="#9fb6ff" />
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[60, 60]} /><M c="#2e3036" /></mesh>
    <TheoOld p={[0, 0, 0]} ry={2.6} time={t} mood="worried" talk={t >= lt(29) && t < lt(31) ? 1 : 0} armR={-2.4} look={[0.3, 0.8]} />
    <Person scale={K} {...NOAH} p={[0.9, 0, -0.2]} ry={2.8} time={t} seed={1} mood="scared" look={[0.2, 0.8]} />
  </>};
};

export const HfhEp3 = ({audio}) => {
  const f = useCurrentFrame(), t = f / FPS;
  const street = useStreet();
  const tex = useMemo(() => ({earth: planetTex('earth'), moon: planetTex('moon'),
    cover: textTex([['HALO COVER', 150], ['$50 / MONTH', 110], ['STAY SAFE', 70]], '#d9a53a', '#ffffff', 1000, 480),
    date: textTex([['DEC 2', 120], ['2046', 150]], '#0a0f1a', '#ff9a3a', 640, 380)}), []);
  const s = shots(t, tex, street);
  const word = [...timing.words].reverse().find(([, st]) => t >= st);
  const end = t >= lt(31);
  const cut = timing.lines.some((x) => Math.abs(t - x) < 0.04) ? 1 : 0;
  const page = t >= lt(19) && t < lt(22);
  return (
    <AbsoluteFill style={{background: s.bg}}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{antialias: false, toneMapping: 0}}>
        <Cam pos={[s.cam.pos[0] + Math.sin(t * 1.3) * 0.02, s.cam.pos[1] + Math.cos(t * 1.1) * 0.015, s.cam.pos[2]]} look={s.cam.look} fov={s.cam.fov} />
        <color attach="background" args={[s.bg]} />
        {s.fog && <fog attach="fog" args={s.fog} />}
        {s.scene}
        <Film focus={s.cam.look} bg={s.bg} mood={s.mood} />
      </ThreeCanvas>
      {/* flashback tint for Dad's arrest and prison */}
      {t >= lt(14) && t < lt(17) && <AbsoluteFill style={{background: '#4a3a20', mixBlendMode: 'color', opacity: 0.55}} />}
      {/* the circled notebook page, in the same handwriting as the photo */}
      {page && (
        <div style={{position: 'absolute', top: 260, left: 110, right: 110, height: 900, background: '#f4ecd8', borderRadius: 10, boxShadow: '0 30px 80px #000c', transform: `rotate(-2deg) scale(${interpolate(t - lt(19), [0, 0.25], [1.25, 1], clamp)})`, padding: 60, fontFamily: '"Kaushan Script"', color: '#1d2a6b', fontSize: 64, lineHeight: 1.35}}>
          {Array.from({length: 13}, (_, i) => <div key={i} style={{position: 'absolute', left: 0, right: 0, top: 120 + i * 60, height: 2, background: '#b9cbe0'}} />)}
          <div style={{position: 'relative'}}>Every time Halo rewinds,<br />the universe doesn't go back.<br />It <b>copies</b> itself.</div>
          {t >= lt(21) && <div style={{position: 'relative', marginTop: 40, fontSize: 56}}>The old copy keeps going, without him.</div>}
          <svg width={860} height={420} style={{position: 'absolute', left: 0, top: 40}}><ellipse cx={430} cy={180} rx={410} ry={170} fill="none" stroke="#d01818" strokeWidth={8} strokeDasharray={2600} strokeDashoffset={2600 * (1 - interpolate(t - lt(19), [0.2, 1.2], [0, 1], clamp))} /><ellipse cx={430} cy={190} rx={420} ry={160} fill="none" stroke="#d01818" strokeWidth={5} opacity={0.7} strokeDasharray={2600} strokeDashoffset={2600 * (1 - interpolate(t - lt(19), [0.8, 1.8], [0, 1], clamp))} /></svg>
        </div>
      )}
      {t >= lt(23) && t < lt(24) && (
        <div style={{position: 'absolute', top: 360, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, color: '#fff'}}>
          <div style={{fontSize: 56, color: '#8fd0ff'}}>YOU ARE IN</div>
          <div style={{fontSize: 140, WebkitTextStroke: '10px #000', paintOrder: 'stroke fill'}}>COPY {Math.round(interpolate(t - lt(23), [0, 0.9], [1, 41006], clamp)).toLocaleString('en-US')}</div>
        </div>
      )}
      {t >= lt(26) && t < lt(28) && (
        <div style={{position: 'absolute', top: 300, left: 70, right: 70, whiteSpace: 'nowrap', fontFamily: 'Montserrat', fontWeight: 900, fontSize: 34, lineHeight: 1.5, color: '#7fd8ff', textShadow: '0 0 18px #2a8aff'}}>
          {Array.from({length: 9}, (_, i) => i / 9 < interpolate(t - lt(26), [0, 1.2], [0, 1], clamp) && <div key={i} style={{display: 'flex', justifyContent: 'space-between', opacity: 1 - i * 0.07}}><span>EARTH #{(41006 - i * 137 - (i * i * 53) % 400).toLocaleString('en-US')}</span><span>NOAH REYES · <span style={{color: '#ff6a6a'}}>MISSING</span></span></div>)}
        </div>
      )}
      <svg width={1080} height={1920} style={{position: 'absolute', opacity: 0.14, mixBlendMode: 'overlay'}}><filter id="gr"><feTurbulence type="fractalNoise" baseFrequency="0.9" seed={f % 19} /></filter><rect width={1080} height={1920} filter="url(#gr)" /></svg>
      <AbsoluteFill style={{background: '#000', opacity: cut * 0.5}} />
      {word && !end && !page && (
        <div style={{position: 'absolute', top: 1180, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, fontSize: 118, color: '#fff', WebkitTextStroke: '14px #000', paintOrder: 'stroke fill', transform: `scale(${interpolate(t - word[1], [0, 0.07], [1.18, 1], clamp)})`}}>{word[0]}</div>
      )}
      {end && (
        <AbsoluteFill style={{background: '#000b', justifyContent: 'center', alignItems: 'center', fontFamily: 'Montserrat', fontWeight: 900, color: '#fff', textAlign: 'center'}}>
          <div style={{fontSize: 70, color: '#ffd86b'}}>HEROES FOR HIRE</div>
          <div style={{fontSize: 190, WebkitTextStroke: '14px #000', paintOrder: 'stroke fill', transform: `scale(${interpolate(t - lt(31), [0, 0.2], [1.4, 1], clamp)})`}}>PART 4</div>
          <div style={{marginTop: 40, fontSize: 64, background: t - lt(31) > 1.1 ? '#3a3f4b' : '#2f8cff', borderRadius: 40, padding: '18px 60px'}}>{t - lt(31) > 1.1 ? 'Following' : 'Follow'}</div>
        </AbsoluteFill>
      )}
      {audio && <Audio src={staticFile(audio)} />}
    </AbsoluteFill>
  );
};

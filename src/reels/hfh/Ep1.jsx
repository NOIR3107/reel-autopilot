// Heroes for Hire, episode 1: "We Get Paid to Be Saved". Narrator: Noah.
// Scenes are keyed to voiceover line starts (series/hfh/ep1-timing.json), captions to word starts.
import {ThreeCanvas} from '@remotion/three';
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame} from 'remotion';
import '@fontsource/montserrat/900.css';
import '@fontsource/kaushan-script/400.css';
import {Person, Cape, Cam, M, S, Car, Tree, Bin, Hydrant, textTex} from '../Blocky.jsx';
import {streetKit} from '../bridgeKit.js';
import timing from '../../../series/hfh/ep1-timing.json';

const FPS = 30, K = 0.62, clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'};
export const ep1Seconds = () => timing.dur;
const L = timing.lines; // start time of each voice line
const lt = (i) => L[Math.min(i, L.length - 1)];

// ---- characters ---------------------------------------------------------------------------------------------
const NOAH = {skin: '#c68b59', shirt: '#2f6fd6', pants: '#2b2f3a', hair: '#120c08', hairStyle: 'spiky', shoes: '#e9e6df'};
const DAD = {skin: '#c68b59', shirt: '#eef0f2', pants: '#4a5060', hair: '#2a1d14', hairStyle: 'side', belt: '#222'};
const THEO = {skin: '#f2c79b', shirt: '#2e9e5b', jacket: '#24303e', pants: '#3d4a5c', hair: '#c9a14a', hairStyle: 'side'};
const HALO_LOOK = {skin: '#f5cd8a', shirt: '#f4f1e8', pants: '#f4f1e8', hair: '#e2c35a', hairStyle: 'side', shoes: '#d4a63a', belt: '#d4a63a', print: '#e0b23a'};

// Captain Halo: white and gold suit, gold cape, glowing ring over his head. pose 'fly' = horizontal, fist forward.
const Halo = ({p, rot = [0, 0, 0], time, mood = 'calm', talk = 0, look = [0, 0], armR = 0, armL = 0, ring = 1, capeSpeed = 0.8}) => (
  <group position={p} rotation={rot} scale={K}>
    <Person {...HALO_LOOK} time={time} seed={9} mood={mood} talk={talk} look={look} armR={armR} armL={armL} />
    <Cape color="#d9a53a" time={time} speed={capeSpeed} />
    <mesh position={[0, 5.75 * S, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.55 * S, 0.06 * S, 10, 40]} /><meshBasicMaterial color="#ffd86b" toneMapped={false} transparent opacity={ring} /></mesh>
    <pointLight position={[0, 5.6 * S, 0.3]} color="#ffcf6a" intensity={3 * ring} distance={4} />
  </group>
);
const GoldRing = ({p, age, size = 3}) => age < 0 || age > 0.8 ? null : (
  <mesh position={p} rotation={[Math.PI / 2, 0, 0]} scale={0.3 + age * size}><torusGeometry args={[1, 0.05, 8, 48]} /><meshBasicMaterial color="#ffd86b" toneMapped={false} transparent opacity={1 - age / 0.8} /></mesh>
);

// ---- sets -------------------------------------------------------------------------------------------------
const useStreet = () => useMemo(() => { const m = streetKit(); m.material = new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.8}); m.castShadow = m.receiveShadow = true; return m; }, []);
const Sun = ({warm = '#fff1d8', i = 3, p = [-12, 18, 10]}) => (
  <>
    <hemisphereLight args={['#dcecff', '#8a7a62', 1.0]} />
    <directionalLight position={p} intensity={i} color={warm} castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-25} shadow-camera-right={25} shadow-camera-top={30} shadow-camera-bottom={-30} shadow-bias={-0.0003} />
  </>
);

// A room: floor, three walls, a window with a light colour behind it, optional props via children.
const Room = ({wall = '#d9cbb2', floor = '#9a6b45', windowLight = '#bfe0ff', w = 9, d = 8, glass = 1, children}) => (
  <group>
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[w, d]} /><M c={floor} r={0.7} /></mesh>
    {Array.from({length: Math.floor(w / 0.9)}, (_, i) => <mesh key={i} position={[-w / 2 + 0.45 + i * 0.9, 0.003, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[0.02, d]} /><meshBasicMaterial color="#000" transparent opacity={0.12} /></mesh>)}
    {[[(-w / 2 + 0.8) / 2, 1.6, w / 2 + 0.8, 3.2], [(w / 2 + 2.4) / 2, 1.6, w / 2 - 2.4, 3.2], [1.6, 0.55, 1.6, 1.1], [1.6, 2.8, 1.6, 0.8]].map(([x, y, ww, hh], k) => <mesh key={k} position={[x, y, -d / 2]} receiveShadow><boxGeometry args={[ww, hh, 0.12]} /><M c={wall} /></mesh>)}
    <mesh position={[-w / 2, 1.6, 0]} receiveShadow><boxGeometry args={[0.12, 3.2, d]} /><M c={wall} /></mesh>
    <mesh position={[w / 2, 1.6, 0]} receiveShadow><boxGeometry args={[0.12, 3.2, d]} /><M c={wall} /></mesh>
    <mesh position={[0, 0.06, -d / 2 + 0.08]}><boxGeometry args={[w, 0.12, 0.04]} /><M c="#f2ede2" /></mesh>
    {/* window on the back wall */}
    <mesh position={[1.6, 1.75, -d / 2 - 0.4]}><planeGeometry args={[1.8, 1.5]} /><meshBasicMaterial color={windowLight} toneMapped={false} transparent opacity={glass} /></mesh>
    {[[1.6, 1.75, 1.75, 0.08], [1.6, 2.42, 1.75, 0.08], [1.6, 1.08, 1.75, 0.08]].map(([x, y, ww, hh], k) => <mesh key={k} position={[x, y, -d / 2 + 0.1]}><boxGeometry args={[ww, hh, 0.06]} /><M c="#f4f1ea" /></mesh>)}
    {[0.76, 1.6, 2.44].map((x) => <mesh key={x} position={[x, 1.75, -d / 2 + 0.1]}><boxGeometry args={[0.08, 1.4, 0.06]} /><M c="#f4f1ea" /></mesh>)}
    {children}
  </group>
);
const Table = ({p}) => (
  <group position={p}>
    <mesh castShadow receiveShadow position={[0, 0.76, 0]}><boxGeometry args={[1.6, 0.06, 1.0]} /><M c="#8a5a34" r={0.5} /></mesh>
    {[[-0.72, -0.42], [0.72, -0.42], [-0.72, 0.42], [0.72, 0.42]].map(([x, z], k) => <mesh key={k} position={[x, 0.37, z]}><boxGeometry args={[0.06, 0.74, 0.06]} /><M c="#5e3d22" /></mesh>)}
    <mesh position={[-0.35, 0.8, 0.1]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[0.16, 20]} /><M c="#f4f4f4" /></mesh>
    <mesh position={[0.35, 0.8, -0.1]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[0.16, 20]} /><M c="#f4f4f4" /></mesh>
    <mesh position={[0, 0.86, 0]}><cylinderGeometry args={[0.05, 0.05, 0.14, 10]} /><M c="#d8eef6" r={0.1} /></mesh>
  </group>
);
const Chair = ({p, ry = 0}) => (
  <group position={p} rotation={[0, ry, 0]}>
    <mesh castShadow position={[0, 0.46, 0]}><boxGeometry args={[0.5, 0.05, 0.5]} /><M c="#6e4a2c" /></mesh>
    <mesh castShadow position={[0, 0.8, -0.23]}><boxGeometry args={[0.5, 0.65, 0.05]} /><M c="#6e4a2c" /></mesh>
    {[[-0.22, -0.22], [0.22, -0.22], [-0.22, 0.22], [0.22, 0.22]].map(([x, z], k) => <mesh key={k} position={[x, 0.22, z]}><boxGeometry args={[0.04, 0.46, 0.04]} /><M c="#4a2f1b" /></mesh>)}
  </group>
);
const Lamp = ({p, c = '#ffd59a', i = 6}) => (
  <group position={p}>
    <mesh position={[0, 0.25, 0]}><cylinderGeometry args={[0.18, 0.28, 0.3, 16, 1, true]} /><M c="#f1e3c4" e="#ffd59a" ei={0.8} side={THREE.DoubleSide} /></mesh>
    <pointLight position={[0, 0.1, 0]} color={c} intensity={i} distance={7} castShadow />
  </group>
);

// Scoreboard TV graphic
const scoreTex = () => {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 576; const g = c.getContext('2d');
  const bg = g.createLinearGradient(0, 0, 0, 576); bg.addColorStop(0, '#0d1b3a'); bg.addColorStop(1, '#06102a'); g.fillStyle = bg; g.fillRect(0, 0, 1024, 576);
  g.fillStyle = '#e0b23a'; g.fillRect(0, 0, 1024, 92); g.fillStyle = '#0d1b3a'; g.font = '900 62px Montserrat, Arial'; g.textAlign = 'center'; g.fillText('THE SCOREBOARD', 512, 68);
  const rows = [['1', 'CAPTAIN HALO', '$41,000,000'], ['2', 'GALE', '$18,400,000'], ['3', 'IRONVEIN', '$12,950,000'], ['4', 'LANTERN', '$9,120,000'], ['5', 'MIRROR', '$6,300,000']];
  rows.forEach(([n, name, cash], k) => {
    const y = 150 + k * 82; g.fillStyle = k === 0 ? '#e0b23a33' : '#ffffff10'; g.fillRect(40, y - 52, 944, 70);
    g.textAlign = 'left'; g.fillStyle = k === 0 ? '#ffd86b' : '#ffffff'; g.font = '900 46px Montserrat, Arial'; g.fillText(n, 70, y); g.fillText(name, 150, y);
    g.textAlign = 'right'; g.fillStyle = '#7ee08a'; g.fillText(cash, 950, y);
  });
  g.fillStyle = '#c62828'; g.fillRect(0, 540, 1024, 36); g.fillStyle = '#fff'; g.font = '800 24px Montserrat, Arial'; g.textAlign = 'left'; g.fillText('LIVE  •  $1,000 PER LIFE SAVED  •  PAYROLL ACT YEAR 7', 20, 566);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
};

// The river bridge: two decks meeting at a crack, towers, cables, water, skyline.
const RiverBridge = ({snap = 0, t}) => (
  <group>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -6, 0]}><planeGeometry args={[400, 400]} /><M c="#2f5f7a" r={0.15} m={0.3} /></mesh>
    {[-1, 1].map((sd) => (
      <group key={sd} position={[sd * 0.02, 0, 0]} rotation={[0, 0, sd * -snap * 0.32]}>
        <group position={[sd * 16, 0, 0]}>
          <mesh castShadow receiveShadow position={[0, -0.35, 0]}><boxGeometry args={[32, 0.7, 8]} /><M c="#7a7d82" /></mesh>
          <mesh position={[0, 0.01, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[32, 7]} /><M c="#3a3c40" /></mesh>
          {Array.from({length: 8}, (_, k) => <mesh key={k} position={[-14 + k * 4, 0.02, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[1.8, 0.15]} /><meshBasicMaterial color="#e9d36a" /></mesh>)}
          {[-3.8, 3.8].map((z) => <mesh key={z} position={[0, 0.55, z]}><boxGeometry args={[32, 0.1, 0.1]} /><M c="#c9ced6" m={0.5} /></mesh>)}
          {Array.from({length: 16}, (_, k) => [-3.8, 3.8].map((z) => <mesh key={`${k}${z}`} position={[-15 + k * 2, 0.28, z]}><boxGeometry args={[0.08, 0.55, 0.08]} /><M c="#c9ced6" /></mesh>))}
          <group position={[sd * 6, 0, 0]}>
            {[-4.3, 4.3].map((z) => <mesh key={z} castShadow position={[0, 4, z]}><boxGeometry args={[0.9, 15, 0.9]} /><M c="#b04a32" /></mesh>)}
            <mesh position={[0, 10.5, 0]}><boxGeometry args={[0.9, 0.9, 9.5]} /><M c="#b04a32" /></mesh>
            {Array.from({length: 6}, (_, k) => [-4.3, 4.3].map((z) => <mesh key={`c${k}${z}`} position={[-sd * (2 + k * 1.6) / 2 - sd * 0.4, 5.5 - k * 0.6, z]} rotation={[0, 0, sd * (0.9 - k * 0.07)]}><boxGeometry args={[0.04, 11 - k * 1.2, 0.04]} /><M c="#ddd" /></mesh>))}
          </group>
          <mesh position={[sd * 10, -3.5, 0]}><boxGeometry args={[2, 6, 6]} /><M c="#8e8a82" /></mesh>
        </group>
      </group>
    ))}
    {Array.from({length: 14}, (_, i) => <mesh key={`s${i}`} position={[-70 + i * 11, 6 + (i % 4) * 5, -60 - (i % 3) * 10]}><boxGeometry args={[8, 24 + (i % 4) * 10, 8]} /><M c={['#9aa7b4', '#b2aba0', '#8e98a3'][i % 3]} r={1} /></mesh>)}
  </group>
);
const SchoolBus = ({p, rot = [0, 0, 0]}) => (
  <group position={p} rotation={rot}>
    <mesh castShadow position={[0, 1.25, 0]}><boxGeometry args={[2.3, 2.1, 7.5]} /><M c="#f2b51b" r={0.45} /></mesh>
    <mesh position={[0, 0.55, 0]}><boxGeometry args={[2.32, 0.18, 7.52]} /><M c="#1e1e1e" /></mesh>
    {[-1, 1].map((sd) => Array.from({length: 6}, (_, k) => <mesh key={`${sd}${k}`} position={[sd * 1.16, 1.65, -2.8 + k * 1.1]}><boxGeometry args={[0.02, 0.6, 0.9]} /><M c="#24323e" r={0.1} m={0.5} /></mesh>))}
    <mesh position={[0, 1.6, 3.76]}><boxGeometry args={[2.0, 0.8, 0.02]} /><M c="#24323e" r={0.1} /></mesh>
    {[[-0.95, 2.6], [0.95, 2.6], [-0.95, -2.6], [0.95, -2.6]].map(([x, z], k) => <mesh key={k} position={[x, 0.42, z]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.42, 0.42, 0.34, 16]} /><M c="#151515" /></mesh>)}
    <mesh position={[0, 2.0, 3.76]}><planeGeometry args={[1.6, 0.25]} /><meshBasicMaterial map={textTex([['SCHOOL BUS', 300]], '#f2b51b', '#111', 2048, 300)} /></mesh>
  </group>
);

// ---- shots ------------------------------------------------------------------------------------------------
// each returns {scene: <jsx>, cam: {pos, look, fov}, bg, fog}
const shots = (t, tex, street) => {
  // 0-1: city, Halo streaks overhead, billboard
  if (t < lt(2)) {
    const k = t / lt(2);
    return {bg: '#9fc8ee', fog: ['#c8dcef', 25, 90], cam: {pos: [5.4, 1.2, 8 - k * 2], look: [3.0, 3.8 + k * 1.5, -8], fov: 46}, scene: <>
      <Sun />
      <primitive object={street} />
      <mesh position={[-7.35, 7.5, -6]} rotation={[0, Math.PI / 2, 0]}><planeGeometry args={[7, 3.5]} /><meshBasicMaterial map={tex.bill} toneMapped={false} /></mesh>
      {[[5.6, -2, 0, '#c0392b'], [6.8, -5, 0, '#8e44ad'], [-5.8, 2, Math.PI, '#27ae60'], [6.2, 1.5, Math.PI, '#e67e22']].map(([x, z, ry, sh], i) => <Person key={i} scale={K} p={[x, 0.16, z + (ry ? -t : t) * 1.1]} ry={ry} shirt={sh} walk={t * 4.6 + i} time={t} seed={i} look={[0, 0.8]} headTilt={-0.25} />)}
      <Halo p={[-6 + t * 5, 6.4, -6]} rot={[0, Math.PI / 2, -Math.PI / 2 + 0.1]} time={t} armR={-Math.PI} capeSpeed={1.4} />
      {[-4, 8].map((z) => <Tree key={z} p={[4.75, 0.16, z]} />)}
    </>};
  }
  // 2-3: the Scoreboard on TV, two kids on the couch
  if (t < lt(4)) {
    const close = t >= lt(3);
    return {bg: '#1a1410', cam: close ? {pos: [0, 1.45, 0.2], look: [0, 1.45, -3.6], fov: 40} : {pos: [2.6, 2.1, 3.0], look: [0, 1.1, -2.6], fov: 46}, scene: <>
      <hemisphereLight args={['#ffe2c0', '#2a1d14', 0.5]} />
      <Room wall="#6a5a4a" floor="#6b4a2c" windowLight="#1b2440">
        <mesh position={[0, 0.35, -3.6]}><boxGeometry args={[2.6, 0.7, 0.5]} /><M c="#3a2a1e" /></mesh>
        <mesh position={[0, 1.45, -3.7]}><boxGeometry args={[2.4, 1.4, 0.08]} /><M c="#111" /></mesh>
        <mesh position={[0, 1.45, -3.65]}><planeGeometry args={[2.25, 1.27]} /><meshBasicMaterial map={tex.score} toneMapped={false} /></mesh>
        <pointLight position={[0, 1.4, -2.8]} color="#7aa6ff" intensity={4} distance={6} />
        <mesh position={[0, 0.35, 1.0]}><boxGeometry args={[2.6, 0.5, 0.9]} /><M c="#7a2f2f" r={0.9} /></mesh>
        <mesh position={[0, 0.75, 1.4]}><boxGeometry args={[2.6, 0.8, 0.2]} /><M c="#7a2f2f" r={0.9} /></mesh>
        <Person sit scale={K} {...NOAH} p={[-0.5, 0.15, 1.05]} ry={Math.PI} time={t} seed={1} look={[0, 0.2]} mood="calm" />
        <Person sit scale={K} {...THEO} p={[0.55, 0.15, 1.05]} ry={Math.PI} time={t} seed={2} talk={close ? 1 : 0} headTurn={close ? -0.4 : 0} mood="happy" />
      </Room>
    </>};
  }
  // 4-7: Halo over the city at golden hour; a falling car rewinds
  if (t < lt(8)) {
    const tr = lt(7), carY = t < tr ? 17 : t < tr + 0.9 ? 17 - (t - tr) * (t - tr) * 17 : Math.min(17, 2.66 + (t - tr - 0.9) * 22);
    const rew = t > tr + 0.9 ? t - tr - 0.9 : -1;
    return {bg: '#f2a35a', fog: ['#f0b47a', 20, 110], cam: t < lt(6) ? {pos: [2.0, 15.7, 4.4 - (t - lt(4)) * 0.3], look: [0, 15.4, 0], fov: 38} : {pos: [5, 14.6, 7], look: [0.9, 13.4, 0], fov: 50}, scene: <>
      <Sun warm="#ffc58a" i={2.6} p={[-30, 14, -20]} />
      <primitive object={street} />
      {Array.from({length: 18}, (_, i) => { const x = ((i * 37) % 9 - 4) * 26, z = -40 - Math.floor(i / 9) * 30; return Math.abs(x) < 14 ? null : <mesh key={i} position={[x, 18, z]}><boxGeometry args={[16, 36, 16]} /><M c={['#c99a74', '#a9876c'][i % 2]} r={0.9} /></mesh>; })}
      <Halo p={[0, 14.6 + Math.sin(t * 1.4) * 0.15, 0]} time={t} mood={t > lt(6) ? 'happy' : 'calm'} look={t > tr ? [0.6, -0.4] : [0, 0]} armR={t > tr ? -1.4 : 0} capeSpeed={0.5} />
      {t >= tr && <Car p={[2.2, carY, -1.5]} ry={0.4} color="#c0392b" />}
      <GoldRing p={[2.2, 4, -1.5]} age={rew} size={6} />
    </>};
  }
  // 8: Dad, smiling, in the kitchen (before)
  if (t < lt(9)) {
    return {bg: '#2a1d14', cam: {pos: [0.6, 1.45, 2.6 - (t - lt(8)) * 0.3], look: [0, 1.4, 0], fov: 36}, scene: <>
      <hemisphereLight args={['#fff1dc', '#3a2a1c', 0.9]} />
      <Room wall="#e3d3b5" windowLight="#cfe6ff"><Lamp p={[-1.6, 2.6, -1]} /><Person scale={K} {...DAD} p={[0, 0, 0]} time={t} seed={3} mood="happy" look={[0.3, 0]} /></Room>
      <directionalLight position={[3, 4, 4]} intensity={1.2} />
    </>};
  }
  // 9-12: Westgate Bridge snaps, bus goes over, Halo catches and rewinds
  if (t < lt(13)) {
    const tSnap = lt(9) + 1.6, tOver = lt(10), tCatch = lt(11), tUp = lt(12);
    const snap = interpolate(t, [tSnap, tSnap + 0.5], [0, 1], clamp) * (t < tUp ? 1 : interpolate(t, [tUp, tUp + 0.6], [1, 0], clamp));
    const busFall = t < tOver ? 0 : t < tCatch ? Math.min(1, (t - tOver) / (tCatch - tOver)) : 1;
    const busUp = t < tUp ? 0 : interpolate(t, [tUp, tUp + 0.9], [0, 1], clamp);
    const fall = busFall * (1 - busUp);
    const busP = [2.5 - fall * 2.8, 0.05 - fall * 4.5, 0], busR = [0, Math.PI / 2, fall * 0.9];
    const shake = t > tSnap && t < tSnap + 0.6 ? Math.sin(t * 60) * 0.12 : 0;
    const cam = t < tOver ? {pos: [22, 6 + shake, 26], look: [0, 0, 0], fov: 40} : t < tCatch ? {pos: [-6, -2.5, 12], look: [0.5, -1.5, 0], fov: 46} : t < tUp ? {pos: [-3.5, -5.8, 6.8], look: [-0.5, -3.8, 0], fov: 46} : {pos: [-9, -0.5, 15], look: [0.5, -1, 0], fov: 44};
    return {bg: '#f0a868', fog: ['#e9b48a', 40, 160], cam, scene: <>
      <Sun warm="#ffc58a" i={2.8} p={[-30, 20, 20]} />
      <RiverBridge snap={snap} t={t} />
      {t < tOver && [[-10, 1], [-18, -1.5], [12, 1.5]].map(([x, z], k) => <Car key={k} p={[x + t * 2, 0.02, z]} ry={Math.PI / 2} color={['#2980b9', '#7f8c8d', '#c0392b'][k]} />)}
      <SchoolBus p={[busP[0] + (t < tOver ? -8 + (t - lt(9)) * 2.2 : 0), busP[1], busP[2]]} rot={busR} />
      {t >= tCatch && <Halo p={[busP[0] - 0.4, busP[1] - 2.0, 0]} time={t} mood={t > tUp ? 'happy' : 'angry'} armR={-Math.PI} armL={-Math.PI} capeSpeed={1.2} />}
      <GoldRing p={[0, -1, 0]} age={t - tUp} size={9} />
      {t > tSnap && t < tSnap + 1 && Array.from({length: 14}, (_, k) => { const a = t - tSnap; return <mesh key={k} position={[(k - 7) * 0.2, -0.3 - a * 6 * (0.5 + (k % 3) * 0.3) + a * 2, Math.sin(k) * 3]} rotation={[a * k, a * 2, 0]}><boxGeometry args={[0.35, 0.2, 0.3]} /><M c="#7a7d82" /></mesh>; })}
    </>};
  }
  // 13-14: the driver; underwater, a timer
  if (t < lt(15)) {
    return {bg: '#0e2a3a', fog: ['#123a4e', 2, 22], cam: {pos: [0, 0.8, 7 - (t - lt(13)) * 0.4], look: [0, 1.6, 0], fov: 42}, scene: <>
      <hemisphereLight args={['#8fd0ff', '#06131c', 0.8]} />
      <directionalLight position={[0, 10, 2]} intensity={1.5} color="#9fd6ff" />
      <mesh rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[60, 60]} /><M c="#24414a" r={1} /></mesh>
      <Person scale={K} skin="#e0ac85" shirt="#f2b51b" pants="#3a3f4b" hair="#5a3a20" hairStyle="bun" p={[0, 0.9 + Math.sin(t) * 0.1, 0]} rot={0} time={t} seed={7} eyes={0.05} headTilt={0.3} armL={-2.6} armR={-2.2} />
      {Array.from({length: 24}, (_, k) => <mesh key={k} position={[Math.sin(k * 3.1) * 2.4, (t * (0.6 + (k % 4) * 0.2) + k * 0.5) % 6, Math.cos(k * 2.3) * 1.5]}><sphereGeometry args={[0.04 + (k % 3) * 0.02, 8, 6]} /><meshStandardMaterial color="#cfefff" transparent opacity={0.6} /></mesh>)}
      {Array.from({length: 6}, (_, k) => <mesh key={`r${k}`} position={[-3 + k * 1.2, 7, -2]} rotation={[0, 0, 0.2]}><boxGeometry args={[0.15, 14, 0.02]} /><meshBasicMaterial color="#bfe8ff" transparent opacity={0.08} /></mesh>)}
    </>};
  }
  // 15-17: the kitchen table, Dad silent
  if (t < lt(18)) {
    const second = t >= lt(16);
    return {bg: '#120d0a', cam: second ? {pos: [1.4, 1.45, -1.8], look: [0, 1.0, 0.7], fov: 38} : {pos: [2.4, 1.6, 2.6], look: [0, 0.9, 0], fov: 42}, scene: <>
      <hemisphereLight args={['#ffd9b0', '#120d0a', 0.35]} />
      <Room wall="#bfa98a" floor="#7a5233" windowLight="#141c34">
        <Lamp p={[0, 2.4, 0]} i={9} />
        <mesh position={[0, 2.85, 0]}><cylinderGeometry args={[0.01, 0.01, 0.6, 4]} /><M c="#222" /></mesh>
        <Table p={[0, 0, 0]} />
        <Chair p={[0, 0, 0.75]} ry={Math.PI} /><Chair p={[0, 0, -0.75]} />
        <Person sit scale={K} {...DAD} p={[0, 0.12, 0.72]} ry={Math.PI} time={t} seed={3} mood="sad" eyes={0.75} look={[0, -0.6]} headTilt={0.2} />
        <Person sit scale={K} {...NOAH} p={[0, 0.12, -0.72]} time={t} seed={1} mood="worried" look={[0, 0.2]} />
      </Room>
    </>};
  }
  // 18-21: the closet, the shoebox (the photo itself is a 2D overlay)
  if (t < lt(23)) {
    const open = interpolate(t, [lt(19) + 0.4, lt(19) + 1.0], [0, 1], clamp);
    return {bg: '#0c0a08', cam: {pos: [1.6, 1.2, 0.3 - (t - lt(18)) * 0.05], look: [-0.2, 0.35, -0.4], fov: 46}, scene: <>
      <hemisphereLight args={['#ffe6c4', '#0c0a08', 0.25]} />
      <Room wall="#8a7a62" floor="#5a3d26" windowLight="#0c0a08" w={4} d={4}>
        {Array.from({length: 7}, (_, k) => <mesh key={k} castShadow position={[-1.4 + k * 0.45, 1.75, -1.6]}><boxGeometry args={[0.38, 1.1, 0.12]} /><M c={['#2c3e50', '#7f8c8d', '#8e6e53', '#34495e', '#a3a3a3', '#5d4037', '#2f4f4f'][k]} r={0.9} /></mesh>)}
        <mesh position={[0, 2.35, -1.6]}><boxGeometry args={[3.4, 0.04, 0.04]} /><M c="#ccc" m={0.6} /></mesh>
        <mesh castShadow position={[0, 0.18, -0.3]}><boxGeometry args={[0.7, 0.32, 0.45]} /><M c="#c8b28a" r={0.8} /></mesh>
        <group position={[0, 0.35, -0.525]} rotation={[-open * 1.9, 0, 0]}><mesh castShadow position={[0, 0.02, 0.24]}><boxGeometry args={[0.74, 0.05, 0.49]} /><M c="#b59d74" /></mesh></group>
        {open > 0.5 && <mesh position={[0, 0.35, -0.3]} rotation={[-Math.PI / 2, 0, 0.1]}><planeGeometry args={[0.4, 0.3]} /><meshBasicMaterial color="#f2efe6" /></mesh>}
        <Person sit scale={K} {...NOAH} p={[0, 0.05, 0.55]} time={t} seed={1} armL={-1.2} armR={-1.2} headTilt={0.45} mood={open > 0.5 ? 'surprised' : 'calm'} look={[0, -1]} />
        <pointLight position={[0.8, 1.6, 0.6]} color="#ffd59a" intensity={9} distance={6} castShadow />
      </Room>
    </>};
  }
  // 23-24: Dad inspecting the bridge (flashback, daylight)
  if (t < lt(25)) {
    return {bg: '#9fc8ee', fog: ['#c8dcef', 40, 160], cam: {pos: [-3.8, 1.5, 4.6 - (t - lt(23)) * 0.3], look: [-1, 1.1, 1], fov: 44}, scene: <>
      <Sun />
      <RiverBridge snap={0} t={t} />
      <group position={[-1, 0, 1]}>
        <Person scale={K} {...DAD} shirt="#f0a71a" p={[0, 0, 0]} ry={0.5} time={t} seed={3} mood="happy" hat="#f2c418" armR={-1.1} look={[0.4, -0.3]} />
        <mesh position={[0.32, 1.15, 0.35]} rotation={[-0.6, 0.5, 0]}><boxGeometry args={[0.32, 0.42, 0.02]} /><M c="#8a5a34" /></mesh>
      </group>
    </>};
  }
  // 25-26: Noah shows Theo the photo, on the street
  if (t < lt(27)) {
    return {bg: '#9fc8ee', fog: ['#c8dcef', 25, 90], cam: {pos: [3.2, 1.25, 2.6], look: [6.4, 1.2, 0.3], fov: 40}, scene: <>
      <Sun />
      <primitive object={street} />
      <Person scale={K} {...NOAH} p={[5.9, 0.16, 0]} ry={0.7} time={t} seed={1} armR={-1.4} talk={t < lt(26) + 1.5 ? 1 : 0} mood="worried" />
      <mesh position={[6.25, 1.2, 0.35]} rotation={[0, 0.7, 0]}><planeGeometry args={[0.28, 0.2]} /><meshBasicMaterial color="#f2efe6" side={THREE.DoubleSide} /></mesh>
      <Person scale={K} {...THEO} p={[6.9, 0.16, 0.6]} ry={-2.3} time={t} seed={2} mood={t > lt(26) + 1 ? 'surprised' : 'calm'} look={[0, -0.5]} />
      <Hydrant p={[4.6, 0.16, -2]} /><Bin p={[4.7, 0.16, 3]} />
    </>};
  }
  // 27-32: Noah's bedroom at dawn; gold light; Halo outside the window
  {
    const glow = interpolate(t, [lt(27), lt(28) + 1], [0.15, 1], clamp), atWindow = t >= lt(29);
    const close = t >= lt(30);
    const cam = close ? {pos: [2.0, 1.95, -2.5], look: [2.0, 2.0, -4.6], fov: 36} : atWindow ? {pos: [0.7, 1.55, 0.6], look: [1.9, 1.9, -4.6], fov: 44} : {pos: [-0.6, 2.7, 0.1], look: [-0.6, 0.7, -1.3], fov: 50};
    return {bg: '#0c0a10', cam, scene: <>
      <hemisphereLight args={['#c9b8ff', '#0c0a10', 0.25 + glow * 0.3]} />
      <Room wall="#3f4a66" floor="#5a4632" windowLight={glow > 0.5 ? '#ffe08a' : '#2a3150'} glass={atWindow ? 0.25 : 1}>
        <spotLight position={[1.6, 1.8, -4.3]} target-position={[-0.6, 0.4, 0.6]} angle={0.7} penumbra={0.6} intensity={60 * glow} distance={12} color="#ffcf6a" castShadow />
        <mesh castShadow position={[-0.6, 0.3, -0.6]}><boxGeometry args={[1.1, 0.4, 2.1]} /><M c="#5d4037" /></mesh>
        <mesh position={[-0.6, 0.55, -0.6]}><boxGeometry args={[1.0, 0.12, 2.0]} /><M c="#e8e2d6" /></mesh>
        <mesh position={[-0.6, 0.63, -0.25]}><boxGeometry args={[1.02, 0.08, 1.3]} /><M c="#2f6fd6" r={0.9} /></mesh>
        <mesh position={[-0.6, 0.66, -1.4]}><boxGeometry args={[0.7, 0.14, 0.4]} /><M c="#fff" /></mesh>
        <group position={[-0.6, 0.78, -0.05]} rotation={[-Math.PI / 2 + (atWindow ? 1.2 : 0.1), 0, 0]}>
          <Person scale={K * 0.95} {...NOAH} p={[0, 0, 0]} time={t} seed={1} eyes={t > lt(27) + 0.4 ? 1 : 0} mood={atWindow ? 'scared' : 'surprised'} look={atWindow ? [0.8, 0.3] : [0, 0]} />
        </group>
        {/* curtains */}
        {[-1, 1].map((sd) => <mesh key={sd} position={[1.6 + sd * 0.95, 1.7, -3.85]}><boxGeometry args={[0.35, 1.9, 0.05]} /><M c="#6a2f3a" r={1} /></mesh>)}
        <mesh position={[1.6, 1.75, -5.6]}><planeGeometry args={[6, 5]} /><meshBasicMaterial color="#ffd86b" toneMapped={false} transparent opacity={glow * 0.9} /></mesh>
        {atWindow && <pointLight position={[2.0, 2.1, -3.5]} color="#ffe2a8" intensity={8} distance={3} />}
        {atWindow && <Halo p={[2.0, 0.45 + Math.sin(t * 1.5) * 0.05, -4.6]} rot={[0, 0, 0]} time={t} mood={t > lt(31) ? 'happy' : 'calm'} talk={t >= lt(31) && t < lt(32) ? 1 : 0} armR={t >= lt(30) && t < lt(31) ? -1.9 : 0} capeSpeed={0.4} />}
      </Room>
    </>};
  }
};

// ---- the photo (2D overlay) ------------------------------------------------------------------------------
const Photo = ({t, back}) => (
  <div style={{position: 'absolute', left: 140, top: 430, width: 800, height: 600, transform: `rotate(${back ? 2 : -3}deg) scale(${interpolate(t, [0, 0.25], [0.85, 1], clamp)})`, background: '#f4f0e6', padding: 26, boxShadow: '0 30px 60px #000c'}}>
    {back ? (
      <div style={{width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: '"Kaushan Script"', fontSize: 190, color: '#1d2a6b', transform: 'rotate(-8deg)'}}>Halo</div>
    ) : (
      <svg width={748} height={548} viewBox="0 0 748 548" style={{filter: 'contrast(1.1) saturate(0.8)'}}>
        <rect width={748} height={548} fill="#0b1224" />
        {Array.from({length: 40}, (_, k) => <circle key={k} cx={(k * 97) % 748} cy={(k * 53) % 200} r={1.2} fill="#fff" opacity={0.6} />)}
        <rect x={0} y={420} width={748} height={128} fill="#0a1a2a" />
        <rect x={0} y={250} width={748} height={34} fill="#3b4048" />
        {[120, 620].map((x) => <rect key={x} x={x - 16} y={60} width={32} height={420} fill="#5a2a22" />)}
        {Array.from({length: 18}, (_, k) => <rect key={k} x={20 + k * 40} y={284} width={6} height={40} fill="#2a2d33" />)}
        <path d="M 0 324 L 748 324" stroke="#2a2d33" strokeWidth={8} />
        {/* hooded figure kneeling on the steel under the deck */}
        <g transform="translate(360 332)">
          <path d="M -26 0 Q -30 -60 0 -78 Q 30 -60 26 0 Z" fill="#111" />
          <circle cx={0} cy={-62} r={22} fill="#141414" />
          <rect x={18} y={-30} width={40} height={10} fill="#222" transform="rotate(-20 18 -30)" />
          <circle cx={62} cy={-46} r={10} fill="#ffd27a" />
          {Array.from({length: 14}, (_, k) => <line key={k} x1={62} y1={-46} x2={62 + Math.cos(k) * (20 + (k % 4) * 8)} y2={-46 + Math.sin(k) * (20 + (k % 4) * 8) + 10} stroke="#ffcf6a" strokeWidth={2} />)}
        </g>
        <rect width={748} height={548} fill="url(#vg)" />
        <defs><radialGradient id="vg"><stop offset="0.6" stopColor="#000" stopOpacity="0" /><stop offset="1" stopColor="#000" stopOpacity="0.6" /></radialGradient></defs>
        <text x={720} y={530} fill="#ff9a3a" fontFamily="monospace" fontSize={22} textAnchor="end">11:42 PM</text>
      </svg>
    )}
  </div>
);

export const HfhEp1 = ({audio}) => {
  const f = useCurrentFrame(), t = f / FPS;
  const street = useStreet();
  const tex = useMemo(() => ({bill: textTex([['$1,000', 260], ['PER LIFE SAVED', 110]], '#c62828', '#ffffff'), score: scoreTex()}), []);
  const s = shots(t, tex, street);
  const word = [...timing.words].reverse().find(([, st]) => t >= st);
  const wAge = word ? t - word[1] : 9;
  const photo = t >= lt(20) && t < lt(23);
  const end = t >= lt(32);
  const cut = timing.lines.some((x) => Math.abs(t - x) < 0.04) ? 1 : 0;
  return (
    <AbsoluteFill style={{background: s.bg}}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{antialias: true}}>
        <Cam pos={[s.cam.pos[0] + Math.sin(t * 1.3) * 0.02, s.cam.pos[1] + Math.cos(t * 1.1) * 0.015, s.cam.pos[2]]} look={s.cam.look} fov={s.cam.fov} />
        <color attach="background" args={[s.bg]} />
        {s.fog && <fog attach="fog" args={s.fog} />}
        {s.scene}
      </ThreeCanvas>
      {photo && <AbsoluteFill style={{background: '#000a'}}><Photo t={t - lt(t >= lt(22) ? 22 : 20)} back={t >= lt(22)} /></AbsoluteFill>}
      {t >= lt(14) && t < lt(15) && (
        <div style={{position: 'absolute', top: 300, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, color: '#ff4a4a', fontSize: 170, textShadow: '0 0 30px #f00a'}}>
          00:{String(Math.min(11, Math.floor((t - lt(14)) * 4))).padStart(2, '0')}
        </div>
      )}
      {t >= lt(24) && t < lt(25) && <div style={{position: 'absolute', top: 360, left: 0, right: 0, textAlign: 'center'}}><span style={{fontFamily: 'Montserrat', fontWeight: 900, fontSize: 96, color: '#2ecc71', border: '12px solid #2ecc71', padding: '6px 30px', display: 'inline-block', transform: `rotate(-8deg) scale(${interpolate(t - lt(24), [0.3, 0.45], [1.6, 1], clamp)})`, opacity: t - lt(24) > 0.3 ? 1 : 0}}>APPROVED</span></div>}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 42%, transparent 48%, rgba(0,0,0,.55) 100%)'}} />
      <svg width={1080} height={1920} style={{position: 'absolute', opacity: 0.14, mixBlendMode: 'overlay'}}><filter id="gr"><feTurbulence type="fractalNoise" baseFrequency="0.9" seed={f % 19} /></filter><rect width={1080} height={1920} filter="url(#gr)" /></svg>
      <AbsoluteFill style={{background: '#000', opacity: cut * 0.5}} />
      {word && !end && (
        <div style={{position: 'absolute', top: 1180, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, fontSize: 118, color: '#fff', WebkitTextStroke: '14px #000', paintOrder: 'stroke fill', transform: `scale(${interpolate(wAge, [0, 0.07], [1.18, 1], clamp)})`}}>{word[0]}</div>
      )}
      {end && (
        <AbsoluteFill style={{background: '#000b', justifyContent: 'center', alignItems: 'center', fontFamily: 'Montserrat', fontWeight: 900, color: '#fff', textAlign: 'center'}}>
          <div style={{fontSize: 70, color: '#ffd86b'}}>HEROES FOR HIRE</div>
          <div style={{fontSize: 190, WebkitTextStroke: '14px #000', paintOrder: 'stroke fill', transform: `scale(${interpolate(t - lt(32), [0, 0.2], [1.4, 1], clamp)})`}}>PART 2</div>
          <div style={{marginTop: 40, fontSize: 64, background: t - lt(32) > 1.1 ? '#3a3f4b' : '#2f8cff', borderRadius: 40, padding: '18px 60px'}}>{t - lt(32) > 1.1 ? 'Following' : 'Follow'}</div>
        </AbsoluteFill>
      )}
      {audio && <Audio src={staticFile(audio)} />}
    </AbsoluteFill>
  );
};

// Heroes for Hire, episode 4: "I Am Doctor Ordinal". Narrator: Ordinal (voice/refs/ordinal.wav). The mask comes off at line 30.
import {ThreeCanvas} from '@remotion/three';
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame} from 'remotion';
import '@fontsource/montserrat/900.css';
import {Person, Cape, Cam, M, S, textTex} from '../Blocky.jsx';
import {Halo, GoldRing, RiverBridge, Sun, NOAH, THEO, K} from './Ep1.jsx';
import {ORDINAL, LoopTunnel} from './Ep2.jsx';
import {Film} from './Film.jsx';
import timing from '../../../series/hfh/ep4-timing.json';

const FPS = 30, clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'};
export const ep4Seconds = () => timing.dur;
const lt = (i) => timing.lines[Math.min(i, timing.lines.length - 1)];
const rnd = (i) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

const earthTex = () => {
  const c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext('2d');
  g.fillStyle = '#2a6fb8'; g.fillRect(0, 0, 512, 256);
  for (let i = 0; i < 26; i++) { g.fillStyle = i % 3 ? '#4f9a4a' : '#c2a46a'; g.beginPath(); g.ellipse(rnd(i) * 512, 40 + rnd(i + 50) * 176, 20 + rnd(i + 9) * 60, 10 + rnd(i + 19) * 30, rnd(i) * 3, 0, 7); g.fill(); }
  g.fillStyle = '#ffffffaa'; for (let i = 0; i < 30; i++) { g.beginPath(); g.ellipse(rnd(i + 3) * 512, rnd(i + 7) * 256, 30, 6, 0, 0, 7); g.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
};
// the photo from episode 1: night, the bridge, a kneeling hooded figure with sparks
const photoTex = () => {
  const c = document.createElement('canvas'); c.width = 300; c.height = 220; const g = c.getContext('2d');
  g.fillStyle = '#f2efe6'; g.fillRect(0, 0, 300, 220); g.fillStyle = '#141a2c'; g.fillRect(12, 12, 276, 170);
  g.fillStyle = '#3a4258'; g.fillRect(12, 70, 276, 16); for (let i = 0; i < 6; i++) g.fillRect(30 + i * 48, 86, 6, 96);
  g.fillStyle = '#0a0a0e'; g.beginPath(); g.arc(150, 120, 16, 0, 7); g.fill(); g.fillRect(136, 128, 28, 36);
  g.fillStyle = '#ffcf6a'; for (let i = 0; i < 14; i++) g.fillRect(166 + rnd(i) * 30, 130 + rnd(i + 5) * 30, 3, 3);
  g.fillStyle = '#333'; g.font = '14px monospace'; g.fillText('11:42 PM', 210, 205);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
};
const blueprintTex = () => {
  const c = document.createElement('canvas'); c.width = 800; c.height = 500; const g = c.getContext('2d');
  g.fillStyle = '#123a7a'; g.fillRect(0, 0, 800, 500); g.strokeStyle = '#3a6ab8'; g.lineWidth = 1;
  for (let x = 0; x < 800; x += 25) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 500); g.stroke(); } for (let y = 0; y < 500; y += 25) { g.beginPath(); g.moveTo(0, y); g.lineTo(800, y); g.stroke(); }
  g.strokeStyle = '#e8f2ff'; g.lineWidth = 4; g.beginPath(); g.arc(400, 250, 180, 0, 7); g.stroke(); g.beginPath(); g.arc(400, 250, 150, 0, 7); g.stroke();
  for (let i = 0; i < 24; i++) { const a = (i / 24) * Math.PI * 2; g.strokeRect(400 + Math.cos(a) * 165 - 6, 250 + Math.sin(a) * 165 - 6, 12, 12); }
  g.fillStyle = '#e8f2ff'; g.font = 'bold 34px monospace'; g.fillText('THE LOOP', 320, 255); g.font = '20px monospace'; g.fillText('GENEVA  -  27 KM RING', 20, 40); g.fillText('DR. O.', 700, 480);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
};

// Ordinal with a mask that lifts off (off: 0..1), revealing grey hair and a chin scar
const Ordinal = ({p, ry = 0, time, talk = 0, off = 0, scar = false, branches = 0}) => (
  <group position={p} rotation={[0, ry, 0]}>
    <group scale={K}>
      <Person {...ORDINAL} time={time} seed={11} talk={off > 0.9 ? talk : 0} mood={off > 0.9 ? 'sad' : 'neutral'} eyes={1} />
      <Cape color="#3b2a5a" time={time} speed={0.3} />
      {off < 1 && <group position={[0, 4.72 * S + off * 1.4 * S, 0.66 * S + off * 0.6 * S]} rotation={[-off * 0.9, 0, 0]}>
        <mesh><boxGeometry args={[1.16 * S, 0.95 * S, 0.08 * S]} /><M c="#b9bec6" m={0.8} r={0.25} /></mesh>
        <mesh position={[0, 0.14 * S, 0.05 * S]}><boxGeometry args={[0.9 * S, 0.12 * S, 0.02 * S]} /><meshBasicMaterial color="#b28cff" toneMapped={false} /></mesh>
        {off === 0 && <mesh position={[0, -0.3 * S, 0.05 * S]} scale={[1, 0.3 + talk * Math.abs(Math.sin(time * 14)) * 0.9, 1]}><boxGeometry args={[0.36 * S, 0.1 * S, 0.02 * S]} /><M c="#1a1a1f" /></mesh>}
      </group>}
      {scar && <mesh position={[0.14 * S, 4.2 * S, 0.63 * S]} rotation={[0, 0, 0.5]}><boxGeometry args={[0.24 * S, 0.035 * S, 0.01 * S]} /><meshBasicMaterial color="#c2706a" /></mesh>}
    </group>
    {branches > 0 && <Branches k={branches} />}
    <pointLight position={[0, 1.8, 0.8]} color={off > 0.5 ? '#ffe9d6' : '#a17bff'} intensity={off > 0.5 ? 3.5 : 2.5} distance={4} />
  </group>
);
// glowing branches splitting from a point, level by level (k grows 0..1)
const Branches = ({k, color = '#9d7bff', p = [0, 1.6, -0.4], scale = 1}) => {
  const segs = useMemo(() => { const out = []; const grow = (x, y, a, len, d) => { if (d > 5) return; const x2 = x + Math.sin(a) * len, y2 = y + Math.cos(a) * len; out.push({x, y, x2, y2, d}); grow(x2, y2, a - 0.45, len * 0.72, d + 1); grow(x2, y2, a + 0.45, len * 0.72, d + 1); }; grow(0, 0, 0, 0.6, 0); return out; }, []);
  return (
    <group position={p} scale={scale}>
      {segs.map((s, i) => { const show = interpolate(k * 6, [s.d, s.d + 1], [0, 1], clamp); if (show <= 0) return null; const dx = s.x2 - s.x, dy = s.y2 - s.y, len = Math.hypot(dx, dy) * show; return (
        <mesh key={i} position={[s.x + dx * show / 2, s.y + dy * show / 2, 0]} rotation={[0, 0, -Math.atan2(dx, dy)]}><boxGeometry args={[0.025 / (1 + s.d * 0.2), len, 0.02]} /><meshBasicMaterial color={s.d % 2 ? '#c9b3ff' : color} toneMapped={false} transparent opacity={0.85} /></mesh>); })}
    </group>
  );
};
const Observatory = ({t}) => (
  <group>
    <mesh><sphereGeometry args={[9, 40, 20, 0, Math.PI * 2, 0, Math.PI / 2]} /><meshStandardMaterial color="#1c2238" side={THREE.BackSide} roughness={0.8} /></mesh>
    {Array.from({length: 16}, (_, i) => <mesh key={i} rotation={[0, (i / 16) * Math.PI * 2, 0]}><torusGeometry args={[9 - 0.02, 0.05, 6, 40, Math.PI / 2]} /><M c="#2c3450" /></mesh>)}
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><circleGeometry args={[9, 48]} /><M c="#161a26" r={0.6} /></mesh>
    {[2.2, 4.2, 6.2].map((r) => <mesh key={r} position={[0, 0.01, 0]} rotation={[-Math.PI / 2, 0, 0]}><ringGeometry args={[r, r + 0.04, 64]} /><meshBasicMaterial color="#6a4cc8" toneMapped={false} /></mesh>)}
    <group position={[2.4, 0, -2.6]} rotation={[0, -0.6, 0]}>
      <mesh position={[0, 0.8, 0]}><cylinderGeometry args={[0.35, 0.5, 1.6, 16]} /><M c="#4a4f5a" m={0.6} /></mesh>
      <mesh position={[0, 2.2, 0.6]} rotation={[0.9, 0, 0]}><cylinderGeometry args={[0.28, 0.4, 3.2, 20]} /><M c="#c9ced4" m={0.7} r={0.3} /></mesh>
    </group>
    {Array.from({length: 60}, (_, i) => { const a = rnd(i) * Math.PI * 2, e = 0.3 + rnd(i + 3) * 1.1; return <mesh key={i} position={[Math.cos(a) * Math.cos(e) * 8.8, Math.sin(e) * 8.8, Math.sin(a) * Math.cos(e) * 8.8]}><sphereGeometry args={[0.03, 4, 4]} /><meshBasicMaterial color="#cfe0ff" /></mesh>; })}
  </group>
);
// holographic copies of Earth; k pulls them together into one
const Earths = ({tex, t, k = 0, n = 24, r = 2.6, y = 2.2}) => Array.from({length: n}, (_, i) => {
  const a = (i / n) * Math.PI * 2 + t * 0.15, rr = r * (1 - k) * (0.7 + rnd(i) * 0.5), yy = y + (rnd(i + 4) - 0.5) * 1.6 * (1 - k);
  return <mesh key={i} position={[Math.cos(a) * rr, yy, Math.sin(a) * rr]} rotation={[0, t * 0.5 + i, 0]}><sphereGeometry args={[0.22 + k * 0.5, 24, 12]} /><meshBasicMaterial map={tex.earth} transparent opacity={0.85} toneMapped={false} /></mesh>;
});

const shots = (t, tex) => {
  // 0-1: the observatory; Ordinal among glowing copies of Earth that start drifting inward
  if (t < lt(2)) return {bg: '#06080f', cam: {pos: [-3.4 + t * 0.2, 2.2, 5.2], look: [0, 1.8, 0], fov: 50}, scene: <>
    <hemisphereLight args={['#8a7aff', '#06080f', 0.4]} /><Observatory t={t} />
    <Earths tex={tex} t={t} k={interpolate(t, [lt(1), lt(2)], [0, 0.35], clamp)} />
    <Ordinal p={[0, 0, 0]} ry={0.4} time={t} />
  </>};
  // 2-3: close on the mask
  if (t < lt(4)) return {bg: '#06080f', cam: {pos: [0.7, 1.8, 2.3], look: [0, 1.55, 0], fov: 38}, scene: <>
    <hemisphereLight args={['#8a7aff', '#06080f', 0.5]} /><Observatory t={t} /><Earths tex={tex} t={t} k={0.35} />
    <Ordinal p={[0, 0, 0]} ry={0.35} time={t} talk={1} />
  </>};
  // 4-5: a person makes a choice and the branches split off him
  if (t < lt(6)) return {bg: '#06080f', cam: {pos: [0, 1.6, 4.6], look: [0, 1.9, 0], fov: 52}, scene: <>
    <hemisphereLight args={['#8a7aff', '#06080f', 0.35]} />
    <mesh rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[6, 40]} /><M c="#12141e" /></mesh>
    <pointLight position={[0.5, 2, 2]} intensity={6} distance={5} color="#dfe6ff" /><Person scale={K} {...THEO} p={[0, 0, 0]} time={t} seed={2} mood="neutral" look={[0.4, 0]} walk={t * 2} />
    <Branches k={interpolate(t, [lt(4) + 0.3, lt(6) - 0.4], [0, 1], clamp)} p={[0, 1.1, -0.3]} scale={2.2} />
  </>};
  // 6-9: the road becomes a tree, every leaf an Earth
  if (t < lt(10)) {
    const k = interpolate(t, [lt(6) + 0.8, lt(8)], [0, 1], clamp);
    return {bg: '#06080f', cam: {pos: [0, 1.4 + k * 2, 7 - k * 1.5], look: [0, 1.6 + k * 2.6, -4], fov: 54}, scene: <>
      <hemisphereLight args={['#8a7aff', '#06080f', 0.35]} />
      <mesh position={[0, 0.01, -8]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[2.6, 24]} /><M c="#2c2f3a" /></mesh>
      {Array.from({length: 10}, (_, i) => <mesh key={i} position={[0, 0.02, 2 - i * 2.4]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[0.12, 1]} /><meshBasicMaterial color="#e8e2c8" /></mesh>)}
      <Branches k={k} p={[0, 0, -4]} scale={5} color="#7fd8ff" />
      {k > 0.8 && Array.from({length: 32}, (_, i) => <mesh key={i} position={[(rnd(i) - 0.5) * 9, 4 + rnd(i + 3) * 4.5, -4 + (rnd(i + 6) - 0.5) * 2]} scale={interpolate(k, [0.8, 1], [0, 1], clamp)}><sphereGeometry args={[0.18, 16, 8]} /><meshBasicMaterial map={tex.earth} toneMapped={false} /></mesh>)}
      {t >= lt(8) && t < lt(9) && <Person scale={K} {...NOAH} p={[0.8, 0, 2]} ry={-0.3} time={t} seed={1} mood="neutral" />}
    </>};
  }
  // 10-15: too many copies; they pull together into one Earth; only one version of each person survives
  if (t < lt(16)) {
    if (t >= lt(15)) { const k = interpolate(t, [lt(15), lt(15) + 1.2], [0, 1], clamp); return {bg: '#06080f', cam: {pos: [0, 1.5, 6], look: [0, 1.3, 0], fov: 46}, scene: <>
      <hemisphereLight args={['#8a7aff', '#06080f', 0.5]} />
      {Array.from({length: 9}, (_, i) => <group key={i} position={[-4 + i, 0, 0]}><Person scale={K} {...NOAH} time={t} seed={1 + i} mood="neutral" />{i !== 4 && <mesh position={[0, 1.1, 0.1]}><boxGeometry args={[0.6, 2.4, 0.5]} /><meshBasicMaterial color="#06080f" transparent opacity={k * 0.9} /></mesh>}</group>)}
      <pointLight position={[0, 2, 1]} color="#ffd86b" intensity={4 * k} distance={3} />
    </>}; }
    const k = interpolate(t, [lt(12), lt(14) + 1], [0, 1], clamp);
    return {bg: '#04050a', cam: {pos: [0, 0.4, 9 - k * 3], look: [0, 0, 0], fov: 50}, scene: <>
      <ambientLight intensity={0.5} />
      {Array.from({length: 90}, (_, i) => <mesh key={i} position={[(rnd(i) - 0.5) * 40, (rnd(i + 1) - 0.5) * 40, -20]}><planeGeometry args={[0.07, 0.07]} /><meshBasicMaterial color="#fff" /></mesh>)}
      <Earths tex={tex} t={t} k={k} n={40} r={5} y={0} />
      {t >= lt(13) && <mesh><sphereGeometry args={[0.6 + k * 0.6, 32, 16]} /><meshBasicMaterial color="#b28cff" transparent opacity={0.25 * k} toneMapped={false} /></mesh>}
    </>};
  }
  // 16-17: Halo rewinding again and again over the city; Westgate snaps
  if (t < lt(18)) {
    if (t < lt(17)) return {bg: '#8fb8d8', fog: ['#c8dcef', 30, 120], cam: {pos: [-6, 3, 9], look: [0, 4, 0], fov: 46}, scene: <>
      <Sun /><group position={[0, 4 + Math.sin(t) * 0.2, 0]}><Halo p={[0, 0, 0]} time={t} mood="happy" armR={-1.5} capeSpeed={1} /></group>
      {Array.from({length: 6}, (_, i) => <GoldRing key={i} p={[(i % 3 - 1) * 4, 2 + (i % 2) * 3, -3 - i]} age={((t - lt(16)) * 1.8 + i * 0.37) % 1.2 - 0.2} size={2.4} />)}
    </>};
    return {bg: '#f0a868', fog: ['#e9b48a', 40, 160], cam: {pos: [-14, 4, 22], look: [0, 0, 0], fov: 40}, scene: <>
      <Sun warm="#ffc58a" i={2.4} p={[-30, 10, 20]} /><RiverBridge snap={interpolate(t, [lt(17) + 0.6, lt(17) + 1.2], [0, 1], clamp)} t={t} />
    </>};
  }
  // 18-22: the anchor; one bright point that every layer of Earth agrees on; the same fall in twelve copies
  if (t < lt(23)) {
    if (t < lt(21)) { const k = interpolate(t, [lt(18), lt(20) + 1], [0, 1], clamp); return {bg: '#04050a', cam: {pos: [4, 2.6 + k, 6], look: [0, 1.6, 0], fov: 46}, scene: <>
      <ambientLight intensity={0.4} />
      {Array.from({length: 10}, (_, i) => <mesh key={i} position={[0, i * 0.35 * (1 - k * 0.8), 0]} rotation={[-Math.PI / 2, 0, i * 0.4 * (1 - k)]}><ringGeometry args={[1.5, 1.56, 6]} /><meshBasicMaterial color="#7fd8ff" transparent opacity={0.6} toneMapped={false} side={THREE.DoubleSide} /></mesh>)}
      <mesh position={[0, 1.6 * (1 - k * 0.8), 0]}><cylinderGeometry args={[0.02, 0.02, 3.6 * (1 - k * 0.8), 8]} /><meshBasicMaterial color="#ffd86b" toneMapped={false} /></mesh>
      <mesh position={[0, 0.8 * (1 - k * 0.8), 0]}><sphereGeometry args={[0.14, 16, 12]} /><meshBasicMaterial color="#fff6d8" toneMapped={false} /></mesh>
      <pointLight position={[0, 1, 0]} color="#ffd86b" intensity={6} distance={5} />
    </>}; }
    return {bg: '#04050a', cam: {pos: [0, 0, 13], look: [0, 0, 0], fov: 50}, scene: <>
      <ambientLight intensity={0.8} /><directionalLight position={[2, 4, 6]} intensity={1.5} />
      {Array.from({length: 12}, (_, i) => { const x = (i % 3 - 1) * 3.2, y = (1.5 - Math.floor(i / 3)) * 3.4, fall = ((t - lt(21)) * 0.8) % 1; return (
        <group key={i} position={[x, y, 0]}>
          <mesh position={[0, -1.2, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.8, 0.05, 8, 32]} /><meshBasicMaterial color="#ffd86b" toneMapped={false} /></mesh>
          <group position={[0, 0.6 - fall * 1.8, 0]} rotation={[-fall * 1.2, 0, 0]} scale={0.55 * (1 - fall * 0.5)}><Person {...NOAH} time={t} seed={1} mood="scared" armL={-2.4} armR={-2.4} /></group>
          <mesh position={[0, 0, -0.5]}><planeGeometry args={[3, 3.2]} /><meshBasicMaterial color="#10141f" /></mesh>
        </group>); })}
    </>};
  }
  // 23-27: Ordinal over the Loop's blueprints; Theo with the cash; the photo going round and round
  if (t < lt(28)) {
    if (t >= lt(26)) return {bg: '#04050a', cam: {pos: [0, 0, 5], look: [0, 0, 0], fov: 46}, scene: <>
      <ambientLight intensity={1} />
      <mesh rotation={[0, 0, 0]}><torusGeometry args={[1.6, 0.015, 6, 80]} /><meshBasicMaterial color="#ffd86b" toneMapped={false} transparent opacity={0.6} /></mesh>
      {Array.from({length: 8}, (_, i) => { const a = t * 2.2 - i * 0.12; return <mesh key={i} position={[Math.cos(a) * 1.6, Math.sin(a) * 1.6, -i * 0.01]} rotation={[0, 0, a + Math.PI / 2]}><planeGeometry args={[0.9, 0.66]} /><meshBasicMaterial map={tex.photo} transparent opacity={i ? 0.25 / i : 1} toneMapped={false} /></mesh>; })}
    </>};
    if (t >= lt(25)) return {bg: '#0b1020', cam: {pos: [0.6, 1.5, 2.4], look: [0, 1.3, 0], fov: 40}, scene: <>
      <hemisphereLight args={['#8fa4d8', '#1a1420', 0.6]} /><pointLight position={[0, 3, 1]} color="#ffd59a" intensity={6} distance={6} />
      <Person scale={K} {...THEO} p={[0, 0, 0]} time={t} seed={2} mood="happy" armR={-1.3} />
      <mesh position={[0.25, 1.05, 0.35]}><boxGeometry args={[0.24, 0.08, 0.12]} /><M c="#2e8b57" /></mesh>
    </>};
    return {bg: '#06080f', cam: {pos: [1.4, 2.6, 2.2], look: [0, 0.9, -0.4], fov: 48}, scene: <>
      <hemisphereLight args={['#8a7aff', '#06080f', 0.5]} /><Observatory t={t} />
      <mesh position={[0, 0.85, -0.4]}><boxGeometry args={[2.2, 0.08, 1.4]} /><M c="#3a2c22" /></mesh>
      <mesh position={[0, 0.9, -0.4]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[2.0, 1.25]} /><meshBasicMaterial map={tex.blue} toneMapped={false} /></mesh>
      <pointLight position={[0, 2, 0]} color="#bfe0ff" intensity={5} distance={4} />
      <Ordinal p={[0, 0, -1.4]} time={t} />
    </>};
  }
  // 28-31: back in the observatory; the mask comes off
  const off = interpolate(t, [lt(30) + 0.2, lt(30) + 1.2], [0, 1], clamp);
  return {bg: '#06080f', cam: t < lt(30) ? {pos: [-1.2, 1.7, 3.2], look: [0, 1.5, 0], fov: 44} : {pos: [0.4, 1.7, 1.7], look: [0, 1.6, 0], fov: 36 - interpolate(t, [lt(31), lt(32)], [0, 6], clamp)}, scene: <>
    <hemisphereLight args={[off > 0.5 ? '#e8e4f0' : '#8a7aff', '#06080f', 0.55]} /><Observatory t={t} /><Earths tex={tex} t={t} k={0.2} y={4.6} r={3.4} />
    <pointLight position={[0.6, 2, 1.4]} color="#ffe2c0" intensity={off * 4} distance={4} />
    <Ordinal p={[0, 0, 0]} ry={0.3} time={t} talk={1} off={off} scar={off > 0.5} />
  </>};
};

export const HfhEp4 = ({audio}) => {
  const f = useCurrentFrame(), t = f / FPS;
  const tex = useMemo(() => ({earth: earthTex(), photo: photoTex(), blue: blueprintTex()}), []);
  const s = shots(t, tex);
  const word = [...timing.words].reverse().find(([, st]) => t >= st);
  const end = t >= lt(32);
  const cut = timing.lines.some((x) => Math.abs(t - x) < 0.04) ? 1 : 0;
  const crack = t >= lt(5) && t < lt(6) ? interpolate(t - lt(5), [0, 0.6], [0, 1], clamp) : 0;
  return (
    <AbsoluteFill style={{background: s.bg}}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{antialias: false, toneMapping: 0}}>
        <Cam pos={[s.cam.pos[0] + Math.sin(t * 1.3) * 0.02, s.cam.pos[1] + Math.cos(t * 1.1) * 0.015, s.cam.pos[2]]} look={s.cam.look} fov={s.cam.fov} />
        <color attach="background" args={[s.bg]} />
        {s.fog && <fog attach="fog" args={s.fog} />}
        {s.scene}
        <Film focus={s.cam.look} bg={s.bg} mood={s.mood} />
      </ThreeCanvas>
      {/* cracks running through glass */}
      {crack > 0 && <svg width={1080} height={1920} style={{position: 'absolute'}}>{Array.from({length: 9}, (_, i) => { const a = (i / 9) * Math.PI * 2; let d = 'M 540 820'; let x = 540, y = 820; for (let j = 0; j < 5; j++) { x += Math.cos(a + (rnd(i * 7 + j) - 0.5)) * 130 * crack; y += Math.sin(a + (rnd(i * 7 + j) - 0.5)) * 130 * crack; d += ` L ${x} ${y}`; } return <path key={i} d={d} stroke="#e8eeff" strokeWidth={3} fill="none" opacity={0.8} />; })}</svg>}
      {/* "somewhere, you skipped this video": a phone swiping past this reel */}
      {t >= lt(8) && t < lt(8) + 1.6 && (
        <div style={{position: 'absolute', top: 260, left: 330, width: 420, height: 800, borderRadius: 50, background: '#111', border: '10px solid #2a2a2a', overflow: 'hidden', boxShadow: '0 30px 80px #000c'}}>
          <div style={{position: 'absolute', left: 0, right: 0, height: 780, top: interpolate(t - lt(8), [0.6, 1.1], [0, -780], clamp), background: 'linear-gradient(#1c2238,#3b2a5a)', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', fontFamily: 'Montserrat', fontWeight: 900, color: '#fff'}}><div style={{fontSize: 34, color: '#ffd86b'}}>HEROES FOR HIRE</div><div style={{fontSize: 56}}>PART 4</div></div>
          <div style={{position: 'absolute', left: 0, right: 0, height: 780, top: interpolate(t - lt(8), [0.6, 1.1], [780, 0], clamp), background: '#2a3a2a', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Montserrat', fontWeight: 900, fontSize: 40, color: '#cfe'}}>another reel</div>
        </div>
      )}
      {/* tabs open in a browser */}
      {t >= lt(11) && t < lt(12) && (
        <div style={{position: 'absolute', top: 300, left: 60, right: 60, height: 70, background: '#2a2d36', borderRadius: 14, display: 'flex', overflow: 'hidden', padding: '10px 10px 0'}}>
          {Array.from({length: Math.floor(interpolate(t - lt(11), [0, 1.5], [3, 40], clamp))}, (_, i) => <div key={i} style={{flex: 1, minWidth: 0, background: i % 2 ? '#3a3e4a' : '#444958', borderRadius: '8px 8px 0 0', marginRight: 2, fontSize: 18, color: '#cfd6e6', fontFamily: 'Montserrat', fontWeight: 900, textAlign: 'center', paddingTop: 14, overflow: 'hidden'}}>🌍</div>)}
        </div>
      )}
      {t >= lt(13) && t < lt(14) && <div style={{position: 'absolute', top: 360, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, fontSize: 110, color: '#c9b3ff', WebkitTextStroke: '10px #000', paintOrder: 'stroke fill', letterSpacing: 4}}>THE<br />CONVERGENCE</div>}
      {t >= lt(16) && t < lt(17) && <div style={{position: 'absolute', top: 320, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, color: '#fff', fontSize: 120, WebkitTextStroke: '10px #000', paintOrder: 'stroke fill'}}>{Math.round(interpolate(t - lt(16), [0, 1.2], [0, 41000], clamp)).toLocaleString('en-US')}<div style={{fontSize: 50, color: '#ffd86b'}}>COPIES</div></div>}
      {t >= lt(18) && t < lt(19) && <div style={{position: 'absolute', top: 340, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, fontSize: 120, color: '#ffd86b', WebkitTextStroke: '10px #000', paintOrder: 'stroke fill'}}>THE ANCHOR</div>}
      <svg width={1080} height={1920} style={{position: 'absolute', opacity: 0.14, mixBlendMode: 'overlay'}}><filter id="gr"><feTurbulence type="fractalNoise" baseFrequency="0.9" seed={f % 19} /></filter><rect width={1080} height={1920} filter="url(#gr)" /></svg>
      <AbsoluteFill style={{background: '#000', opacity: cut * 0.5}} />
      {word && !end && (
        <div style={{position: 'absolute', top: 1180, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, fontSize: 118, color: '#fff', WebkitTextStroke: '14px #000', paintOrder: 'stroke fill', transform: `scale(${interpolate(t - word[1], [0, 0.07], [1.18, 1], clamp)})`}}>{word[0]}</div>
      )}
      {end && (
        <AbsoluteFill style={{background: '#000b', justifyContent: 'center', alignItems: 'center', fontFamily: 'Montserrat', fontWeight: 900, color: '#fff', textAlign: 'center'}}>
          <div style={{fontSize: 70, color: '#ffd86b'}}>HEROES FOR HIRE</div>
          <div style={{fontSize: 190, WebkitTextStroke: '14px #000', paintOrder: 'stroke fill', transform: `scale(${interpolate(t - lt(32), [0, 0.2], [1.4, 1], clamp)})`}}>PART 5</div>
          <div style={{marginTop: 40, fontSize: 64, background: t - lt(32) > 1.1 ? '#3a3f4b' : '#2f8cff', borderRadius: 40, padding: '18px 60px'}}>{t - lt(32) > 1.1 ? 'Following' : 'Follow'}</div>
        </AbsoluteFill>
      )}
      {audio && <Audio src={staticFile(audio)} />}
    </AbsoluteFill>
  );
};

export {Ordinal, Earths, earthTex};

// Heroes for Hire, episode 6: "The Night Before the Bridge". Narrator: Noah (voice/refs/noah.wav).
// Camera follows Rinsly-style framing: low angles, over-the-shoulder, tight close-ups, a wide to open each scene.
import {ThreeCanvas} from '@remotion/three';
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame} from 'remotion';
import '@fontsource/montserrat/900.css';
import {Person, Cam, M, S, Car, textTex} from '../Blocky.jsx';
import {Halo, GoldRing, useStreet, Sun, Room, Lamp, RiverBridge, SchoolBus, Backdrop, Shelf, Plant, Rug, Frame, Kitchen, NOAH, K, scoreTex, DAD, Photo, BedroomDecor} from './Ep1.jsx';
import {Night, NightCity, LoopTunnel, Rooftop} from './Ep2.jsx';
import {Ordinal, Earths, earthTex} from './Ep4.jsx';
import {Sparks, Trooper} from './Ep5.jsx';
import {Film} from './Film.jsx';
import {StreetLife} from './worldKit.jsx';
import timing from '../../../series/hfh/ep6-timing.json';

const FPS = 30, clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'};
export const ep6Seconds = () => timing.dur;
const lt = (i) => timing.lines[Math.min(i, timing.lines.length - 1)];
const ease = (t, a, d = 0.4) => interpolate(t, [a, a + d], [0, 1], {...clamp, easing: (x) => x * x * (3 - 2 * x)});
const DRIVER = {skin: '#e0ac85', shirt: '#f2b51b', pants: '#3a3f4b', hair: '#5a3a20', hairStyle: 'bun'};

// camera helpers for vertical framing (horizontal view is narrow, so aim at heads, not at the scene)
const HEAD = 1.8;
const face = (p, ry, d, side = 0, dy = 0, fov = 36) => { const h = [p[0], p[1] + HEAD, p[2]], dx = Math.sin(ry), dz = Math.cos(ry); return {pos: [h[0] + dx * d + dz * side, h[1] + dy, h[2] + dz * d - dx * side], look: [h[0], h[1] - 0.08, h[2]], fov}; };
const ots = (a, b, fov = 44, back = 1.6, side = 0.55) => { const A = [a[0], a[1] + HEAD, a[2]], B = [b[0], b[1] + HEAD, b[2]], vx = B[0] - A[0], vz = B[2] - A[2], n = Math.hypot(vx, vz), ux = vx / n, uz = vz / n; return {pos: [A[0] - ux * back + uz * side, A[1] + 0.22, A[2] - uz * back - ux * side], look: [B[0], B[1] - 0.1, B[2]], fov}; };
const HP = [0.2, -2.15, 2.9], OP = [-18.6, -4, 6.2], NB = [-19.2, -4, 7.9], TP = [-1.0, -2.15, 4.8], DP = [0, 0, 0.6];

// older Noah: same face, dark hoodie (the hood stays down so the face always reads on camera)
const Kid = ({p, ry = 0, time, turned = 0, sad = false, walk = 0, sit = false, mood}) => (
  <Person scale={K} {...NOAH} shirt="#1f2128" pants="#24262e" outfit="hoodie" p={p} ry={ry + turned * Math.PI} time={time} seed={1} sit={sit} walk={walk}
    mood={mood || (sad ? 'sad' : 'worried')} armR={walk || sit ? 0 : -1.3} armL={walk || sit ? 0 : -0.9} />
);

// the riverbank beside the bridge: grass slope, rocks, reeds; top surface at y = -4
const Bank = () => (
  <group>
    <mesh receiveShadow position={[-26, -5, 6]}><boxGeometry args={[26, 2, 34]} /><M c="#3d5a2e" r={1} /></mesh>
    <mesh receiveShadow position={[-13.2, -5.4, 6]} rotation={[0, 0, 0.35]}><boxGeometry args={[3, 1.6, 34]} /><M c="#6b5a45" r={1} /></mesh>
    {Array.from({length: 14}, (_, i) => <mesh key={i} castShadow position={[-13.5 + (i % 3) * 0.5, -4.3, -8 + i * 2.1]} rotation={[i, i * 2, 0]}><dodecahedronGeometry args={[0.35 + (i % 4) * 0.12, 0]} /><M c="#7d7a74" r={0.95} /></mesh>)}
    {Array.from({length: 30}, (_, i) => <mesh key={`r${i}`} position={[-14.6 + (i % 5) * 0.25, -3.6, -6 + i * 0.9]} rotation={[0.1 * Math.sin(i), 0, 0.15 * Math.cos(i)]}><cylinderGeometry args={[0.015, 0.025, 0.9, 4]} /><M c="#7a8f4a" /></mesh>)}
  </group>
);
// camera on a tripod, with a blinking timer light
const Tripod = ({p, ry = 0, t, blink = 0}) => (
  <group position={p} rotation={[0, ry, 0]}>
    {[0, 2.1, 4.2].map((a) => <mesh key={a} position={[Math.sin(a) * 0.18, 0.45, Math.cos(a) * 0.18]} rotation={[Math.cos(a) * 0.35, 0, -Math.sin(a) * 0.35]}><cylinderGeometry args={[0.015, 0.015, 0.95, 5]} /><M c="#222" /></mesh>)}
    <mesh position={[0, 0.98, 0]}><boxGeometry args={[0.26, 0.17, 0.14]} /><M c="#1b1b1d" r={0.4} /></mesh>
    <mesh position={[0, 0.98, 0.1]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.055, 0.06, 0.1, 16]} /><M c="#2a2a2e" m={0.5} r={0.3} /></mesh>
    <mesh position={[0.09, 1.04, 0.075]}><sphereGeometry args={[0.012, 6, 6]} /><meshBasicMaterial color={blink && Math.sin(t * 18) > 0 ? '#ff2a2a' : '#401010'} toneMapped={false} /></mesh>
  </group>
);
// blowtorch with a blue flame
const Torch = ({p, rot = [0, 0, 0], t, on = 1}) => (
  <group position={p} rotation={rot}>
    <mesh><cylinderGeometry args={[0.05, 0.05, 0.32, 10]} /><M c="#c0392b" r={0.4} /></mesh>
    <mesh position={[0, 0.22, 0]}><cylinderGeometry args={[0.015, 0.02, 0.14, 8]} /><M c="#b8b8b8" m={0.8} r={0.3} /></mesh>
    {on ? <mesh position={[0, 0.36, 0]} scale={[1, 1 + Math.sin(t * 40) * 0.15, 1]}><coneGeometry args={[0.03, 0.16, 8]} /><meshBasicMaterial color="#9fdcff" toneMapped={false} transparent opacity={0.85} /></mesh> : null}
  </group>
);
// the bridge snapping at 7:02: shared by the wide and the close shots
const busState = (t) => {
  const tSnap = lt(22) + 0.5, tOver = lt(23) - 0.2, tCatch = lt(23) + 0.6;
  const snap = interpolate(t, [tSnap, tSnap + 0.5], [0, 1], clamp);
  const fall = t < tOver ? 0 : Math.min(1, (t - tOver) / (tCatch - tOver));
  return {snap, fall, busP: [2.5 - fall * 2.8, 0.05 - fall * 4.5, 0], busR: [0, Math.PI / 2, fall * 0.9], tSnap, tCatch};
};

const shots = (t, tex, street) => {
  const night = (extra) => <><Night i={0.75} /><pointLight position={[0.9, -0.4, 4.6]} intensity={2.5} distance={4} color="#9fc0ff" /><directionalLight position={[-20, 25, 20]} intensity={0.9} color="#9fb6ff" />{extra}</>;
  // 0-1: hook. Low wide from the water up at the bridge, sparks under the deck; then his face, lit by the torch
  if (t < lt(2)) {
    if (t < lt(1)) return {bg: '#060810', fog: ['#0b1020', 30, 140], cam: {pos: [-10, -5.2, 16 - (t) * 0.4], look: [0, -1.5, 2.9], fov: 44}, scene: <>
      {night()}<RiverBridge snap={0} t={t} /><Kid p={[0.2, -2.15, 2.9]} ry={Math.PI} time={t} /><Sparks p={[0.2, -1.6, 2.6]} t={t} />
    </>};
    return {bg: '#060810', cam: face(HP, 0, 2.0, 0.3, -0.25, 36), scene: <>
      {night()}<RiverBridge snap={0} t={t} /><Kid p={[0.2, -2.15, 2.9]} ry={Math.PI} time={t} turned={1} sad /><Sparks p={[0.55, -1.5, 3.35]} t={t} />
      <pointLight position={[0.5, -1.1, 3.6]} color="#ffb84a" intensity={4} distance={3} />
    </>};
  }
  // 2-3: out of the Loop; standing on the riverbank, the bridge whole above him
  if (t < lt(4)) {
    if (t < lt(3)) return {bg: '#0e1420', cam: {pos: [0.2, -0.9, 3 - (t - lt(2)) * 2.5], look: [0, -1.2, -3], fov: 58}, scene: <>
      <hemisphereLight args={['#dceeff', '#1a1c22', 0.5]} /><LoopTunnel t={t} overload={1} />
    </>};
    return {bg: '#060810', fog: ['#0b1020', 30, 160], cam: {pos: [-24.1, -3.6, 9.4], look: [-10, -1, 4], fov: 46}, scene: <>
      {night()}<RiverBridge snap={0} t={t} /><Bank />
      <Kid p={[-19.5, -4, 7.6]} ry={Math.PI / 2} time={t} />
    </>};
  }
  // 4: Doctor Ordinal waiting on the bank: low hero angle, tripod and torch beside him
  if (t < lt(5)) return {bg: '#060810', fog: ['#0b1020', 30, 160], cam: face(OP, -0.34, 3.0, 0.3, -0.8, 40), scene: <>
    {night()}<RiverBridge snap={0} t={t} /><Bank />
    <Ordinal p={OP} ry={-0.34} time={t} />
    <Tripod p={[-17.4, -4, 5.7]} ry={0.4} t={t} /><Torch p={[-19.6, -3.6, 6.6]} rot={[0, 0, 1.4]} t={t} on={0} />
    <pointLight position={[-17.8, -2.4, 7.5]} intensity={3} distance={6} color="#b9a4ff" />
  </>};
  // 5-9: the rule. Over Noah's shoulder at Ordinal, then Ordinal close; cutaways of what would unravel
  if (t < lt(10)) {
    if (t < lt(7)) {
      const close = t >= lt(6);
      return {bg: '#060810', fog: ['#0b1020', 30, 160], cam: close ? face(OP, -0.34, 2.0, 0.7, -0.1, 36) : ots(NB, OP), scene: <>
        {night()}<RiverBridge snap={0} t={t} /><Bank />
        <Ordinal p={OP} ry={-0.34} time={t} talk={1} />
        <Kid p={NB} ry={2.8} time={t} />
        <Tripod p={[-17.4, -4, 5.7]} ry={0.4} t={t} />
        <pointLight position={[-17.8, -2.4, 7.5]} intensity={3} distance={6} color="#b9a4ff" />
      </>};
    }
    if (t < lt(8)) return {bg: '#1b2a4a', mood: 'night', cam: {pos: [2.6, 1.1, 3.6], look: [0, 1.8, 0], fov: 44}, scene: <>
      <Night i={1.0} /><NightCity /><Rooftop />
      <Halo p={[0, 0, 0]} time={t} mood="happy" talk={0} />
    </>};
    if (t < lt(9)) return {bg: '#2a1d14', cam: face([0, 0, 0], 0, 2.2, 0.3, 0, 38), scene: <>
      <hemisphereLight args={['#fff1dc', '#3a2a1c', 0.9]} /><directionalLight position={[3, 4, 4]} intensity={1.2} />
      <Room wall="#e3d3b5" windowLight="#cfe6ff"><Kitchen /><Plant p={[3.6, 0, -3.4]} /><Lamp p={[-1.6, 2.6, -1]} /><Person scale={K} {...DAD} p={[0, 0, 0]} time={t} seed={3} mood="happy" talk={1} /></Room>
    </>};
    return {bg: '#020308', cam: {pos: [0, 2.2, 6.2 - (t - lt(9)) * 0.8], look: [0, 2.2, 0], fov: 46}, scene: <>
      <hemisphereLight args={['#8a7aff', '#020308', 0.5]} />
      <Earths tex={tex} t={t} k={ease(t, lt(9), (lt(10) - lt(9)) * 0.8)} n={28} />
      {t > lt(10) - 0.5 && <mesh position={[0, 2.2, 0]} scale={(t - (lt(10) - 0.5)) * 8}><sphereGeometry args={[0.3, 24, 12]} /><meshBasicMaterial color="#ffffff" toneMapped={false} transparent opacity={Math.max(0, 1 - (t - (lt(10) - 0.5)) * 2)} /></mesh>}
    </>};
  }
  // 10: he cuts. Tight low angle on the torch against the steel; sparks fly at the lens
  if (t < lt(11)) return {bg: '#060810', cam: face([0.2, -2.75, 2.9], 0, 2.0, 0.3, -0.2, 36), scene: <>
    {night()}<RiverBridge snap={0} t={t} /><Kid p={[0.2, -2.75, 2.9]} ry={0} time={t} mood="angry" />
    <Sparks p={[-0.35, -1.6, 3.45]} t={t} /><Torch p={[-0.15, -1.65, 3.35]} rot={[0, 0, 1.3]} t={t} />
  </>};
  // 11-13: Task Force Zero. Lights sweep in; rifle in his face (over the trooper's shoulder); it lowers
  if (t < lt(14)) {
    const aim = 1 - ease(t, lt(13) + 0.8, 0.8);
    const cam = t < lt(12) ? {pos: [5.5, -0.8, 8.5], look: [0.5, -1.8, 3.2], fov: 44} : t < lt(13) ? face(TP, 2.58, 2.3, 0.25, -0.1, 40) : face(HP, 0, 1.9, 0.45, -0.2, 36);
    return {bg: '#060810', cam, scene: <>
      {night()}<RiverBridge snap={0} t={t} />
      <Kid p={[0.2, -2.15, 2.9]} ry={Math.PI} time={t} turned={1} sad={t >= lt(13)} />
      <Trooper p={TP} ry={2.58} time={t} seed={50} aim={aim * ease(t, lt(11) + 0.3)} />
      {[[2.6, 5.4, -2.4], [3.6, 3.6, -1.8]].map(([x, z, ry], i) => <Trooper key={i} p={[x, -2.15, z]} ry={ry} time={t} seed={51 + i} aim={aim} walk={t < lt(12) ? t * 5 : 0} />)}
      {[0, 1].map((k) => <spotLight key={k} position={[3 + k, 0.5, 7 - k]} target-position={[0.2, -1.5, 2.9]} angle={0.25} penumbra={0.5} intensity={30} distance={14} color="#e6f0ff" />)}
    </>};
  }
  // 14-15: 6 a.m. on the bank; the self-timer flash
  if (t < lt(16)) return {bg: '#c98d6a', fog: ['#e8b48e', 40, 170], cam: {pos: [-16.5, -2.75, 5.4], look: [-19.4, -2.65, 7.6], fov: 40}, scene: <>
    <Sun warm="#ffc58a" i={1.6} p={[30, 6, -40]} /><RiverBridge snap={0} t={t} /><Bank />
    <Kid p={[-19.4, -4, 7.6]} ry={2.22} time={t} />
    <Torch p={[-19.05, -3.15, 7.95]} rot={[0.3, 0, -0.5]} t={t} on={0} />
    <Tripod p={[-17.3, -4, 6.0]} ry={-2.3} t={t} blink={t < lt(15)} />
  </>};
  // 16-17: walking to his own house at dawn; Dad's car in the drive; his younger self asleep upstairs
  if (t < lt(18)) {
    if (t < lt(17)) return {bg: '#f2b98a', fog: ['#f0c9a4', 25, 110], cam: {pos: [5.5, 1.1, -8 - (t - lt(16)) * 1.1], look: [5.2, 1.4, -5 - (t - lt(16)) * 1.1], fov: 42}, scene: <>
      <Sun warm="#ffc58a" i={1.8} p={[-30, 8, -40]} /><primitive object={street} /><StreetLife t={t} people={false} /><Backdrop t={t} tint="#f2b07a" />
      <Kid p={[5.2, 0.16, -5 - (t - lt(16)) * 1.1]} ry={Math.PI} time={t} walk={t * 4.4} />
    </>};
    return {bg: '#0c0a10', cam: face([1.2, 0, 1.0], -2.3, 3.0, 0, 0.35, 44), scene: <>
      <hemisphereLight args={['#ffd2a8', '#3a3040', 1.4]} /><pointLight position={[-0.4, 2.4, 0.4]} intensity={6} distance={6} color="#ffd9b0" />
      <Room wall="#3f4a66" floor="#5a4632" windowLight="#ffcf9a">
        <BedroomDecor tex={tex} />
        <mesh castShadow position={[-0.6, 0.3, -0.6]}><boxGeometry args={[1.1, 0.4, 2.1]} /><M c="#5d4037" /></mesh>
        <mesh position={[-0.6, 0.55, -0.6]}><boxGeometry args={[1.0, 0.12, 2.0]} /><M c="#e8e2d6" /></mesh>
        <mesh position={[-0.6, 0.63, -0.25]}><boxGeometry args={[1.02, 0.08, 1.3]} /><M c="#2f6fd6" r={0.9} /></mesh>
        <mesh position={[-0.6, 0.66, -1.4]}><boxGeometry args={[0.7, 0.14, 0.4]} /><M c="#fff" /></mesh>
        <group position={[-0.6, 0.78, -0.05]} rotation={[-Math.PI / 2 + 0.1, 0, 0]}><Person scale={K * 0.95} {...NOAH} p={[0, 0, 0]} time={t} seed={1} eyes={0} mood="calm" /></group>
        <Kid p={[1.2, 0, 1.0]} ry={-2.3} time={t} mood="sad" />
        <spotLight position={[2.5, 2.2, -3.6]} target-position={[-0.6, 0.6, -0.6]} angle={0.6} penumbra={0.7} intensity={25} distance={10} color="#ffc58a" />
      </Room>
    </>};
  }
  // 18-21: the closet; the shoebox goes in; (the photo and the handwriting are 2D overlays)
  if (t < lt(22)) {
    const young = t >= lt(21);
    return {bg: '#0c0a08', cam: face([0, -0.35, 0.55], Math.PI, 1.8, 0.4, -0.1, 40), scene: <>
      <hemisphereLight args={['#ffe6c4', '#0c0a08', 0.3]} />
      <Room wall="#8a7a62" floor="#5a3d26" windowLight="#0c0a08" w={6} d={6}>
        {Array.from({length: 7}, (_, k) => <mesh key={k} castShadow position={[-1.4 + k * 0.45, 1.75, -2.9]}><boxGeometry args={[0.38, 1.1, 0.12]} /><M c={['#2c3e50', '#7f8c8d', '#8e6e53', '#34495e', '#a3a3a3', '#5d4037', '#2f4f4f'][k]} r={0.9} /></mesh>)}
        <mesh position={[0, 2.35, -2.9]}><boxGeometry args={[3.4, 0.04, 0.04]} /><M c="#ccc" m={0.6} /></mesh>
        <mesh castShadow position={[0, 0.18, -0.3]}><boxGeometry args={[0.7, 0.32, 0.45]} /><M c="#c8b28a" r={0.8} /></mesh>
        {young ? <Person sit scale={K} {...NOAH} p={[0, 0.05, 0.55]} ry={Math.PI} time={t} seed={1} armL={-1.2} armR={-1.2} headTilt={0.45} mood="surprised" look={[0, -1]} />
          : <Kid p={[0, 0.05, 0.55]} ry={Math.PI} time={t} sit />}
        <pointLight position={[0.8, 1.6, 0.6]} color={young ? '#ffd59a' : '#9fb6ff'} intensity={9} distance={6} castShadow />
      </Room>
    </>};
  }
  // 22-26: 7:02. The bridge snaps, Halo catches the bus, the driver flies; a gold ring around Noah's hand pulls her back
  if (t < lt(27)) {
    const {snap, busP, busR, tSnap, tCatch} = busState(t);
    const shake = t > tSnap && t < tSnap + 0.6 ? Math.sin(t * 60) * 0.12 : 0;
    const out = Math.max(0, t - lt(24));           // seconds since the driver left the window
    const back = ease(t, lt(26) + 0.2, 1.6);       // the rewind
    const fly = Math.min(1, out / 2.2) * (1 - back);
    const dP = [busP[0] - 1 - fly * 6, busP[1] + 1 - fly * 4.2 + back * 2.2, 2.0 + fly * 4], dR = [fly * 2.5, 0, fly * 1.6];
    const cam = t < lt(23) ? {pos: [22, 6 + shake, 26], look: [0, 0, 0], fov: 40}
      : t < lt(24) ? {pos: [-4.5, -5.4, 6.4], look: [0.4, -3.2, 0], fov: 46}
      : t < lt(25) ? {pos: [-9, -4.5, 12], look: [-3.5, -4.5, 4.5], fov: 42}
      : t < lt(26) ? face([-18.8, -4, 7.6], 1.04, 2.0, 0.35, 0, 38)
      : {pos: [-21, -2.6, 13], look: [-8, -3.5, 4.5], fov: 46};
    return {bg: '#f0a868', fog: ['#e9b48a', 40, 170], cam, scene: <>
      <Sun warm="#ffc58a" i={2.6} p={[-30, 20, 20]} /><RiverBridge snap={snap} t={t} /><Bank />
      {t < lt(23) && [[-10, 1], [-18, -1.5], [12, 1.5]].map(([x, z], k) => <Car key={k} p={[x + t * 2 - lt(22) * 2, 0.02, z]} ry={Math.PI / 2} color={['#2980b9', '#7f8c8d', '#c0392b'][k]} />)}
      <SchoolBus p={[busP[0] + (t < lt(23) - 0.2 ? -3 + (t - lt(22)) * 1.5 : 0), busP[1], busP[2]]} rot={busR} />
      {t >= tCatch && <Halo p={[busP[0] - 0.4, busP[1] - 2.0, 0]} time={t} mood="angry" armR={-Math.PI} armL={-Math.PI} capeSpeed={1.2} />}
      {t >= lt(24) && <group position={dP} rotation={dR}><Person scale={K} {...DRIVER} p={[0, 0, 0]} time={t} seed={7} mood="scared" armL={-2.6} armR={-2.2} /></group>}
      <Kid p={[-18.8, -4, 7.6]} ry={-2.1} time={t} turned={1} />
      {t >= lt(25) && <group position={[-18.8 + 0.86 * 0.55, -2.85, 7.6 + 0.51 * 0.55]}>
        <mesh rotation={[0, 0, t * 4]}><torusGeometry args={[0.32, 0.03, 8, 40]} /><meshBasicMaterial color="#ffd86b" toneMapped={false} /></mesh>
        <pointLight color="#ffcf6a" intensity={6} distance={4} />
      </group>}
      {t >= lt(26) && <GoldRing p={[dP[0], dP[1] + 0.8, dP[2]]} age={(t - lt(26) - 0.1) % 0.8} size={4} />}
    </>};
  }
  // 27-30: the next morning: the Scoreboard on TV; #1, 43 lives, UNKNOWN. Then Noah on the bank at sunrise
  if (t < lt(31)) {
    if (t < lt(29)) {
      const close = t >= lt(28);
      return {bg: '#1a1410', cam: close ? {pos: [-0.55, 1.62 + 0.12, 0.1 - (t - lt(28)) * 0.25], look: [-0.55, 1.72, -3.6], fov: 30} : {pos: [0, 1.45, 0.4], look: [0, 1.45, -3.6], fov: 42}, scene: <>
        <hemisphereLight args={['#ffe2c0', '#2a1d14', 0.5]} />
        <Room wall="#6a5a4a" floor="#6b4a2c" windowLight="#ffe0b0">
          <Shelf p={[-3.4, 0, -3.6]} /><Plant p={[2.9, 0, -3.4]} />
          <mesh position={[0, 0.35, -3.6]}><boxGeometry args={[2.6, 0.7, 0.5]} /><M c="#3a2a1e" /></mesh>
          <mesh position={[0, 1.45, -3.7]}><boxGeometry args={[2.4, 1.4, 0.08]} /><M c="#111" /></mesh>
          <mesh position={[0, 1.45, -3.65]}><planeGeometry args={[2.25, 1.27]} /><meshBasicMaterial map={tex.score} toneMapped={false} /></mesh>
          <pointLight position={[0, 1.4, -2.8]} color="#7aa6ff" intensity={4} distance={6} />
        </Room>
      </>};
    }
    return {bg: '#f2b98a', fog: ['#f0c9a4', 40, 170], cam: t < lt(30) ? {pos: [-23, -3.3, 11], look: [-8, -1, 2], fov: 46} : face([-19.0, -4, 7.6], 3.74, 1.9, 0.3, 0, 36), scene: <>
      <Sun warm="#ffc58a" i={1.8} p={[30, 6, -40]} /><RiverBridge snap={0} t={t} /><Bank />
      <Kid p={[-19.0, -4, 7.6]} ry={0.6} time={t} turned={1} />
    </>};
  }
  // 31-33: Dad in front of the TV; he turns to the window; through the glass, he says his name
  const turn = ease(t, lt(32), 0.8);
  const cam = t < lt(32) ? {pos: [0.9, 1.8, 2.8], look: [0, 1.4, -3.6], fov: 46} : t < lt(33) ? face(DP, Math.PI / 2, 2.6, 0, 0.05, 40) : face(DP, Math.PI / 2, 1.5, 0.15, 0, 32);
  return {bg: '#1a1410', cam, scene: <>
    <hemisphereLight args={['#ffe2c0', '#2a1d14', 0.55]} />
    <Room wall="#6a5a4a" floor="#6b4a2c" windowLight="#ffe0b0">
      <Shelf p={[-3.4, 0, -3.6]} /><Plant p={[2.9, 0, -3.4]} /><Rug p={[0, 0.004, -1.2]} /><Frame p={[-1.9, 2.1, -3.92]} c="#d98f5a" /><Lamp p={[0, 2.9, -1]} i={2} />
      <mesh position={[0, 0.35, -3.6]}><boxGeometry args={[2.6, 0.7, 0.5]} /><M c="#3a2a1e" /></mesh>
      <mesh position={[0, 1.45, -3.7]}><boxGeometry args={[2.4, 1.4, 0.08]} /><M c="#111" /></mesh>
      <mesh position={[0, 1.45, -3.65]}><planeGeometry args={[2.25, 1.27]} /><meshBasicMaterial map={tex.score} toneMapped={false} /></mesh>
      <pointLight position={[0, 1.4, -2.8]} color="#7aa6ff" intensity={4} distance={6} />
      <Person scale={K} {...DAD} p={DP} ry={Math.PI - turn * Math.PI / 2} time={t} seed={3} mood={t >= lt(33) ? 'sad' : 'surprised'} talk={t >= lt(33) + 0.2 && t < lt(33) + 0.9 ? 1 : 0} />
    </Room>
    {t >= lt(32) && <group position={[1.9, 1.6, 0.6]}>{[[0, 0, 0.06, 1.7, 0.08, 0.9], [0, 0, 0.06, 1.7, 0.08, -0.9], [0, 0.85, 0.06, 0.08, 1.8, 0], [0, -0.85, 0.06, 0.08, 1.8, 0]].map(([x, y, w, h, d, z], k) => <mesh key={k} position={[x, y, z]}><boxGeometry args={[w, h, d]} /><M c="#f4f1ea" /></mesh>)}</group>}
    <spotLight position={[4.5, 2.4, 1]} target-position={[0, 1.5, 0.6]} angle={0.5} penumbra={0.6} intensity={30 * turn} distance={9} color="#ffd2a0" />
  </>};
};

const pushed = (cam, t) => { const st = [...timing.lines].reverse().find((x) => t >= x) ?? 0, k = Math.min(1, (t - st) * 0.05); return cam.pos.map((v, i) => v + (cam.look[i] - v) * k + (i === 0 ? Math.sin(t * 1.3) * 0.02 : i === 1 ? Math.cos(t * 1.1) * 0.015 : 0)); };

export const HfhEp6 = ({audio}) => {
  const f = useCurrentFrame(), t = f / FPS;
  const street = useStreet();
  const tex = useMemo(() => ({
    earth: earthTex(), poster: textTex([['CAPTAIN', 120], ['HALO', 200], ['#1', 160]], '#d9a53a', '#ffffff', 600, 860),
    score: scoreTex([['1', 'UNKNOWN', '43 LIVES'], ['2', 'CAPTAIN HALO', '$41,042,000'], ['3', 'GALE', '$18,400,000'], ['4', 'IRONVEIN', '$12,950,000'], ['5', 'LANTERN', '$9,120,000']]),
  }), []);
  const s = shots(t, tex, street);
  const word = [...timing.words].reverse().find(([, st]) => t >= st);
  const end = t >= timing.dur - 2.4;
  const cut = timing.lines.some((x) => Math.abs(t - x) < 0.04) ? 1 : 0;
  const flash = t >= lt(15) && t < lt(15) + 0.5 ? interpolate(t - lt(15), [0, 0.5], [1, 0], clamp) : 0;
  const photo = t >= lt(15) + 0.3 && t < lt(16) || t >= lt(19) && t < lt(21) + 0.1;
  const back = t >= lt(19);
  return (
    <AbsoluteFill style={{background: s.bg}}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{antialias: false, toneMapping: 0}}>
        <Cam pos={pushed(s.cam, t)} look={s.cam.look} fov={s.cam.fov} />
        <color attach="background" args={[s.bg]} />
        {s.fog && <fog attach="fog" args={s.fog} />}
        {s.scene}
        <Film focus={s.cam.look} bg={s.bg} mood={s.mood} />
      </ThreeCanvas>
      {photo && <AbsoluteFill style={{background: '#000a'}}><Photo t={t - (back ? lt(19) : lt(15) + 0.3)} back={back} /></AbsoluteFill>}
      {t >= lt(20) && t < lt(21) + 0.1 && <div style={{position: 'absolute', top: 1060, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, fontSize: 64, color: '#ffd86b'}}>MY HANDWRITING</div>}
      {t >= lt(14) && t < lt(15) && <div style={{position: 'absolute', top: 330, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, color: '#ffe2a8', fontSize: 130, textShadow: '0 0 30px #f80a'}}>6:00 AM</div>}
      {t >= lt(22) && t < lt(22) + 1.4 && <div style={{position: 'absolute', top: 330, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, color: '#fff', fontSize: 150, WebkitTextStroke: '10px #000', paintOrder: 'stroke fill'}}>7:02 AM</div>}
      {t >= lt(24) && t < lt(25) && <div style={{position: 'absolute', top: 300, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, color: '#ff4a4a', fontSize: 170, textShadow: '0 0 30px #f00a'}}>00:{String(Math.min(11, Math.floor((t - lt(24)) * 4))).padStart(2, '0')}</div>}
      {t >= lt(25) && t < lt(26) && <div style={{position: 'absolute', top: 300, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, color: '#ffd86b', fontSize: 170, textShadow: '0 0 30px #fc0a'}}>00:10</div>}
      <svg width={1080} height={1920} style={{position: 'absolute', opacity: 0.12, mixBlendMode: 'overlay'}}><filter id="gr"><feTurbulence type="fractalNoise" baseFrequency="0.9" seed={f % 19} /></filter><rect width={1080} height={1920} filter="url(#gr)" /></svg>
      <AbsoluteFill style={{background: '#000', opacity: cut * 0.5}} />
      {flash > 0 && <AbsoluteFill style={{background: '#fff', opacity: flash}} />}
      {word && !end && !photo && (
        <div style={{position: 'absolute', top: 1180, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, fontSize: Math.min(118, Math.floor(1300 / word[0].length)), color: '#fff', WebkitTextStroke: '14px #000', paintOrder: 'stroke fill', transform: `scale(${interpolate(t - word[1], [0, 0.07], [1.18, 1], clamp)})`}}>{word[0]}</div>
      )}
      {word && !end && photo && (
        <div style={{position: 'absolute', top: 1240, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, fontSize: Math.min(100, Math.floor(1300 / word[0].length)), color: '#fff', WebkitTextStroke: '12px #000', paintOrder: 'stroke fill'}}>{word[0]}</div>
      )}
      {end && (
        <AbsoluteFill style={{background: '#000b', justifyContent: 'center', alignItems: 'center', fontFamily: 'Montserrat', fontWeight: 900, color: '#fff', textAlign: 'center'}}>
          <div style={{fontSize: 70, color: '#ffd86b'}}>HEROES FOR HIRE</div>
          <div style={{fontSize: 150, WebkitTextStroke: '14px #000', paintOrder: 'stroke fill', transform: `scale(${interpolate(t - (timing.dur - 2.4), [0, 0.2], [1.4, 1], clamp)})`}}>SEASON 2</div>
          <div style={{fontSize: 60, color: '#ffd86b', marginTop: 10}}>COMING SOON</div>
          <div style={{marginTop: 40, fontSize: 64, background: t - (timing.dur - 2.4) > 1.1 ? '#3a3f4b' : '#2f8cff', borderRadius: 40, padding: '18px 60px'}}>{t - (timing.dur - 2.4) > 1.1 ? 'Following' : 'Follow'}</div>
        </AbsoluteFill>
      )}
      {audio && <Audio src={staticFile(audio)} />}
    </AbsoluteFill>
  );
};

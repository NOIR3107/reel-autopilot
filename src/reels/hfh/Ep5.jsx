// Heroes for Hire, episode 5: "We're at War with Ourselves". Narrator: Commander Asha Grey (voice/refs/asha.wav).
// The hooded kid under the bridge (line 29) speaks in Noah's voice.
import {ThreeCanvas} from '@remotion/three';
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame} from 'remotion';
import '@fontsource/montserrat/900.css';
import {Person, Cape, Cam, M, S, Car} from '../Blocky.jsx';
import {useStreet, Sun, Room, Table, Lamp, Backdrop, RiverBridge, NOAH, HALO_LOOK, K} from './Ep1.jsx';
import {Night, NightCity, Fire, LoopTunnel} from './Ep2.jsx';
import {Film} from './Film.jsx';
import {StreetLife} from './worldKit.jsx';
import timing from '../../../series/hfh/ep5-timing.json';

const FPS = 30, clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'};
export const ep5Seconds = () => timing.dur;
const lt = (i) => timing.lines[Math.min(i, timing.lines.length - 1)];
const rnd = (i) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

// a Halo from another Earth: same face, different suit; crown for the one who wore one
const HaloCopy = ({p, ry = 0, time, suit = '#f4f1e8', cape = '#d9a53a', crown = false, mood = 'calm', armR = 0, armL = 0, seed = 9, cash = false, alpha = 1}) => alpha <= 0 ? null : (
  <group position={p} rotation={[0, ry, 0]} scale={K * alpha}>
    <Person {...HALO_LOOK} shirt={suit} pants={suit} time={time} seed={seed} mood={mood} armR={armR} armL={armL} />
    <Cape color={cape} time={time} speed={0.6} />
    {crown ? <group position={[0, 5.55 * S, 0]}>{Array.from({length: 6}, (_, k) => { const a = (k / 6) * Math.PI * 2; return <mesh key={k} position={[Math.sin(a) * 0.5 * S, 0.15 * S, Math.cos(a) * 0.5 * S]}><coneGeometry args={[0.12 * S, 0.5 * S, 4]} /><M c="#f2c418" m={0.9} r={0.2} /></mesh>; })}<mesh><cylinderGeometry args={[0.56 * S, 0.56 * S, 0.18 * S, 20, 1, true]} /><M c="#f2c418" m={0.9} r={0.2} /></mesh></group>
      : <mesh position={[0, 5.75 * S, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.55 * S, 0.06 * S, 10, 40]} /><meshBasicMaterial color="#ffd86b" toneMapped={false} /></mesh>}
    {cash && <mesh position={[1.6 * S, 2.9 * S, 1.2 * S]}><boxGeometry args={[0.8 * S, 0.3 * S, 0.4 * S]} /><M c="#2e8b57" /></mesh>}
  </group>
);
const SUITS = [['#f4f1e8', '#d9a53a'], ['#1d1d22', '#8a1a1a'], ['#3b6fd6', '#ffffff'], ['#8a1a1a', '#1d1d22'], ['#2e8b57', '#d9a53a'], ['#7a4ad8', '#f2c418']];
// Task Force Zero trooper: black armour, quad night-vision, glowing rifle
const ease = (t, a, d = 0.4) => interpolate(t, [a, a + d], [0, 1], {...clamp, easing: (x) => x * x * (3 - 2 * x)});
const Trooper = ({p, ry = 0, time, seed = 30, aim = 0, walk = 0}) => <Person scale={K} p={p} ry={ry} soldier tf rifle time={time} seed={seed} walk={walk} armR={-aim * 1.4} armL={-aim * 1.2} headTilt={aim * 0.08} />;
const Hangar = () => (
  <group>
    <mesh position={[0, 6, -14]}><boxGeometry args={[60, 12, 0.4]} /><M c="#5b616c" m={0.4} /></mesh>
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[60, 40]} /><M c="#8a8f98" r={0.7} /></mesh>
    {Array.from({length: 9}, (_, i) => <mesh key={i} position={[-24 + i * 6, 11.6, -4]}><boxGeometry args={[0.4, 0.4, 24]} /><M c="#3a3f46" m={0.6} /></mesh>)}
    {Array.from({length: 6}, (_, i) => <group key={i} position={[-15 + i * 6, 10.6, -4]}><mesh><boxGeometry args={[1.6, 0.1, 0.6]} /><meshBasicMaterial color="#f4f8ff" toneMapped={false} /></mesh><pointLight position={[0, -1, 0]} intensity={14} distance={16} color="#eef4ff" castShadow={i === 2} /></group>)}
    {/* a podium and a banner */}
    <mesh position={[0, 0.4, -10]}><boxGeometry args={[3, 0.8, 1.6]} /><M c="#1f2f5a" /></mesh>
    <mesh position={[0, 7, -13.7]}><planeGeometry args={[14, 2.2]} /><meshBasicMaterial color="#1f2f5a" /></mesh>
    <mesh position={[0, 7, -13.68]}><planeGeometry args={[13.4, 0.12]} /><meshBasicMaterial color="#f2c418" /></mesh>
  </group>
);
const Hood = ({p, ry = 0, time, turned = 0, sad = false, walk = 0, sit = false}) => (
  <group position={p} rotation={[0, ry + turned * Math.PI, 0]}>
    <group scale={K}>
      <Person {...NOAH} shirt="#141418" jacket="#141418" pants="#22232a" time={time} seed={1} sit={sit} walk={walk} mood={sad ? 'sad' : 'neutral'} armR={walk || sit ? 0 : -1.3} armL={walk || sit ? 0 : -0.9} />
      {/* open hood: top, sides and back, face left clear */}
      <mesh position={[0, 5.55 * S, -0.05 * S]}><boxGeometry args={[1.5 * S, 0.2 * S, 1.45 * S]} /><M c="#1c1c22" r={0.95} /></mesh>
      {[-1, 1].map((sd) => <mesh key={sd} position={[sd * 0.72 * S, 4.85 * S, -0.05 * S]}><boxGeometry args={[0.14 * S, 1.45 * S, 1.45 * S]} /><M c="#1c1c22" r={0.95} /></mesh>)}
      <mesh position={[0, 4.85 * S, -0.72 * S]}><boxGeometry args={[1.5 * S, 1.45 * S, 0.14 * S]} /><M c="#1c1c22" r={0.95} /></mesh>
      <mesh position={[0, 5.45 * S, 0.66 * S]}><boxGeometry args={[1.5 * S, 0.24 * S, 0.06 * S]} /><M c="#1c1c22" r={0.95} /></mesh>
      {sad && [0, 1].map((k) => <mesh key={k} position={[(k ? 0.28 : -0.28) * S, (4.55 - ((time * 0.4 + k * 0.3) % 0.5)) * S, 0.66 * S]}><sphereGeometry args={[0.03 * S, 6, 6]} /><meshBasicMaterial color="#bfe6ff" /></mesh>)}
    </group>
  </group>
);
const Sparks = ({p, t, on = 1}) => !on ? null : <group position={p}>
  {Array.from({length: 22}, (_, k) => { const a = (t * 3 + k * 0.11) % 0.7; return <mesh key={k} position={[Math.cos(k) * a * 2.2, 0.2 - a * a * 5, Math.sin(k * 1.3) * a * 1.4]}><boxGeometry args={[0.035, 0.035, 0.035]} /><meshBasicMaterial color={k % 3 ? '#ffcf6a' : '#fff4c8'} toneMapped={false} /></mesh>; })}
  <pointLight color="#ffb84a" intensity={9 + Math.sin(t * 40) * 3} distance={5} />
</group>;

const shots = (t, street) => {
  // 0-1: a squad of Halos in different suits over the city; then the same face again and again
  if (t < lt(2)) {
    if (t < lt(1)) return {bg: '#8fb8d8', fog: ['#c8dcef', 30, 120], cam: {pos: [0, 1.2, 9], look: [0, 4.5, 0], fov: 52}, scene: <>
      <Sun /><primitive object={street} /><StreetLife t={t} /><Backdrop t={t} />
      {SUITS.map(([s, c], i) => <group key={i} position={[-5 + i * 2, 4 + Math.sin(t * 1.5 + i) * 0.3 + (i % 2) * 1.2, -2 - (i % 3)]} rotation={[0.25, 0, Math.sin(t * 1.2 + i) * 0.25]}><HaloCopy p={[0, 0, 0]} time={t} suit={s} cape={c} seed={9 + i} armR={-2.8} /><mesh position={[0, 1.1, -2.2]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.02, 0.25, 4, 8, 1, true]} /><meshBasicMaterial color={c} transparent opacity={0.35} toneMapped={false} side={2} depthWrite={false} /></mesh></group>)}
    </>};
    return {bg: '#0e1220', cam: {pos: [0, 1.65, 2.6 - (t - lt(1)) * 0.3], look: [0, 1.6, 0], fov: 46}, scene: <>
      <hemisphereLight args={['#dfe6ff', '#0e1220', 0.8]} />
      {Array.from({length: 7}, (_, i) => <HaloCopy key={i} p={[(i - 3) * 0.75, 0, -Math.abs(i - 3) * 0.5]} time={t} suit={SUITS[i % 6][0]} cape={SUITS[i % 6][1]} seed={9} mood="neutral" />)}
    </>};
  }
  // 2-5: the sky cracks; Lisbon with two of everyone; a city arrives still burning
  if (t < lt(6)) {
    if (t < lt(4)) return {bg: '#7f9ac0', fog: ['#a9b8d0', 30, 140], cam: {pos: [0, 1.0, 9], look: [0, 9, -20], fov: 58}, scene: <>
      <Sun i={1.4} /><primitive object={street} /><StreetLife t={t} /><Backdrop t={t} />
    </>};
    if (t < lt(5)) return {bg: '#f2c69a', fog: ['#f0d4b0', 25, 100], cam: {pos: [-2, 1.7, 7], look: [0.5, 1.2, 0], fov: 48}, scene: <>
      <Sun warm="#ffd9a8" i={2.2} /><primitive object={street} /><StreetLife t={t} /><Backdrop t={t} />
      {Array.from({length: 5}, (_, i) => [0, 1].map((d) => <Person key={`${i}${d}`} scale={K} p={[-3 + i * 1.6 + d * 0.62, 0.16, -0.5 + (i % 2)]} ry={0.2} shirt={['#c0392b', '#2980b9', '#27ae60', '#8e44ad', '#e67e22'][i]} hairStyle={['side', 'bun', 'messy', 'spiky', 'side'][i]} time={t} seed={80 + i} mood={d ? 'surprised' : 'worried'} look={[d ? -0.6 : 0.6, 0]} />))}
    </>};
    return {bg: '#2a120a', fog: ['#4a2010', 20, 90], cam: {pos: [-6, 2.5, 9 - (t - lt(5)) * 0.5], look: [0, 3, -4], fov: 50}, scene: <>
      <Night i={0.4} /><primitive object={street} /><StreetLife t={t} /><NightCity />
      <Fire p={[3, 0.2, -4]} t={t} s={3} /><Fire p={[-4, 0.2, -7]} t={t + 0.4} s={2.4} /><Fire p={[8, 0.2, -9]} t={t + 0.8} s={2.6} />
    </>};
  }
  // 6-7: their Halos: one saves for free, one charges by the head, one wears a crown
  if (t < lt(8)) {
    const k = t < lt(7) ? 0 : 1;
    return {bg: '#0e1220', fog: ['#141a30', 20, 90], cam: {pos: [0, 1.6, 6 - k * 0.6], look: [0, 1.4, 0], fov: 50}, scene: <>
      <Night i={1.1} /><NightCity /><pointLight position={[0, 3, 3]} intensity={22} distance={12} color="#dfe6ff" />
      <mesh rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[40, 40]} /><M c="#2e3036" /></mesh>
      <HaloCopy p={[-1.05, 0, 0.3]} ry={0.3} time={t} suit="#f4f1e8" mood="happy" armR={-2.6} />
      <HaloCopy p={[0, 0, -0.4]} time={t} suit="#1d1d22" cape="#8a1a1a" mood="neutral" cash armR={-1.3} seed={12} />
      <HaloCopy p={[1.05, 0, 0.3]} ry={-0.3} time={t} suit="#7a4ad8" cape="#f2c418" crown mood="angry" seed={13} />
    </>};
  }
  // 8-12: Task Force Zero's briefing room; the Null rifle; Ordinal's notebook on the table
  if (t < lt(13)) {
    const cam = t < lt(9) ? {pos: [-3.2, 1.8, 3.4], look: [0, 1.1, -0.6], fov: 50} : t < lt(10) ? {pos: [0.4, 1.55, 0.2], look: [0, 1.5, -1.6], fov: 40} : t < lt(12) ? {pos: [0.6, 1.5, 1.7], look: [0, 1.0, -0.3], fov: 40} : {pos: [0.3, 2.2, 1.1], look: [0, 0.85, -0.2], fov: 40};
    return {bg: '#0b0d12', cam, scene: <>
      <hemisphereLight args={['#bfcbe0', '#0b0d12', 0.8]} />
      <Room wall="#2c3038" floor="#24262c" windowLight="#0b0d12">
        <Lamp p={[0, 2.9, -0.2]} i={9} /><pointLight position={[-2, 2.4, 2]} intensity={6} distance={8} color="#9fc0ff" />
        <Table p={[0, 0, -0.2]} c="#2c2f36" />
        <mesh position={[0, 0.83, -0.2]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[0.6, 0.42]} /><meshStandardMaterial color="#efe6d0" /></mesh>
        {t >= lt(12) && <mesh position={[0.05, 0.835, -0.2]} rotation={[-Math.PI / 2, 0, 0]}><ringGeometry args={[0.1, 0.115, 32]} /><meshBasicMaterial color="#d01818" /></mesh>}
        {[[-1.2, -1.2, 0.5], [1.2, -1.2, -0.5], [-1.4, 0.6, 1.2], [1.4, 0.6, -1.2], [0, -1.6, 0]].map(([x, z, ry], i) => <Trooper key={i} p={[x, 0, z]} ry={ry} time={t} seed={30 + i} aim={i === 4 && t >= lt(10) && t < lt(12) ? 1 : 0} />)}
      </Room>
    </>};
  }
  // 13-14: good Halos and soldiers pulling kids out of a fire together
  if (t < lt(15)) return {bg: '#1a0d08', fog: ['#3a1a10', 20, 80], cam: {pos: [-3.5, 2.0, 5.5], look: [0.5, 1.6, -1], fov: 48}, scene: <>
    <Night i={0.4} /><primitive object={street} /><StreetLife t={t} /><NightCity />
    <Fire p={[4.2, 0.2, -4.5]} t={t} s={2.6} />
    <HaloCopy p={[0.6, 1.2 + Math.sin(t * 2) * 0.1, -1]} ry={-0.4} time={t} armL={-1.2} armR={-1.2} />
    <Person scale={K * 0.7} skin="#e0ac85" shirt="#e67e22" pants="#2b2f3a" hairStyle="bun" p={[0.75, 1.05 + Math.sin(t * 2) * 0.1, -0.7]} ry={-0.4} time={t} seed={91} mood="scared" />
    <Trooper p={[-1.2, 0.16, 0]} ry={0.5} time={t} seed={33} />
    <Person scale={K * 0.7} skin="#8d5a3b" shirt="#3498db" pants="#2b2f3a" hairStyle="messy" p={[-0.6, 0.16, 0.4]} ry={0.2} time={t} seed={92} mood="worried" walk={t * 3} />
  </>};
  // 15-16: the order (2D card over the briefing room)
  if (t < lt(17)) return {bg: '#0b0d12', cam: {pos: [-3.2, 1.8, 3.4], look: [0, 1.1, -0.6], fov: 50}, scene: <>
    <hemisphereLight args={['#bfcbe0', '#0b0d12', 0.3]} />
    <Room wall="#23262e" floor="#1c1e24" windowLight="#0b0d12"><Lamp p={[0, 2.9, -0.2]} i={4} /><Table p={[0, 0, -0.2]} c="#2c2f36" /></Room>
  </>};
  // 17-21: the hangar in Nevada; eighty-one Halos in a line; "Now"; empty spaces
  if (t < lt(22)) {
    const del = (i) => interpolate(t, [lt(20) + 0.05 + i * 0.018, lt(20) + 0.45 + i * 0.018], [0, 1], clamp); // 0 standing .. 1 erased
    const gone = t >= lt(20) + 0.5 + 81 * 0.018;
    const cam = t < lt(18) ? {pos: [-14, 3, 10], look: [0, 1.5, -5], fov: 46} : t < lt(19) ? {pos: [-8, 2.2, 4 - (t - lt(18)) * 0.6], look: [4, 1.4, -5], fov: 44} : t < lt(20) ? {pos: [0.5, 1.7, 5.3], look: [0.0, 1.62, 6.6], fov: 36} : {pos: [-12, 4, 8], look: [0, 0.5, -5], fov: 48};
    const flash = t >= lt(20) && t < lt(20) + 0.5 ? 1 : 0;
    return {bg: '#1a1d22', cam, scene: <>
      <hemisphereLight args={['#eef4ff', '#3a3f46', 0.7 + flash * 2]} />
      <Hangar />
      {Array.from({length: 27}, (_, i) => { const d = del(i); if (d >= 1) return null; const flick = d > 0 && Math.sin(t * 90 + i) > 0.2; return (
        <group key={i} position={[-13 + i + (d > 0 ? Math.sin(t * 70 + i) * 0.04 : 0), 0, -5]} scale={[1 - d * 0.97, 1 + d * 0.3, 1 - d * 0.9]}>
          {!flick && <HaloCopy p={[0, 0, 0]} time={t} seed={9 + (i % 5)} mood={d > 0 ? 'scared' : 'happy'} />}
          {d > 0 && <mesh position={[0, 1.1, 0]}><boxGeometry args={[0.7, 2.3, 0.5]} /><meshBasicMaterial color="#7fe8ff" transparent opacity={0.25 + d * 0.6} toneMapped={false} /></mesh>}
        </group>); })}
      {Array.from({length: 54}, (_, i) => { const d = del(27 + i); if (d >= 1) return null; return <mesh key={i} position={[-13 + (i % 27), 1.0, -6.2 - Math.floor(i / 27) * 1.2]} scale={[1 - d * 0.95, 1 + d * 0.2, 1 - d * 0.9]}><boxGeometry args={[0.5, 2, 0.3]} /><meshStandardMaterial color={d > 0 ? '#7fe8ff' : '#f4f1e8'} emissive={d > 0 ? '#3fc8ff' : '#000'} emissiveIntensity={d * 2} /></mesh>; })}
      {t >= lt(20) && t < lt(20) + 0.6 && [-3, -1, 1, 3].map((x, i) => <mesh key={`beam${i}`} position={[x * 0.5 - 0.0, 1.4, -0.5]} rotation={[Math.PI / 2 - 0.05, 0, -x * 0.08]}><cylinderGeometry args={[0.03, 0.03, 9, 6]} /><meshBasicMaterial color="#9ff2ff" toneMapped={false} transparent opacity={1 - (t - lt(20)) / 0.6} /></mesh>)}
      {t >= lt(20) && Array.from({length: 81}, (_, i) => <mesh key={i} position={[-13 + (i % 27), 0.01, -5 - Math.floor(i / 27) * 1.2]} rotation={[-Math.PI / 2, 0, 0]}><ringGeometry args={[0.28, 0.32, 24]} /><meshBasicMaterial color="#ffffff" transparent opacity={0.6 * del(i)} /></mesh>)}
      {[-3, -1, 1, 3].map((x, i) => <Trooper key={i} p={[x, 0, 4]} ry={Math.PI} time={t} seed={40 + i} aim={ease(t, lt(19) + i * 0.08)} />)}
      <Trooper p={[0, 0, 6.6]} ry={Math.PI} time={t} seed={50} aim={ease(t, lt(19)) * (1 - ease(t, lt(21)))} />
    </>};
  }
  // 22-24: Ordinal's notes point to the bridge, the night before it fell
  if (t < lt(25)) return {bg: '#0b1020', fog: ['#141a30', 40, 160], cam: {pos: [-14, 3, 22 - (t - lt(22)) * 0.6], look: [0, 0, 0], fov: 40}, scene: <>
    <Night i={1.2} /><directionalLight position={[10, 20, 30]} intensity={1.2} color="#9fb6ff" /><RiverBridge snap={0} t={t} />
  </>};
  // 25-29: through the Loop; under the bridge at 11:40 pm; the hood turns; a crying kid
  if (t < lt(30)) {
    if (t < lt(26)) return {bg: '#0e1420', cam: {pos: [0.2, -0.9, 3 - (t - lt(25)) * 2], look: [0, -1.2, -3], fov: 56}, scene: <>
      <hemisphereLight args={['#dceeff', '#1a1c22', 0.5]} /><LoopTunnel t={t} overload={1} />
    </>};
    const turned = interpolate(t, [lt(27) + 0.6, lt(28) - 0.2], [0, 1], clamp);
    const cam = t < lt(27) ? {pos: [2.6, -1.0, 6.0], look: [0, -1.4, 3.0], fov: 44} : t < lt(28) ? {pos: [2.0, -0.9, 5.2], look: [0, -1.4, 3.0], fov: 42} : {pos: [0.3, -0.5, 4.5], look: [0.2, -0.7, 2.9], fov: 40};
    return {bg: '#060810', fog: ['#0b1020', 20, 90], cam, scene: <>
      <Night i={0.7} /><RiverBridge snap={0} t={t} />
      <Hood p={[0.2, -2.15, 2.9]} ry={Math.PI} time={t} turned={turned} sad={t >= lt(28)} />
      <Sparks p={[0.2, -1.6, 2.6]} t={t} on={turned < 0.3} />
      <Trooper p={[-1.2, -2.15, 4.6]} ry={2.6} time={t} seed={50} aim={ease(t, lt(27))} />
      <pointLight position={[0.6, -0.2, 4.0]} color="#bfe0ff" intensity={turned * 2.5} distance={3} />
    </>};
  }
  return {bg: '#060810', cam: {pos: [0.3, -0.5, 4.5], look: [0.2, -0.7, 2.9], fov: 40}, scene: <>
    <Night i={0.7} /><pointLight position={[0.6, -0.2, 4.0]} color="#bfe0ff" intensity={2.5} distance={3} /><RiverBridge snap={0} t={t} /><Hood p={[0.2, -2.15, 2.9]} ry={Math.PI} time={t} turned={1} sad />
  </>};
};

// slow push toward the look-at point since the current line started, plus a little handheld drift
const pushed = (cam, t) => { const st = [...timing.lines].reverse().find((x) => t >= x) ?? 0, k = Math.min(1, (t - st) * 0.05); return cam.pos.map((v, i) => v + (cam.look[i] - v) * k + (i === 0 ? Math.sin(t * 1.3) * 0.02 : i === 1 ? Math.cos(t * 1.1) * 0.015 : 0)); };

export const HfhEp5 = ({audio}) => {
  const f = useCurrentFrame(), t = f / FPS;
  const street = useStreet();
  const s = shots(t, street);
  const word = [...timing.words].reverse().find(([, st]) => t >= st);
  const end = t >= lt(30);
  const cut = timing.lines.some((x) => Math.abs(t - x) < 0.04) ? 1 : 0;
  const crack = t >= lt(2) && t < lt(4) ? interpolate(t - lt(2), [0, 0.8], [0, 1], clamp) : 0;
  const now = t >= lt(20) && t < lt(20) + 0.5;
  return (
    <AbsoluteFill style={{background: s.bg}}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{antialias: false, toneMapping: 0}}>
        <Cam pos={pushed(s.cam, t)} look={s.cam.look} fov={s.cam.fov} />
        <color attach="background" args={[s.bg]} />
        {s.fog && <fog attach="fog" args={s.fog} />}
        {s.scene}
        <Film focus={s.cam.look} bg={s.bg} mood={s.mood} />
      </ThreeCanvas>
      {/* the sky cracking open, another world's light through the gaps */}
      {crack > 0 && <svg width={1080} height={1920} style={{position: 'absolute'}}>{Array.from({length: 7}, (_, i) => { let x = 540 + (rnd(i) - 0.5) * 200, y = 200; let d = `M ${x} ${y}`; for (let j = 0; j < 7; j++) { x += (rnd(i * 9 + j) - 0.5) * 220 * crack; y += 70 * crack; d += ` L ${x} ${y}`; } return <g key={i}><path d={d} stroke="#ff9a3a" strokeWidth={14} fill="none" opacity={0.35} /><path d={d} stroke="#fff2d0" strokeWidth={4} fill="none" /></g>; })}</svg>}
      {t >= lt(15) && t < lt(17) && (
        <div style={{position: 'absolute', top: 330, left: 120, right: 120, background: '#f4f0e6', padding: '40px 50px', transform: 'rotate(-2deg)', boxShadow: '0 30px 60px #000c', fontFamily: 'Montserrat', fontWeight: 900, color: '#111'}}>
          <div style={{fontSize: 34, borderBottom: '4px solid #111', paddingBottom: 12}}>UN TASK FORCE ZERO · ORDER 0081</div>
          <div style={{fontSize: 56, marginTop: 24, lineHeight: 1.15}}>Every copy of Halo is a risk.</div>
          <div style={{marginTop: 30, display: 'inline-block', border: '8px solid #c62828', color: '#c62828', fontSize: 80, padding: '6px 26px', transform: `rotate(-8deg) scale(${interpolate(t - lt(15), [0.4, 0.6], [2, 1], clamp)})`, opacity: t - lt(15) > 0.4 ? 1 : 0}}>NO EXCEPTIONS</div>
        </div>
      )}
      {t >= lt(18) && t < lt(19) && <div style={{position: 'absolute', top: 330, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, fontSize: 160, color: '#fff', WebkitTextStroke: '12px #000', paintOrder: 'stroke fill'}}>81<div style={{fontSize: 54, color: '#ffd86b'}}>HALOS</div></div>}
      {t >= lt(25) + 0.6 && t < lt(26) + 1.2 && <div style={{position: 'absolute', top: 330, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, color: '#ffcf6a', fontSize: 130, textShadow: '0 0 30px #f80a'}}>11:40 PM</div>}
      <svg width={1080} height={1920} style={{position: 'absolute', opacity: 0.14, mixBlendMode: 'overlay'}}><filter id="gr"><feTurbulence type="fractalNoise" baseFrequency="0.9" seed={f % 19} /></filter><rect width={1080} height={1920} filter="url(#gr)" /></svg>
      <AbsoluteFill style={{background: '#000', opacity: cut * 0.5}} />
      {now && <AbsoluteFill style={{background: '#e8f4ff', opacity: interpolate(t - lt(20), [0, 0.5], [1, 0], clamp)}} />}
      {word && !end && (
        <div style={{position: 'absolute', top: 1180, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, fontSize: 118, color: '#fff', WebkitTextStroke: '14px #000', paintOrder: 'stroke fill', transform: `scale(${interpolate(t - word[1], [0, 0.07], [1.18, 1], clamp)})`}}>{word[0]}</div>
      )}
      {end && (
        <AbsoluteFill style={{background: '#000b', justifyContent: 'center', alignItems: 'center', fontFamily: 'Montserrat', fontWeight: 900, color: '#fff', textAlign: 'center'}}>
          <div style={{fontSize: 70, color: '#ffd86b'}}>HEROES FOR HIRE</div>
          <div style={{fontSize: 190, WebkitTextStroke: '14px #000', paintOrder: 'stroke fill', transform: `scale(${interpolate(t - lt(30), [0, 0.2], [1.4, 1], clamp)})`}}>PART 6</div>
          <div style={{marginTop: 40, fontSize: 64, background: t - lt(30) > 1.1 ? '#3a3f4b' : '#2f8cff', borderRadius: 40, padding: '18px 60px'}}>{t - lt(30) > 1.1 ? 'Following' : 'Follow'}</div>
        </AbsoluteFill>
      )}
      {audio && <Audio src={staticFile(audio)} />}
    </AbsoluteFill>
  );
};

export {Hood, Sparks, Trooper};

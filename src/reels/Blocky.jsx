// Blocky-toy story reel (Rinsly-style look, our own characters): cinematic 3D scenes with blocky people,
// one big white word at a time, film grain. Test episode: "In this world, sleep is illegal."
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {streetKit} from './bridgeKit.js';
import {AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame} from 'remotion';
import '@fontsource/montserrat/900.css';

const FPS = 30, clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'};
export const BLOCKY_WORDS = [["IN", 0.0], ["THIS", 0.24], ["WORLD", 0.48], ["SLEEP", 0.72], ["IS", 1.04], ["ILLEGAL", 1.12], ["IF", 1.92], ["THEY", 2.16], ["CATCH", 2.32], ["YOU", 2.56], ["WITH", 2.72], ["YOUR", 2.88], ["EYES", 3.04], ["CLOSED", 3.28], ["FOR", 3.6], ["MORE", 3.76], ["THAN", 3.92], ["TEN", 4.12], ["SECONDS", 4.32], ["YOU", 4.8], ["DISAPPEAR", 4.96], ["MY", 5.84], ["NAME", 6.08], ["IS", 6.24], ["ARJUN", 6.32], ["AND", 6.96], ["LAST", 7.12], ["NIGHT", 7.2], ["I", 7.36], ["FELL", 7.52], ["ASLEEP", 7.68], ["IN", 7.92], ["MATH", 8.08], ["CLASS", 8.4]];
export const BLOCKY_SECONDS = 10;

// Classic blocky-avatar proportions (2-stud torso, 1-stud limbs, small rounded-cylinder head), smooth plastic.
const S = 0.55; // one stud
const torsoGeo = new RoundedBoxGeometry(2 * S, 2 * S, 1 * S, 4, 0.06);
const limbGeo = new RoundedBoxGeometry(1 * S, 2 * S, 1 * S, 4, 0.06);
const headGeo = (() => { // a cylinder with rounded top and bottom edges
  const r = 0.62 * S, h = 0.6 * S, b = 0.14 * S, pts = [new THREE.Vector2(0, -h)];
  for (let i = 0; i <= 6; i++) { const a = -Math.PI / 2 + (i / 6) * Math.PI / 2; pts.push(new THREE.Vector2(r - b + Math.cos(a) * b, -h + b + Math.sin(a) * b)); }
  for (let i = 0; i <= 6; i++) { const a = (i / 6) * Math.PI / 2; pts.push(new THREE.Vector2(r - b + Math.cos(a) * b, h - b + Math.sin(a) * b)); }
  pts.push(new THREE.Vector2(0, h));
  return new THREE.LatheGeometry(pts, 48);
})();
let camoCache;
const camoTex = () => {
  if (camoCache) return camoCache;
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  g.fillStyle = '#6b7046'; g.fillRect(0, 0, 256, 256);
  let sd = 7; const r = () => ((sd = (sd * 16807) % 2147483647) / 2147483647);
  for (const col of ['#4c5236', '#8a8459', '#3a3a2a', '#7a6a48']) for (let i = 0; i < 26; i++) { g.fillStyle = col; g.beginPath(); const x = r() * 256, y = r() * 256; for (let k = 0; k < 7; k++) { const a = (k / 7) * 6.283, rr = 10 + r() * 18; g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr * 0.7); } g.fill(); }
  camoCache = new THREE.CanvasTexture(c); camoCache.colorSpace = THREE.SRGBColorSpace; camoCache.wrapS = camoCache.wrapT = THREE.RepeatWrapping; return camoCache;
};
// Grey fabric textures, tinted by the material colour: soft shading top to bottom, fine weave noise, seams and a hem,
// so shirts and trousers read as cloth instead of flat plastic.
const fabCache = {};
const fabTex = (kind) => {
  if (fabCache[kind]) return fabCache[kind];
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#f4f4f4'); gr.addColorStop(1, '#cfcfcf'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  let sd = kind === 'pants' ? 11 : 5; const r = () => ((sd = (sd * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < 2600; i++) { const v = 200 + r() * 55 | 0; g.fillStyle = `rgba(${v},${v},${v},0.35)`; g.fillRect(r() * 256, r() * 256, 1.5, 1.5); }
  g.strokeStyle = 'rgba(0,0,0,0.05)'; g.lineWidth = 1;
  for (let i = -256; i < 256; i += kind === 'pants' ? 5 : 7) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i + 256, 256); g.stroke(); }
  // soft folds
  for (let i = 0; i < 4; i++) { const x = 30 + r() * 196, y = 40 + r() * 170; const f = g.createRadialGradient(x, y, 0, x, y, 40); f.addColorStop(0, 'rgba(0,0,0,0.09)'); f.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = f; g.fillRect(x - 40, y - 12, 80, 24); }
  // hem and edge seams with stitching
  g.fillStyle = 'rgba(0,0,0,0.12)'; g.fillRect(0, 232, 256, 24);
  g.strokeStyle = 'rgba(0,0,0,0.25)'; g.setLineDash([6, 5]); g.lineWidth = 2;
  g.beginPath(); g.moveTo(0, 228); g.lineTo(256, 228); g.stroke();
  g.beginPath(); g.moveTo(8, 0); g.lineTo(8, 230); g.moveTo(248, 0); g.lineTo(248, 230); g.stroke();
  if (kind === 'pants') { g.beginPath(); g.moveTo(128, 0); g.lineTo(128, 60); g.stroke(); g.beginPath(); g.arc(40, 0, 50, 0.1, 1.4); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return (fabCache[kind] = t);
};
const M = ({c, r = 0.6, m = 0, e, ei = 0, ...p}) => <meshStandardMaterial color={c} roughness={r} metalness={m} emissive={e || '#000'} emissiveIntensity={ei} {...p} />;

const textTex = (lines, bg, fg, w = 1024, h = 512, font = 'Montserrat') => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d');
  if (bg) { g.fillStyle = bg; g.fillRect(0, 0, w, h); }
  g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle';
  lines.forEach(([t, s], k) => { g.font = `900 ${s}px ${font}, Arial`; g.fillText(t, w / 2, h / 2 + (k - (lines.length - 1) / 2) * s * 1.1); });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
const windowsTex = (seed, lit = 0.45) => {
  const c = document.createElement('canvas'); c.width = 256; c.height = 512; const g = c.getContext('2d');
  g.fillStyle = '#1b1f2c'; g.fillRect(0, 0, 256, 512);
  let s = seed; const r = () => ((s = (s * 9301 + 49297) % 233280) / 233280);
  for (let y = 12; y < 500; y += 34) for (let x = 12; x < 250; x += 30) { g.fillStyle = r() < lit ? (r() < 0.5 ? '#ffd98a' : '#bfe3ff') : '#0e1118'; g.fillRect(x, y, 18, 22); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
};

// A blocky person. eyes: 0 closed .. 1 open. pose: walk phase, arm angles.

// Layered hair: a cap, a back/side shell over the ears, and a style-specific fringe made of rounded chunks
// in two tones, so it reads like a sculpted avatar hairpiece rather than a single block.
const chunk = new RoundedBoxGeometry(1, 1, 1, 3, 0.18);
const Hair = ({style, color}) => {
  const base = new THREE.Color(color), dark = base.clone().multiplyScalar(0.72), light = base.clone().multiplyScalar(1.18);
  const hr = 0.62 * S, mat = (c) => <meshStandardMaterial color={c} roughness={0.55} />;
  const C = ({p, s, r = [0, 0, 0], c = base}) => <mesh geometry={chunk} castShadow position={p.map((v) => v * S)} scale={s.map((v) => v * S)} rotation={r}>{mat(c)}</mesh>;
  return (
    <group>
      {style === 'spiky' ? <>
        {/* short cut: a band over the head's top edge, a low dome, and a back/sides piece the same width so nothing sticks out */}
        <mesh castShadow position={[0, 0.53 * S, -0.02 * S]}><cylinderGeometry args={[hr * 1.05, hr * 1.05, 0.28 * S, 32]} />{mat(base)}</mesh>
        <mesh castShadow position={[0, 0.66 * S, -0.02 * S]} scale={[1.05, 0.32, 1.05]}><sphereGeometry args={[hr, 32, 12, 0, Math.PI * 2, 0, Math.PI / 2]} />{mat(base)}</mesh>
        <mesh castShadow position={[0, 0.24 * S, -0.02 * S]}><cylinderGeometry args={[hr * 1.05, hr * 1.03, 0.56 * S, 32, 1, true, Math.PI * 0.62, Math.PI * 0.76]} /><meshStandardMaterial color={dark} roughness={0.6} side={THREE.DoubleSide} /></mesh>
        {[-1, 1].map((sd) => <mesh key={`sb${sd}`} castShadow position={[sd * 0.64 * S, 0.3 * S, 0.12 * S]}><boxGeometry args={[0.06 * S, 0.3 * S, 0.2 * S]} />{mat(dark)}</mesh>)}
        {[-0.33, -0.11, 0.11, 0.33].map((x, k) => <mesh key={`fr${k}`} castShadow position={[x * S, 0.42 * S, 0.6 * S]} rotation={[Math.PI - 0.15, 0, 0]}><coneGeometry args={[0.12 * S, (0.16 + (k % 2) * 0.05) * S, 5]} />{mat(k % 2 ? light : base)}</mesh>)}
      </> : <>
      <mesh castShadow position={[0, 0.4 * S, -0.04 * S]} scale={[1.1, 0.62, 1.12]}><sphereGeometry args={[hr, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2]} />{mat(base)}</mesh>
      {/* back and sides, open at the face */}
      <mesh castShadow position={[0, (style === 'spiky' ? 0.235 : 0.12) * S, -0.02 * S]}><cylinderGeometry args={[hr * 1.07, hr * 1.04, (style === 'bun' ? 0.7 : style === 'spiky' ? 0.62 : 0.85) * S, 32, 1, true, Math.PI * 0.34, Math.PI * 1.32]} /><meshStandardMaterial color={dark} roughness={0.6} side={THREE.DoubleSide} /></mesh>
      </>}
      {style === 'side' && <>
        {[[-0.38, 0.62, 0.42, 0.5, -0.3], [-0.1, 0.66, 0.46, 0.55, -0.4], [0.18, 0.64, 0.44, 0.5, -0.55], [0.42, 0.56, 0.38, 0.42, -0.75]].map(([x, y, z, w, rz], k) => <C key={k} p={[x, y, z]} s={[w, 0.22, 0.32]} r={[0.35, 0, rz]} c={k % 2 ? light : base} />)}
        <C p={[0.05, 0.78, 0.05]} s={[1.05, 0.2, 1.0]} r={[0, 0, -0.08]} c={base} />
      </>}
      {style === 'spiky' && [
        // [x, z, lean back, lean out, height, radius]: gelled fringe up front, taller tufts swept back over the crown
        [-0.34, 0.36, -0.2, 0.35, 0.42, 0.2], [-0.11, 0.42, -0.28, 0.1, 0.5, 0.21], [0.13, 0.42, -0.3, -0.12, 0.52, 0.21], [0.36, 0.34, -0.22, -0.38, 0.42, 0.2],
        [-0.28, 0.06, -0.55, 0.3, 0.6, 0.23], [0.0, 0.1, -0.6, 0, 0.68, 0.24], [0.28, 0.05, -0.55, -0.3, 0.6, 0.23],
        [-0.22, -0.28, -0.95, 0.25, 0.5, 0.22], [0.2, -0.3, -0.95, -0.25, 0.5, 0.22],
        [-0.5, 0.02, -0.3, 1.0, 0.36, 0.18], [0.5, 0.02, -0.3, -1.0, 0.36, 0.18],
      ].map(([x, z, lb, lo, h, r], k) => {
        const y = 0.8 - (x * x + z * z) * 0.5;
        return <group key={k} position={[x * S, y * S, z * S]} rotation={[lb, 0, lo]}><mesh castShadow position={[0, h * 0.42 * S, 0]}><coneGeometry args={[r * S, h * S, 5]} />{mat([base, light, dark][k % 3])}</mesh></group>;
      })}
      {style === 'messy' && [[-0.3, 0.75, 0.2, 0.5, 0.4], [0.15, 0.82, 0.1, 0.6, -0.3], [0.35, 0.7, -0.2, 0.5, 0.6], [-0.2, 0.7, -0.35, 0.55, -0.5], [0, 0.6, 0.45, 0.7, 0.2]].map(([x, y, z, w, r], k) => <C key={k} p={[x, y, z]} s={[w, 0.26, 0.4]} r={[r * 0.6, r, r * 0.5]} c={k % 2 ? light : base} />)}
      {style === 'bun' && <>
        <mesh castShadow position={[0, 0.82 * S, -0.42 * S]}><sphereGeometry args={[0.3 * S, 20, 14]} />{mat(base)}</mesh>
        <mesh position={[0, 0.72 * S, -0.34 * S]} rotation={[0.9, 0, 0]}><torusGeometry args={[0.2 * S, 0.05 * S, 8, 20]} /><meshStandardMaterial color="#c0392b" roughness={0.5} /></mesh>
        {[-1, 1].map((sd) => <C key={sd} p={[sd * 0.32, 0.6, 0.4]} s={[0.5, 0.18, 0.3]} r={[0.4, 0, sd * 0.35]} c={light} />)}
      </>}
    </group>
  );
};

// A blocky avatar. eyes: 0 closed .. 1 open. hairStyle: 'spiky' | 'side' | 'bun' | 'none'.
const Person = ({p = [0, 0, 0], ry = 0, skin = '#f5cd8a', shirt = '#3d7be0', pants = '#2b2f3a', hair = '#3b2a1e', eyes = 1, walk = 0, armL = 0, armR = 0, headTilt = 0, headTurn = 0, scale = 1, visor, hat, sit = 0, hairStyle = 'side', mood = 'calm', shoes = '#2a2523', belt = '#3a2a1c', print, jacket, backpack, watch, time = 0, talk = 0, look = [0, 0], seed = 0, soldier, rifle, tf, outfit}) => {
  const camo = soldier && !tf ? camoTex() : null;
  if (tf) { shirt = '#17181c'; pants = '#17181c'; shoes = '#0e0e10'; belt = '#26221a'; }
  // natural walk: legs and arms swing on a smooth curve, the body bobs twice per stride and the shoulders counter-twist
  const moving = walk !== 0, sw = Math.sin(walk) * 0.62, plastic = {r: 0.55, m: 0.0}, cloth = {r: 0.85, m: 0.0};
  const bob = moving ? (1 - Math.cos(2 * walk)) * 0.045 * S : Math.sin(time * 1.6 + seed) * 0.015 * S; // smooth step bounce; idle: breathing
  const twist = moving ? Math.sin(walk) * 0.09 : 0, idleArm = moving ? 0 : Math.sin(time * 1.6 + seed) * 0.03;
  // standing still is never frozen: weight shifts side to side, the chest breathes, the eyes wander;
  // talking adds hand gestures and nods; walking leans forward a little
  const idle = !moving && !sit, sway = idle ? Math.sin(time * 0.9 + seed) * 0.035 * S : 0;
  const breathe = idle ? 1 + Math.sin(time * 1.6 + seed) * 0.012 : 1, lean = moving ? 0.07 : 0;
  // gestures follow a smooth uneven signal: an arm lifts at irregular moments, holds, then eases down
  const nz = (x) => (Math.sin(x) + Math.sin(x * 1.7 + 1.3) * 0.6 + Math.sin(x * 2.9 + 2.1) * 0.3) / 1.9;
  const ss = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
  const talking = talk && !moving, gR = talking ? ss(0.1, 0.6, nz(time * 1.1 + seed)) : 0, gL = talking ? ss(0.3, 0.8, nz(time * 0.9 + seed + 5)) * 0.7 : 0;
  const beat = talking ? Math.sin(time * 6.5 + seed) * 0.05 : 0; // small emphasis while a hand is up
  const nod = talking ? nz(time * 3.2 + seed) * 0.045 : 0, glance = idle && !talk ? nz(time * 0.4 + seed * 2) * 0.09 : 0;
  // blinks every few seconds; eyes close fully for ~0.12 s
  const bt = (time + seed * 1.7) % (2.6 + (seed % 3) * 0.7), blink = bt < 0.12 ? Math.abs(bt - 0.06) / 0.06 : 1;
  const eyesOpen = Math.min(eyes, blink) * (mood === 'surprised' || mood === 'scared' ? 1.25 : mood === 'happy' ? 0.75 : 1);
  const mouthOpen = talk ? 0.35 + 0.65 * Math.abs(Math.sin(time * 13 + seed)) * Math.abs(Math.sin(time * 5.3 + seed)) : 0;
  const hr = 0.62 * S, fz = hr + 0.005; // face plane just in front of the head
  return (
    <group position={p} rotation={[0, ry, 0]} scale={scale}>
      {[-1, 1].map((sd) => <group key={sd} position={[sd * 0.5 * S, 2 * S, 0]} rotation={[sit ? -Math.PI / 2 : sd * -sw, 0, 0]}><mesh geometry={limbGeo} castShadow position={[0, -S, 0]}><M c={tf ? '#17181c' : soldier ? '#ffffff' : pants} map={camo || fabTex('pants')} {...cloth} /></mesh><mesh castShadow position={[0, -1.88 * S, 0.04 * S]}><boxGeometry args={[1.04 * S, 0.26 * S, 1.12 * S]} /><M c={soldier ? '#2a221a' : shoes} r={0.5} /></mesh>{soldier && <mesh castShadow position={[0, -1.55 * S, 0]}><boxGeometry args={[1.06 * S, 0.5 * S, 1.06 * S]} /><M c="#2a221a" r={0.5} /></mesh>}<mesh position={[0, -1.98 * S, 0.06 * S]}><boxGeometry args={[1.06 * S, 0.07 * S, 1.14 * S]} /><M c="#e9e6df" /></mesh></group>)}
      <group position={[sway, bob, 0]} rotation={[lean + (gR + gL) * 0.02, twist, -sway * 0.6]}>
      <mesh geometry={torsoGeo} castShadow position={[0, 3 * S, 0]} scale={[1, breathe, 1]}><M c={tf ? '#17181c' : soldier ? '#ffffff' : shirt} map={camo || fabTex('shirt')} {...cloth} /></mesh>
      {!soldier && !tf && !jacket && <mesh position={[0, 3.98 * S, 0.506 * S]}><circleGeometry args={[0.3 * S, 24, Math.PI, Math.PI]} /><M c={skin} {...plastic} /></mesh>}
      {!soldier && !tf && !jacket && <mesh position={[0, 3.98 * S, 0.507 * S]}><ringGeometry args={[0.3 * S, 0.38 * S, 24, 1, Math.PI, Math.PI]} /><M c={new THREE.Color(shirt).multiplyScalar(0.75)} {...cloth} /></mesh>}
      {soldier && <>
        {/* plate carrier vest with pouches */}
        <mesh castShadow position={[0, 3.05 * S, 0]}><boxGeometry args={[1.86 * S, 1.6 * S, 1.2 * S]} /><M c={tf ? "#1d1e22" : "#4a4b35"} r={0.8} /></mesh>
        {tf && <><mesh position={[0, 3.82 * S, 0.62 * S]}><boxGeometry args={[0.7 * S, 0.12 * S, 0.06 * S]} /><M c="#b59a6a" /></mesh><mesh position={[-0.55 * S, 3.45 * S, 0.64 * S]}><boxGeometry args={[0.3 * S, 0.5 * S, 0.16 * S]} /><M c="#222" /></mesh><mesh position={[-0.6 * S, 3.85 * S, 0.66 * S]}><cylinderGeometry args={[0.02 * S, 0.02 * S, 0.5 * S, 6]} /><M c="#111" /></mesh>{[0, 1, 2, 3].map((k) => <mesh key={k} position={[0, 2.25 * S + k * 0.36 * S, -0.92 * S]}><boxGeometry args={[1.32 * S, 0.05 * S, 0.02 * S]} /><M c="#0c0c0e" /></mesh>)}</>}
        {[-0.55, 0, 0.55].map((x) => <mesh key={x} castShadow position={[x * S, 2.6 * S, 0.66 * S]}><boxGeometry args={[0.48 * S, 0.55 * S, 0.22 * S]} /><M c={tf ? '#26272c' : '#3e3f2c'} r={0.85} /></mesh>)}
        {[-0.55, 0, 0.55].map((x) => <mesh key={`f${x}`} position={[x * S, 2.86 * S, 0.78 * S]}><boxGeometry args={[0.5 * S, 0.08 * S, 0.06 * S]} /><M c="#33341f" /></mesh>)}
        {!tf && <mesh position={[0.45 * S, 3.5 * S, 0.62 * S]}><boxGeometry args={[0.5 * S, 0.32 * S, 0.06 * S]} /><M c="#2f6fb5" /></mesh>}
        <mesh castShadow position={[0, 3.0 * S, -0.72 * S]}><boxGeometry args={[1.3 * S, 1.4 * S, 0.4 * S]} /><M c={tf ? "#1d1e22" : "#3e3f2c"} r={0.85} /></mesh>
        {[-0.7, 0.7].map((x) => <mesh key={`s${x}`} position={[x * S, 3.85 * S, 0]}><boxGeometry args={[0.3 * S, 0.12 * S, 1.24 * S]} /><M c="#3e3f2c" /></mesh>)}
      </>}
      <mesh position={[0, 2.12 * S, 0]}><boxGeometry args={[2.03 * S, 0.2 * S, 1.03 * S]} /><M c={belt} r={0.5} /></mesh>
      <mesh position={[0, 2.12 * S, 0.52 * S]}><boxGeometry args={[0.26 * S, 0.16 * S, 0.03 * S]} /><M c="#c9a646" m={0.6} r={0.3} /></mesh>
      <mesh position={[0, 3.93 * S, 0.12 * S]} rotation={[0, Math.PI / 4, 0]}><boxGeometry args={[0.42 * S, 0.08 * S, 0.42 * S]} /><M c={new THREE.Color(shirt).multiplyScalar(0.7)} /></mesh>
      {/* everyday outfits, picked by seed unless given: hoodie, button-up shirt, or a striped tee */}
      {!soldier && !tf && !jacket && !print && (() => {
        const o = outfit || ['hoodie', 'shirt', 'tee', 'hoodie', 'tee', 'shirt'][Math.abs(seed) % 6], base = new THREE.Color(shirt);
        const dk = base.clone().multiplyScalar(0.78), lt = base.clone().lerp(new THREE.Color('#ffffff'), 0.35), accent = base.clone().offsetHSL(0.5, 0, 0);
        if (o === 'hoodie') return <>
          <mesh geometry={chunk} castShadow position={[0, 3.98 * S, -0.38 * S]} scale={[1.45 * S, 0.42 * S, 0.5 * S]}><M c={dk} map={fabTex('shirt')} {...cloth} /></mesh>
          <mesh position={[0, 2.5 * S, 0.512 * S]}><boxGeometry args={[1.15 * S, 0.55 * S, 0.03 * S]} /><M c={dk} map={fabTex('shirt')} {...cloth} /></mesh>
          {[-0.16, 0.16].map((x) => <mesh key={x} position={[x * S, 3.55 * S, 0.53 * S]}><cylinderGeometry args={[0.025 * S, 0.025 * S, 0.55 * S, 6]} /><M c="#f2f2f2" /></mesh>)}
        </>;
        if (o === 'shirt') return <>
          {[-1, 1].map((sd) => <mesh key={sd} position={[sd * 0.24 * S, 3.9 * S, 0.53 * S]} rotation={[0.2, 0, sd * 0.5]}><boxGeometry args={[0.36 * S, 0.17 * S, 0.04 * S]} /><M c={lt} {...cloth} /></mesh>)}
          <mesh position={[0, 3.0 * S, 0.511 * S]}><boxGeometry args={[0.12 * S, 1.75 * S, 0.02 * S]} /><M c={dk} {...cloth} /></mesh>
          {[3.55, 3.15, 2.75, 2.35].map((y) => <mesh key={y} position={[0, y * S, 0.524 * S]}><circleGeometry args={[0.035 * S, 10]} /><M c="#f1ece0" r={0.3} /></mesh>)}
          <mesh position={[0.52 * S, 3.35 * S, 0.512 * S]}><boxGeometry args={[0.42 * S, 0.42 * S, 0.02 * S]} /><M c={dk} map={fabTex('shirt')} {...cloth} /></mesh>
        </>;
        return <>{[3.35, 3.0].map((y) => <mesh key={y} position={[0, y * S, 0.509 * S]}><boxGeometry args={[2.02 * S, 0.16 * S, 0.02 * S]} /><M c={accent} map={fabTex('shirt')} {...cloth} /></mesh>)}</>;
      })()}
      {print && <mesh position={[0, 3.15 * S, 0.505 * S]}><circleGeometry args={[0.32 * S, 24]} /><meshStandardMaterial color={print} roughness={0.5} /></mesh>}
      {print && <mesh position={[0, 3.15 * S, 0.507 * S]}><ringGeometry args={[0.32 * S, 0.37 * S, 24]} /><meshStandardMaterial color="#ffffff" roughness={0.5} /></mesh>}
      {jacket && [-1, 1].map((sd) => <mesh key={sd} castShadow position={[sd * 0.62 * S, 3 * S, 0.05 * S]}><boxGeometry args={[0.78 * S, 2.02 * S, 1.08 * S]} /><M c={jacket} r={0.55} /></mesh>)}
      {jacket && [-1, 1].map((sd) => <mesh key={`c${sd}`} position={[sd * 0.32 * S, 3.75 * S, 0.56 * S]} rotation={[0, 0, sd * 0.5]}><boxGeometry args={[0.22 * S, 0.6 * S, 0.06 * S]} /><M c={new THREE.Color(jacket).multiplyScalar(0.8)} /></mesh>)}
      {backpack && <><mesh castShadow position={[0, 3.05 * S, -0.78 * S]}><boxGeometry args={[1.5 * S, 1.7 * S, 0.6 * S]} /><M c={backpack} r={0.6} /></mesh><mesh position={[0, 2.75 * S, -1.1 * S]}><boxGeometry args={[1.1 * S, 0.6 * S, 0.12 * S]} /><M c={new THREE.Color(backpack).multiplyScalar(0.75)} /></mesh>{[-1, 1].map((sd) => <mesh key={sd} position={[sd * 0.6 * S, 3.4 * S, 0.02 * S]}><boxGeometry args={[0.18 * S, 1.3 * S, 1.06 * S]} /><M c={new THREE.Color(backpack).multiplyScalar(0.6)} /></mesh>)}</>}
      {[[-1, armL, -sw, gL], [1, armR, sw, gR]].map(([sd, a, s, g]) => (
        <group key={sd} position={[sd * 1.5 * S, 3.5 * S, 0]} rotation={[(rifle ? s * 0.12 : s * 0.85) + a + idleArm - (a === 0 && !rifle ? g * (0.7 + beat) : 0), rifle ? sd * -0.35 : 0, sd * ((moving ? 0.04 : 0.02) + (a === 0 ? g * 0.12 : 0))]}>
          {/* rounded shoulder: the arm turns around this cap, so no square corner pokes out when it swings */}
          <mesh castShadow rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.51 * S, 0.51 * S, 1.02 * S, 24]} /><M c={tf ? '#17181c' : soldier ? '#ffffff' : jacket || shirt} map={camo || fabTex('shirt')} {...cloth} /></mesh>
          <mesh castShadow position={[0, -0.75 * S, 0]}><boxGeometry args={[1 * S, 1.5 * S, 1 * S]} /><M c={tf ? '#17181c' : skin} {...plastic} /></mesh>{tf && <mesh position={[0, -1.32 * S, 0]}><boxGeometry args={[1.06 * S, 0.4 * S, 1.06 * S]} /><M c="#0b0b0d" r={0.7} /></mesh>}
          <mesh castShadow position={[0, -0.48 * S, 0]}><boxGeometry args={[1.02 * S, 0.96 * S, 1.02 * S]} /><M c={tf ? '#17181c' : soldier ? '#ffffff' : jacket || shirt} map={camo || fabTex('shirt')} {...cloth} /></mesh>{soldier && <mesh position={[0, -0.9 * S, 0]}><boxGeometry args={[1.06 * S, 0.5 * S, 1.06 * S]} /><M c="#3a3426" r={0.7} /></mesh>}
          {watch && sd < 0 && <mesh position={[0, -0.95 * S, 0]}><boxGeometry args={[1.06 * S, 0.16 * S, 1.06 * S]} /><M c={watch} m={0.6} r={0.3} /></mesh>}
        </group>
      ))}
      <group position={[0, 4.6 * S, 0]} rotation={[headTilt + nod - lean * 0.6 + (moving ? Math.sin(walk * 2) * 0.03 : 0), headTurn - twist * 0.8 + glance, 0]}>
        <mesh geometry={headGeo} castShadow><M c={skin} {...plastic} /></mesh>
        {/* face decal */}
        {[-0.2, 0.2].map((x) => (
          <group key={x} position={[x * S + look[0] * 0.05 * S, 0.08 * S + look[1] * 0.04 * S, fz]}>
            <mesh scale={[mood === 'surprised' ? 0.85 : 0.68, Math.max(0.1, eyesOpen) * 1.35, 1]}><circleGeometry args={[0.075 * S, 24]} /><meshBasicMaterial color="#141414" /></mesh>
            {eyesOpen > 0.5 && <mesh position={[0.016 * S, 0.04 * S, 0.001]}><circleGeometry args={[0.016 * S, 10]} /><meshBasicMaterial color="#fff" /></mesh>}
                        <mesh visible={!['calm', 'happy', 'neutral', 'laugh'].includes(mood)} position={[0, 0.2 * S, 0.001]} rotation={[0, 0, (mood === 'angry' ? -0.35 : mood === 'worried' || mood === 'sad' ? 0.3 : mood === 'surprised' ? 0.12 : 0) * (x > 0 ? -1 : 1)]} scale={[1, 1, 1]}><planeGeometry args={[0.17 * S, 0.026 * S]} /><meshBasicMaterial color="#111" /></mesh>
          </group>
        ))}
        {talk || mood === 'scared' || mood === 'surprised'
          ? <mesh position={[0, -0.22 * S, fz]} scale={[mood === 'surprised' ? 0.9 : 1.1, talk ? 0.25 + mouthOpen : 1.2, 1]}><circleGeometry args={[0.075 * S, 20]} /><meshBasicMaterial color="#2a0d0d" /></mesh>
          : mood === 'laugh'
            ? <mesh position={[0, -0.17 * S, fz]} rotation={[0, 0, Math.PI]}><circleGeometry args={[0.15 * S, 24, 0, Math.PI]} /><meshBasicMaterial color="#2a0d0d" /></mesh>
            : <mesh position={[0, -0.2 * S, fz]} rotation={[0, 0, mood === 'happy' || mood === 'calm' ? 0 : Math.PI]} visible={mood !== 'neutral'}><ringGeometry args={[0.125 * S, 0.148 * S, 28, 1, Math.PI * 1.18, Math.PI * 0.64]} /><meshBasicMaterial color="#111" /></mesh>}
        {mood === 'neutral' && <mesh position={[0, -0.22 * S, fz]}><planeGeometry args={[0.22 * S, 0.035 * S]} /><meshBasicMaterial color="#111" /></mesh>}
        {!hat && !soldier && hairStyle !== 'none' && <Hair style={hairStyle} color={hair} />}
        {tf && <>
          {/* balaclava over the lower face and sides, an eye slit left open */}
          <mesh position={[0, -0.32 * S, 0]}><cylinderGeometry args={[hr + 0.012, hr + 0.012, 0.5 * S, 40]} /><M c="#0f1012" r={0.95} /></mesh>
          <mesh position={[0, 0.3 * S, 0]}><cylinderGeometry args={[hr + 0.012, hr + 0.012, 0.22 * S, 40]} /><M c="#0f1012" r={0.95} /></mesh>
          {/* ballistic helmet: shell, ear cups, side rails, rear battery pack */}
          <mesh castShadow position={[0, 0.36 * S, -0.03 * S]} scale={[1.22, 0.85, 1.24]}><sphereGeometry args={[hr, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2]} /><M c="#0f1013" r={0.7} m={0.05} /></mesh>
          <mesh position={[0, 0.36 * S, -0.03 * S]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[hr * 1.22, 0.035 * S, 6, 40]} /><M c="#0c0c0e" /></mesh>
          {[-1, 1].map((sd) => <group key={sd}>
            <mesh position={[sd * hr * 1.16, 0.0, 0]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.26 * S, 0.26 * S, 0.16 * S, 20]} /><M c="#1c1d21" r={0.6} /></mesh>
            <mesh position={[sd * hr * 1.2, 0.42 * S, -0.05 * S]}><boxGeometry args={[0.06 * S, 0.1 * S, 0.9 * S]} /><M c="#2a2b30" m={0.4} /></mesh>
          </group>)}
          <mesh position={[0, 0.5 * S, -0.72 * S]}><boxGeometry args={[0.5 * S, 0.3 * S, 0.18 * S]} /><M c="#1c1d21" /></mesh>
          {/* quad night-vision on the front mount, lenses glowing */}
          <group position={[0, 0.62 * S, 0.66 * S]}>
            <mesh><boxGeometry args={[0.32 * S, 0.18 * S, 0.16 * S]} /><M c="#222" m={0.4} /></mesh>
            {[-0.33, -0.12, 0.12, 0.33].map((x, k) => <group key={k} position={[x * S, 0.12 * S, 0.14 * S]} rotation={[Math.PI / 2 - 0.25, 0, (k < 2 ? -1 : 1) * 0.12]}>
              <mesh><cylinderGeometry args={[0.075 * S, 0.085 * S, 0.34 * S, 14]} /><M c="#1a1b1e" m={0.5} r={0.4} /></mesh>
              <mesh position={[0, 0.176 * S, 0]}><cylinderGeometry args={[0.07 * S, 0.07 * S, 0.012, 14]} /><meshBasicMaterial color="#5ec8ff" toneMapped={false} /></mesh>
            </group>)}
          </group>
          <pointLight position={[0, 0.7 * S, 0.9 * S]} color="#3fa7ff" intensity={0.6} distance={0.8} />
        </>}
        {soldier && !tf && <>
          <mesh castShadow position={[0, 0.42 * S, -0.02 * S]} scale={[1.18, 0.78, 1.2]}><sphereGeometry args={[hr, 24, 14, 0, Math.PI * 2, 0, Math.PI / 2]} /><M c="#ffffff" map={camo} r={0.75} /></mesh>
          <mesh position={[0, 0.42 * S, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[hr * 1.18, 0.03 * S, 6, 32]} /><M c="#3e3f2c" /></mesh>
          <mesh position={[0, 0.66 * S, 0.62 * S]}><boxGeometry args={[0.28 * S, 0.2 * S, 0.12 * S]} /><M c="#1f1f1f" m={0.4} /></mesh>
          {[-1, 1].map((sd) => <mesh key={sd} position={[sd * hr * 1.02, -0.1 * S, 0.05 * S]}><boxGeometry args={[0.04 * S, 0.7 * S, 0.1 * S]} /><M c="#2e2e22" /></mesh>)}
        </>}
        {hat && <><mesh castShadow position={[0, 0.62 * S, 0]}><cylinderGeometry args={[0.66 * S, 0.66 * S, 0.4 * S, 32]} /><M c={hat} r={0.35} /></mesh><mesh position={[0, 0.45 * S, 0.5 * S]}><boxGeometry args={[1.2 * S, 0.06 * S, 0.5 * S]} /><M c={hat} /></mesh></>}
        {visor && <mesh position={[0, 0.08 * S, fz + 0.02]}><boxGeometry args={[1.05 * S, 0.26 * S, 0.06 * S]} /><M c="#ff2b3a" e="#ff1a2e" ei={2.5} /></mesh>}
      </group>
      {rifle && <group position={[0.1 * S, 3.0 * S, 1.2 * S]} rotation={[0.25, 0.5, 0.55]} scale={1.55}>
        <mesh castShadow><boxGeometry args={[0.24 * S, 0.42 * S, 2.4 * S]} /><M c="#1b1c1e" m={0.3} r={0.45} /></mesh>
        <mesh castShadow position={[0, 0.02 * S, 1.75 * S]}><cylinderGeometry args={[0.07 * S, 0.07 * S, 1.2 * S, 10]} rotation={[Math.PI / 2, 0, 0]} /><M c="#111" m={0.6} /></mesh>
        <mesh position={[0, 0.02 * S, 1.75 * S]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.07 * S, 0.07 * S, 1.1 * S, 10]} /><M c="#111" m={0.6} /></mesh>
        <mesh castShadow position={[0, -0.12 * S, -1.55 * S]}><boxGeometry args={[0.22 * S, 0.55 * S, 0.9 * S]} /><M c="#2a2b2d" r={0.6} /></mesh>
        <mesh castShadow position={[0, -0.5 * S, 0.35 * S]} rotation={[0.25, 0, 0]}><boxGeometry args={[0.18 * S, 0.7 * S, 0.3 * S]} /><M c="#24251f" /></mesh>
        <mesh castShadow position={[0, -0.42 * S, -0.35 * S]} rotation={[-0.3, 0, 0]}><boxGeometry args={[0.18 * S, 0.5 * S, 0.22 * S]} /><M c="#1b1c1e" /></mesh>
        <mesh castShadow position={[0, 0.34 * S, 0.1 * S]}><boxGeometry args={[0.16 * S, 0.22 * S, 0.7 * S]} /><M c="#111" m={0.4} /></mesh>
        <mesh position={[0, 0.34 * S, 0.47 * S]}><circleGeometry args={[0.07 * S, 12]} /><M c="#7fb0d8" e="#355" ei={0.4} /></mesh>
        {tf && <>
          <mesh position={[0, 0.02 * S, 1.6 * S]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.12 * S, 0.12 * S, 1.3 * S, 16]} /><meshBasicMaterial color="#29d8ff" toneMapped={false} /></mesh>
          {[1.05, 1.35, 1.65, 1.95].map((z) => <mesh key={z} position={[0, 0.02 * S, z * S]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.135 * S, 0.035 * S, 8, 20]} /><M c="#c5743a" m={0.8} r={0.3} /></mesh>)}
          <mesh position={[0, 0.02 * S, 2.3 * S]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.15 * S, 0.12 * S, 0.25 * S, 12]} /><M c="#1b1c1e" m={0.5} /></mesh>
          <pointLight position={[0, 0.1 * S, 1.7 * S]} color="#2fe6ff" intensity={1.2} distance={1.4} />
        </>}
      </group>}
      </group>
    </group>
  );
};

const Cam = ({pos, look, fov = 40}) => { const {camera} = useThree(); camera.position.set(...pos); camera.fov = fov; camera.near = 0.1; camera.far = 400; camera.updateProjectionMatrix(); camera.lookAt(...look); return null; };
const Light = ({p, c = '#ffcf8a', i = 18, d = 14}) => <pointLight position={p} color={c} intensity={i} distance={d} decay={1.6} />;

const StreetLamp = ({p}) => (
  <group position={p}>
    <mesh castShadow position={[0, 3, 0]}><cylinderGeometry args={[0.09, 0.12, 6, 10]} /><M c="#2a2e36" /></mesh>
    <mesh position={[0.6, 5.9, 0]}><boxGeometry args={[1.3, 0.12, 0.12]} /><M c="#2a2e36" /></mesh>
    <mesh position={[1.15, 5.75, 0]}><boxGeometry args={[0.5, 0.18, 0.4]} /><M c="#fff1c4" e="#ffd27a" ei={3} /></mesh>
    <Light p={[1.15, 5.4, 0]} i={30} d={16} />
  </group>
);

// --- scenes -------------------------------------------------------------------------------------------------
const Street = ({t, tex}) => {
  const sweep = Math.sin(t * 1.3) * 5;
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[80, 120]} /><M c="#2a2c33" r={0.35} m={0.2} /></mesh>
      {[-1, 1].map((s) => <mesh key={s} position={[s * 7, 0.1, -20]} receiveShadow><boxGeometry args={[4, 0.2, 120]} /><M c="#5d6068" /></mesh>)}
      {Array.from({length: 12}, (_, i) => <mesh key={i} position={[0, 0.012, 20 - i * 6]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[0.25, 2.5]} /><meshBasicMaterial color="#d8c15a" /></mesh>)}
      {Array.from({length: 7}, (_, i) => [-1, 1].map((s) => (
        <mesh key={`${i}${s}`} position={[s * (14 + (i % 2) * 2), 9 + (i % 3) * 5, 10 - i * 12]} castShadow>
          <boxGeometry args={[10, 18 + (i % 3) * 10, 10]} /><meshStandardMaterial map={tex.win[(i + (s > 0 ? 3 : 0)) % 4]} emissiveMap={tex.win[(i + (s > 0 ? 3 : 0)) % 4]} emissive="#ffffff" emissiveIntensity={0.9} roughness={0.8} />
        </mesh>
      )))}
      {[ -1, 1].map((s) => [6, -6, -18].map((z) => <StreetLamp key={`${s}${z}`} p={[s * 5.6, 0, z]} />))}
      {/* billboard */}
      <group position={[-9.5, 9, -14]} rotation={[0, 0.6, 0]}>
        <mesh><boxGeometry args={[9.2, 4.6, 0.3]} /><M c="#111" /></mesh>
        <mesh position={[0, 0, 0.16]}><planeGeometry args={[8.8, 4.2]} /><meshStandardMaterial map={tex.bill} emissiveMap={tex.bill} emissive="#ffffff" emissiveIntensity={1.4} /></mesh>
        <Light p={[0, 0, 2]} c="#ff3b4a" i={20} d={12} />
      </group>
      {/* patrol drone with searchlight */}
      <group position={[sweep, 9, -6]}>
        <mesh castShadow><boxGeometry args={[1.6, 0.4, 1.2]} /><M c="#20242c" m={0.6} r={0.3} /></mesh>
        {[[-1, -0.7], [1, -0.7], [-1, 0.7], [1, 0.7]].map(([x, z], k) => <mesh key={k} position={[x, 0.25, z]} rotation={[0, t * 40, 0]}><boxGeometry args={[1.0, 0.03, 0.12]} /><M c="#888" /></mesh>)}
        <mesh position={[0, -0.25, 0.4]}><boxGeometry args={[0.3, 0.12, 0.3]} /><M c="#ff2b3a" e="#ff1a2e" ei={3} /></mesh>
        <mesh position={[0, -4.4, 0]}><coneGeometry args={[2.6, 8.6, 32, 1, true]} /><meshBasicMaterial color="#e9f2ff" transparent opacity={0.09} depthWrite={false} side={THREE.DoubleSide} /></mesh>
        <spotLight position={[0, -0.3, 0]} target-position={[sweep, 0, -6]} angle={0.32} penumbra={0.5} intensity={120} distance={20} color="#e9f2ff" castShadow />
      </group>
      {/* citizens walking, eyes forced wide open */}
      {[[-3.6, 7, 0.5, '#c0392b', '#2e86de'], [3.4, 4, Math.PI - 0.4, '#27ae60', '#e1b12c'], [-4.6, -3, 0.3, '#8e44ad', '#f2c79b'], [4.4, 10, Math.PI - 0.3, '#e67e22', '#9ad0ec'], [1.2, -6, 0, '#2980b9', '#111']].map(([x, z, ry, shirt, hair], i) => {
        const dz = Math.cos(ry) * t * 1.2;
        return <Person key={i} p={[x, 0.2, z + dz]} ry={ry} shirt={shirt} hair={i % 2 ? '#111' : '#7b4a2a'} walk={t * 6 + i} eyes={1} mood="scared" hairStyle={['side', 'spiky', 'bun', 'side', 'spiky'][i]} skin={['#f2c79b', '#c68b59', '#8d5a3b', '#f7d7b5', '#e0ac85'][i]} />;
      })}
    </group>
  );
};

const Bench = ({t, closing, zap}) => {
  const sleeper = zap < 0;
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[60, 60]} /><M c="#3a3f36" r={0.9} /></mesh>
      <mesh position={[0, 0.06, 2]} receiveShadow><boxGeometry args={[60, 0.12, 4]} /><M c="#6b6e74" /></mesh>
      {/* bench */}
      <group position={[0, 0, -0.4]}>
        <mesh castShadow position={[0, 0.95, 0]}><boxGeometry args={[4.4, 0.18, 1.1]} /><M c="#7a4f2b" /></mesh>
        <mesh castShadow position={[0, 1.7, -0.5]}><boxGeometry args={[4.4, 0.9, 0.14]} /><M c="#7a4f2b" /></mesh>
        {[-1.9, 1.9].map((x) => <mesh key={x} castShadow position={[x, 0.45, 0]}><boxGeometry args={[0.16, 0.9, 1.0]} /><M c="#262a30" /></mesh>)}
      </group>
      <StreetLamp p={[-3.6, 0, -1.6]} />
      <spotLight position={[2.5, 7, 5]} target-position={[0.4, 2, 0]} angle={0.5} penumbra={0.6} intensity={140} distance={20} color="#ffd9a0" castShadow />
      {Array.from({length: 6}, (_, i) => <mesh key={i} castShadow position={[-10 + i * 4, 1.6, -7]}><sphereGeometry args={[1.6, 10, 8]} /><M c={i % 2 ? '#1f3d24' : '#26492b'} r={1} /></mesh>)}
      {sleeper && <Person sit mood="worried" p={[0.4, 0.0, -0.15]} shirt="#5a6b7d" pants="#3a3a3a" hair="#222" skin="#d9a37a" eyes={1 - closing} headTilt={closing * 0.35} armL={-1.2} armR={-1.2} />}
      {/* the zap: a burst of cubes where he sat */}
      {zap >= 0 && zap < 1.2 && Array.from({length: 26}, (_, k) => {
        const a = k * 2.399, sp = 1.2 + (k % 5) * 0.5;
        return <mesh key={k} position={[0.4 + Math.cos(a) * sp * zap * 2, 2 + Math.sin(k) * 1.2 + zap * 2.5 - 4 * zap * zap, -0.1 + Math.sin(a) * sp * zap * 2]} scale={Math.max(0, 1 - zap)}>
          <boxGeometry args={[0.26, 0.26, 0.26]} /><M c={k % 3 ? '#5a6b7d' : '#d9a37a'} e="#7fd6ff" ei={1.4 * (1 - zap)} /></mesh>;
      })}
      {zap >= 0 && zap < 0.25 && <pointLight position={[0.4, 2, 0.5]} color="#7fd6ff" intensity={200 * (1 - zap * 4)} distance={14} />}
      {/* officer walks in from the right */}
      <Person p={[interpolate(t, [3.9, 4.6], [6.5, 2.6], clamp), 0.12, 0.9]} ry={-Math.PI / 2 + 0.25} shirt="#16181d" pants="#16181d" skin="#e0b08a" hat="#16181d" visor walk={t < 4.6 ? t * 7 : 0} armR={zap >= 0 ? -1.5 : 0} />
    </group>
  );
};

const Classroom = ({t, tex, drop, look}) => (
  <group>
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[30, 30]} /><M c="#a5774a" r={0.7} /></mesh>
    <mesh position={[0, 5, -7]} receiveShadow><boxGeometry args={[30, 10, 0.3]} /><M c="#d9d2c0" /></mesh>
    <mesh position={[-9, 5, 0]} receiveShadow><boxGeometry args={[0.3, 10, 30]} /><M c="#cfc7b2" /></mesh>
    <mesh position={[0, 4.2, -6.8]}><boxGeometry args={[9, 3.6, 0.1]} /><M c="#24402e" r={0.9} /></mesh>
    <mesh position={[0, 4.2, -6.74]}><planeGeometry args={[8.6, 3.2]} /><meshStandardMaterial map={tex.board} transparent /></mesh>
    {/* clock */}
    <mesh position={[6, 6.8, -6.8]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.6, 0.6, 0.1, 24]} /><M c="#f4f4f4" /></mesh>
    {/* windows with daylight */}
    {[-3, 2].map((z) => <mesh key={z} position={[-8.8, 5, z]}><boxGeometry args={[0.1, 3, 3]} /><M c="#cfe8ff" e="#cfe8ff" ei={1.2} /></mesh>)}
    {/* desks + students */}
    {[[-3.2, 1], [0, 1], [3.2, 1], [-3.2, 4.2], [3.2, 4.2]].map(([x, z], i) => (
      <group key={i}>
        <mesh castShadow position={[x, 1.6, z - 1.1]}><boxGeometry args={[2.2, 0.12, 1.2]} /><M c="#c89b63" /></mesh>
        {[-0.9, 0.9].map((dx) => <mesh key={dx} position={[x + dx, 0.8, z - 1.1]}><boxGeometry args={[0.1, 1.6, 0.1]} /><M c="#333" /></mesh>)}
        <Person sit p={[x, -0.1, z]} ry={Math.PI} hairStyle={['side', 'bun', 'spiky', 'side', 'bun'][i]} shirt={['#e74c3c', '#2ecc71', '#f1c40f', '#9b59b6', '#1abc9c'][i]} hair={i % 2 ? '#111' : '#6b3e1e'} eyes={0.95} />
      </group>
    ))}
    {/* Arjun: front row, middle-right, facing camera side */}
    <mesh castShadow position={[0.2, 1.6, 6.3]}><boxGeometry args={[2.2, 0.12, 1.2]} /><M c="#c89b63" /></mesh>
    <Person sit hairStyle="spiky" mood={drop > 0.5 ? 'calm' : 'worried'} p={[0.2, -0.1, 7.4]} ry={Math.PI} shirt="#2b6cd6" pants="#2f3542" hair="#120c08" skin="#c68b59" eyes={1 - drop} headTilt={-drop * 0.55} armL={-1.3} armR={-1.3} />
    {/* teacher at the board turns round */}
    <Person p={[-2.4, 0, -5.2]} ry={interpolate(look, [0, 1], [Math.PI, 0.25], clamp)} shirt="#7f8c8d" pants="#2c3e50" hair="#9e9e9e" skin="#f2c79b" eyes={1} mood="angry" hairStyle="bun" />
    <directionalLight position={[-12, 9, 2]} intensity={2.2} color="#fff4e0" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-15} shadow-camera-right={15} shadow-camera-top={15} shadow-camera-bottom={-15} />
  </group>
);

export const Blocky = ({audio}) => {
  const f = useCurrentFrame(), t = f / FPS;
  const tex = useMemo(() => ({
    win: [1, 2, 3, 4].map((s) => windowsTex(s * 77)),
    bill: textTex([['STAY AWAKE', 170], ['IT\'S THE LAW', 90]], '#d81b2c', '#ffffff'),
    board: textTex([['x² + 5x = 24', 130], ['x = ?', 110]], null, '#f2f2f2'),
  }), []);
  let scene, cam, night = true;
  if (t < 1.92) { const k = t / 1.92; scene = <Street t={t} tex={tex} />; cam = {pos: [0.6, 2.2 + k * 0.5, 18 - k * 3], look: [-1.5, 4.2, -8], fov: 52}; }
  else if (t < 5.84) {
    const closing = interpolate(t, [2.9, 3.9], [0, 1], clamp), zap = t >= 4.8 ? t - 4.8 : -1;
    scene = <Bench t={t} closing={closing} zap={zap} />;
    cam = t < 4.1 ? {pos: [1.0, 3.0, 6.4 - (t - 1.92) * 0.5], look: [0.4, 2.5, -0.1], fov: 36} : {pos: [-1.6, 2.6, 8.6], look: [1, 2, 0], fov: 44};
  } else {
    night = false;
    const drop = interpolate(t, [7.5, 7.9], [0, 1], clamp), look = interpolate(t, [8.3, 8.8], [0, 1], clamp);
    scene = <Classroom t={t} tex={tex} drop={drop} look={look} />;
    cam = t < 7.4 ? {pos: [0.9 - (t - 5.84) * 0.15, 3.2, 2.6 + (t - 5.84) * 0.3], look: [0.2, 2.5, 7.4], fov: 40} : t < 8.55 ? {pos: [-1.4, 3.0, 4.0], look: [0.2, 2.3, 7.4], fov: 36} : {pos: [-1.0, 3.0, -1.2], look: [-2.4, 2.7, -5.2], fov: 38};
  }
  const shake = t >= 4.8 && t < 5.1 ? (5.1 - t) * 0.6 : 0;
  const cpos = [cam.pos[0] + Math.sin(t * 1.7) * 0.04 + Math.sin(f * 2.1) * shake, cam.pos[1] + Math.cos(t * 1.3) * 0.03 + Math.cos(f * 2.7) * shake, cam.pos[2]];
  const word = [...BLOCKY_WORDS].reverse().find(([, s]) => t >= s);
  const wAge = word ? t - word[1] : 9;
  const flash = t >= 4.8 && t < 5.1 ? (5.1 - t) / 0.3 : 0;
  return (
    <AbsoluteFill style={{background: night ? '#0a0d18' : '#bcd6ee'}}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{antialias: true}}>
        <Cam pos={cpos} look={cam.look} fov={cam.fov} />
        <fog attach="fog" args={[night ? '#0d1222' : '#d8e6f2', night ? 18 : 14, night ? 70 : 40]} />
        <color attach="background" args={[night ? '#0b1020' : '#cfe1f2']} />
        <hemisphereLight args={[night ? '#5a6a9a' : '#ffffff', night ? '#2a2018' : '#8a6a4a', night ? 1.0 : 1.3]} />
        <pointLight position={cpos} intensity={night ? 10 : 6} distance={18} decay={1.4} color={night ? '#c8d6ff' : '#fff3e0'} />
        {night && <directionalLight position={[10, 18, 8]} intensity={0.45} color="#8fa8ff" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-20} shadow-camera-right={20} shadow-camera-top={20} shadow-camera-bottom={-20} />}
        {scene}
      </ThreeCanvas>
      {/* grade: vignette, grain, flash */}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, transparent 45%, rgba(0,0,0,.55) 100%)'}} />
      <svg width={1080} height={1920} style={{position: 'absolute', opacity: 0.16, mixBlendMode: 'overlay'}}>
        <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={f % 23} /></filter>
        <rect width={1080} height={1920} filter="url(#grain)" />
      </svg>
      <AbsoluteFill style={{background: '#bfe9ff', opacity: flash * 0.7}} />
      {word && (
        <div style={{position: 'absolute', top: 1180, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, fontSize: 118, color: '#fff',
          WebkitTextStroke: '14px #000', paintOrder: 'stroke fill', letterSpacing: 1, transform: `scale(${interpolate(wAge, [0, 0.07], [1.18, 1], clamp)})`}}>{word[0]}</div>
      )}
      {audio && <Audio src={staticFile(audio)} />}
    </AbsoluteFill>
  );
};

// ---- daytime city walk test: classic avatar walk cycle, tracking camera, depth of field + bloom --------------
const brickTex = () => {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  g.fillStyle = '#8f8a82'; g.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 32) for (let x = (y / 32) % 2 ? -32 : 0; x < 256; x += 64) { g.fillStyle = `hsl(30,6%,${46 + ((x * 7 + y * 3) % 9)}%)`; g.fillRect(x + 2, y + 2, 60, 28); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(10, 60); t.colorSpace = THREE.SRGBColorSpace; return t;
};
const facadeTex = (hue) => {
  const c = document.createElement('canvas'); c.width = 256; c.height = 512; const g = c.getContext('2d');
  g.fillStyle = `hsl(${hue},18%,72%)`; g.fillRect(0, 0, 256, 512);
  for (let y = 20; y < 500; y += 60) { g.fillStyle = `hsl(${hue},14%,62%)`; g.fillRect(0, y + 44, 256, 6);
    for (let x = 18; x < 250; x += 58) { g.fillStyle = '#3a4a5c'; g.fillRect(x, y, 34, 40); g.fillStyle = 'rgba(255,255,255,.25)'; g.fillRect(x + 2, y + 2, 12, 36); g.fillStyle = '#e8e2d6'; g.fillRect(x - 3, y + 40, 40, 4); } }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
};
const OldLamp = ({p}) => (
  <group position={p}>
    <mesh castShadow position={[0, 2.4, 0]}><cylinderGeometry args={[0.07, 0.11, 4.8, 12]} /><M c="#1d1f22" r={0.4} m={0.5} /></mesh>
    <mesh position={[0, 4.95, 0]}><cylinderGeometry args={[0.22, 0.14, 0.5, 6]} /><M c="#f3e6c0" e="#ffdca0" ei={1.2} /></mesh>
    <mesh position={[0, 5.25, 0]}><coneGeometry args={[0.3, 0.25, 6]} /><M c="#1d1f22" /></mesh>
  </group>
);

// Car: rounded body and cabin, tinted glass all round, wheels with hubcaps, bumpers, mirrors, lights and a plate.
const carBody = new RoundedBoxGeometry(2.0, 0.8, 4.4, 4, 0.22), carCab = new RoundedBoxGeometry(1.76, 0.7, 2.3, 4, 0.2);
const Car = ({p, ry = 0, color}) => (
  <group position={p} rotation={[0, ry, 0]}>
    <mesh geometry={carBody} castShadow receiveShadow position={[0, 0.72, 0]}><M c={color} r={0.25} m={0.35} /></mesh>
    <mesh geometry={carCab} castShadow position={[0, 1.42, -0.2]}><M c={color} r={0.25} m={0.35} /></mesh>
    {[[0, 1.45, 0.93, 1.6, 0.55, 0.04, -0.5], [0, 1.45, -1.33, 1.6, 0.5, 0.04, 0.45]].map(([x, y, z, w, h, d, rx], k) => <mesh key={`g${k}`} position={[x, y, z]} rotation={[rx, 0, 0]}><boxGeometry args={[w, h, d]} /><M c="#1b2530" r={0.05} m={0.7} /></mesh>)}
    {[-1, 1].map((sd) => <mesh key={`sw${sd}`} position={[sd * 0.885, 1.46, -0.2]}><boxGeometry args={[0.02, 0.46, 1.95]} /><M c="#1b2530" r={0.05} m={0.7} /></mesh>)}
    {[-1, 1].map((sd) => <mesh key={`p${sd}`} position={[sd * 0.885, 1.46, -0.15]}><boxGeometry args={[0.03, 0.5, 0.08]} /><M c={color} r={0.25} m={0.35} /></mesh>)}
    {[[-0.92, 1.4], [0.92, 1.4], [-0.92, -1.4], [0.92, -1.4]].map(([x, z], k) => <group key={k} position={[x, 0.38, z]} rotation={[0, 0, Math.PI / 2]}>
      <mesh castShadow><cylinderGeometry args={[0.38, 0.38, 0.3, 20]} /><M c="#18181a" r={0.9} /></mesh>
      <mesh position={[0, Math.sign(x) * 0.155, 0]}><cylinderGeometry args={[0.22, 0.22, 0.02, 16]} /><M c="#c9ccd1" m={0.8} r={0.3} /></mesh>
    </group>)}
    {[2.22, -2.22].map((z) => <mesh key={`bm${z}`} position={[0, 0.48, z]}><boxGeometry args={[2.04, 0.2, 0.12]} /><M c="#2a2b2e" r={0.6} /></mesh>)}
    {[-1, 1].map((sd) => <mesh key={`mr${sd}`} position={[sd * 1.0, 1.25, 0.85]}><boxGeometry args={[0.18, 0.12, 0.08]} /><M c={color} r={0.25} m={0.35} /></mesh>)}
    {[-0.65, 0.65].map((x) => <mesh key={x} position={[x, 0.85, 2.21]}><boxGeometry args={[0.4, 0.18, 0.04]} /><M c="#fff7d6" e="#fff1c0" ei={0.6} /></mesh>)}
    {[-0.7, 0.7].map((x) => <mesh key={`r${x}`} position={[x, 0.85, -2.21]}><boxGeometry args={[0.4, 0.15, 0.04]} /><M c="#c0141c" e="#c0141c" ei={0.6} /></mesh>)}
    <mesh position={[0, 0.55, -2.29]}><boxGeometry args={[0.5, 0.15, 0.02]} /><M c="#f4f1e6" /></mesh>
  </group>
);
// Tree: a trunk that splits into branches and a full canopy of soft leaf clusters in three greens, in a stone planter.
const leafGeo = new THREE.IcosahedronGeometry(1, 2);
const Tree = ({p}) => {
  const k0 = Math.abs(Math.round(p[0] * 7 + p[2] * 3));
  return (
    <group position={p} rotation={[0, k0 * 0.7, 0]}>
      <mesh castShadow receiveShadow position={[0, 0.22, 0]}><cylinderGeometry args={[0.62, 0.66, 0.44, 16]} /><M c="#8d8478" r={0.9} /></mesh>
      <mesh position={[0, 0.45, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[0.58, 16]} /><M c="#4a3424" r={1} /></mesh>
      <mesh castShadow position={[0, 1.6, 0]}><cylinderGeometry args={[0.1, 0.17, 2.4, 10]} /><M c="#5b3d22" r={0.9} /></mesh>
      {[[0.5, 0.6], [-0.5, -0.5], [0.1, 0.9]].map(([rz, rx], k) => <mesh key={`br${k}`} castShadow position={[rz * 0.5, 2.9, rx * 0.4]} rotation={[rx, 0, -rz]}><cylinderGeometry args={[0.05, 0.08, 1.2, 7]} /><M c="#5b3d22" r={0.9} /></mesh>)}
      {[[0, 3.9, 0, 1.15], [0.75, 3.5, 0.3, 0.85], [-0.7, 3.55, -0.25, 0.85], [0.3, 3.4, -0.7, 0.8], [-0.3, 3.45, 0.7, 0.8], [0.2, 4.55, 0.1, 0.75], [-0.45, 4.3, -0.35, 0.7], [0.55, 4.25, -0.2, 0.65]].map(([x, y, z, r], k) => <mesh key={k} geometry={leafGeo} castShadow position={[x, y, z]} scale={[r, r * 0.85, r]}><M c={['#4f8a3c', '#6aa84f', '#3f7432'][(k + k0) % 3]} r={0.8} /></mesh>)}
    </group>
  );
};
const Bench2 = ({p}) => (
  <group position={p} rotation={[0, -Math.PI / 2, 0]}>
    <mesh castShadow position={[0, 0.55, 0]}><boxGeometry args={[2.2, 0.1, 0.6]} /><M c="#6b4a2b" /></mesh>
    <mesh castShadow position={[0, 0.95, -0.28]}><boxGeometry args={[2.2, 0.5, 0.08]} /><M c="#6b4a2b" /></mesh>
    {[-0.95, 0.95].map((x) => <mesh key={x} position={[x, 0.28, 0]}><boxGeometry args={[0.1, 0.56, 0.55]} /><M c="#222" /></mesh>)}
  </group>
);
const Bin = ({p}) => <group position={p}><mesh castShadow position={[0, 0.5, 0]}><cylinderGeometry args={[0.32, 0.28, 1.0, 12]} /><M c="#2d4a3a" /></mesh><mesh position={[0, 1.02, 0]}><cylinderGeometry args={[0.34, 0.34, 0.06, 12]} /><M c="#1d2a22" /></mesh></group>;
const Hydrant = ({p}) => <group position={p}><mesh castShadow position={[0, 0.35, 0]}><cylinderGeometry args={[0.16, 0.18, 0.7, 10]} /><M c="#c0392b" r={0.4} /></mesh><mesh position={[0, 0.74, 0]}><sphereGeometry args={[0.16, 10, 8]} /><M c="#c0392b" /></mesh><mesh position={[0, 0.45, 0]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.07, 0.07, 0.5, 8]} /><M c="#a93226" /></mesh></group>;
const TrafficLight = ({p, t}) => (
  <group position={p}>
    <mesh castShadow position={[0, 2.2, 0]}><cylinderGeometry args={[0.08, 0.1, 4.4, 8]} /><M c="#2b2f33" /></mesh>
    <mesh position={[-0.6, 4.3, 0]}><boxGeometry args={[1.3, 0.1, 0.1]} /><M c="#2b2f33" /></mesh>
    <mesh position={[-1.2, 3.8, 0]}><boxGeometry args={[0.4, 1.1, 0.35]} /><M c="#1a1c1f" /></mesh>
    {['#ff3b30', '#ffcc00', '#34c759'].map((c, k) => <mesh key={c} position={[-1.2, 4.15 - k * 0.34, 0.18]}><circleGeometry args={[0.12, 16]} /><meshStandardMaterial color={c} emissive={c} emissiveIntensity={k === 2 ? 2 : 0.1} /></mesh>)}
  </group>
);
export const FLY_SECONDS = 7;
// Cape: a chain of thin panels from the shoulders, each swings a bit more, so it ripples in the wind.
const Cape = ({color, time, speed = 1, len = 7}) => (
  <group position={[0, 3.95 * S, -0.55 * S]}>
    {(() => { let el = null; for (let i = len - 1; i >= 0; i--) { const w = 2.1 + i * 0.12; el = (
      <group position={[0, i === 0 ? 0 : -0.62 * S, 0]} rotation={[(i === 0 ? 0.12 : -0.015) * speed + Math.sin(time * 11 * speed - i * 0.9) * 0.1 * speed, 0, 0]}>
        <mesh castShadow position={[0, -0.31 * S, 0]}><boxGeometry args={[w * S, 0.64 * S, 0.06 * S]} /><M c={color} r={0.45} /></mesh>
        {el}
      </group>); } return el; })()}
  </group>
);
// Original hero: navy suit, silver gloves/boots, glowing emblem, red cape.
const Hero = ({p, rot = [0, 0, 0], time, fly = 1, scale = 0.62}) => (
  <group position={p} rotation={rot} scale={scale}>
    <group position={[0, -2.6 * S, 0]}>
      {[-1, 1].map((sd) => <group key={sd} position={[sd * 0.5 * S, 2 * S, 0]} rotation={[fly * (sd < 0 ? 0.18 : -0.05), 0, 0]}><mesh geometry={limbGeo} castShadow position={[0, -S, 0]}><M c="#1b2a55" r={0.35} /></mesh><mesh castShadow position={[0, -1.6 * S, 0]}><boxGeometry args={[1.06 * S, 0.8 * S, 1.06 * S]} /><M c="#c9ced6" m={0.6} r={0.3} /></mesh></group>)}
      <mesh geometry={torsoGeo} castShadow position={[0, 3 * S, 0]}><M c="#1b2a55" r={0.35} /></mesh>
      <mesh position={[0, 2.12 * S, 0]}><boxGeometry args={[2.04 * S, 0.22 * S, 1.04 * S]} /><M c="#c9ced6" m={0.6} r={0.3} /></mesh>
      <mesh position={[0, 3.2 * S, 0.51 * S]} rotation={[0, 0, Math.PI / 4]}><boxGeometry args={[0.6 * S, 0.6 * S, 0.04 * S]} /><meshBasicMaterial color="#9fe8ff" toneMapped={false} /></mesh>
      <mesh position={[0, 3.2 * S, 0.5 * S]} rotation={[0, 0, Math.PI / 4]}><boxGeometry args={[0.8 * S, 0.8 * S, 0.03 * S]} /><M c="#c9ced6" m={0.6} r={0.3} /></mesh>
      <pointLight position={[0, 3.2 * S, 0.9 * S]} color="#7fdcff" intensity={1.5} distance={1.5} />
      {/* right fist forward (up when flying), left arm along the side */}
      <group position={[1.5 * S, 3.5 * S, 0]} rotation={[-Math.PI * 0.95 * fly, 0, -0.05]}><mesh castShadow rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.51 * S, 0.51 * S, 1.02 * S, 24]} /><M c="#1b2a55" r={0.35} /></mesh><mesh castShadow position={[0, -0.75 * S, 0]}><boxGeometry args={[1 * S, 1.5 * S, 1 * S]} /><M c="#1b2a55" r={0.35} /></mesh><mesh position={[0, -1.3 * S, 0]}><boxGeometry args={[1.06 * S, 0.5 * S, 1.06 * S]} /><M c="#c9ced6" m={0.6} r={0.3} /></mesh></group>
      <group position={[-1.5 * S, 3.5 * S, 0]} rotation={[0.15 * fly, 0, 0.12]}><mesh castShadow rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.51 * S, 0.51 * S, 1.02 * S, 24]} /><M c="#1b2a55" r={0.35} /></mesh><mesh castShadow position={[0, -0.75 * S, 0]}><boxGeometry args={[1 * S, 1.5 * S, 1 * S]} /><M c="#1b2a55" r={0.35} /></mesh><mesh position={[0, -1.3 * S, 0]}><boxGeometry args={[1.06 * S, 0.5 * S, 1.06 * S]} /><M c="#c9ced6" m={0.6} r={0.3} /></mesh></group>
      <group position={[0, 4.6 * S, 0]} rotation={[-0.5 * fly, 0, 0]}>
        <mesh geometry={headGeo} castShadow><M c="#f2c79b" r={0.38} /></mesh>
        <mesh position={[0, 0.1 * S, 0.62 * S + 0.006]}><boxGeometry args={[1.0 * S, 0.24 * S, 0.02]} /><M c="#1b2a55" /></mesh>
        {[-0.2, 0.2].map((x) => <mesh key={x} position={[x * S, 0.1 * S, 0.62 * S + 0.02]}><boxGeometry args={[0.14 * S, 0.08 * S, 0.01]} /><meshBasicMaterial color="#fff" /></mesh>)}
        <mesh position={[0, -0.2 * S, 0.62 * S + 0.006]}><ringGeometry args={[0.1 * S, 0.13 * S, 20, 1, Math.PI * 1.2, Math.PI * 0.6]} /><meshBasicMaterial color="#111" /></mesh>
        {Array.from({length: 7}, (_, k) => <mesh key={k} castShadow position={[((k % 4) - 1.5) * 0.3 * S, 0.62 * S, (Math.floor(k / 4) - 0.3) * 0.4 * S]} rotation={[-0.6 - Math.floor(k / 4) * 0.4, 0, -((k % 4) - 1.5) * 0.3]}><coneGeometry args={[0.22 * S, 0.8 * S, 5]} /><M c="#1a1a1a" r={0.6} /></mesh>)}
        <mesh castShadow position={[0, 0.5 * S, -0.05 * S]} scale={[1.08, 0.42, 1.08]}><sphereGeometry args={[0.62 * S, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2]} /><M c="#1a1a1a" r={0.6} /></mesh>
      </group>
      <Cape color="#c62828" time={time} speed={0.6 + fly * 0.8} />
    </group>
  </group>
);
export const BlockyFly = () => {
  const f = useCurrentFrame(), t = f / FPS;
  const street = useMemo(() => { const m = streetKit(); m.material = new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.8}); m.castShadow = m.receiveShadow = true; return m; }, []);
  // shot 1 (0-2.6): from the street, he rockets up past the camera; shot 2 (2.6-7): chase alongside, high over the city
  let heroP, rot, cam, fly;
  if (t < 2.6) {
    const k = Math.max(0, t - 0.6);
    heroP = [0.3, 0.9 + k * k * 4, -6 + k * 2]; fly = interpolate(t, [0.4, 1.0], [0, 1], clamp);
    rot = [-fly * 0.25, 0, 0];
    cam = {pos: [1.6, 1.1, 2.5], look: [0.3, 1.6 + k * 4.5, -6], fov: 50};
  } else {
    const k = t - 2.6, z = -10 - k * 14;
    heroP = [0, 16 + Math.sin(k * 1.5) * 0.25, z]; fly = 1; rot = [-Math.PI / 2 + 0.12, Math.PI, Math.sin(k * 1.2) * 0.1];
    cam = {pos: [4.4 - k * 0.3, 17.2, z - 4.2 + k * 0.25], look: [0, 16.0, z - 0.2], fov: 46};
  }
  return (
    <AbsoluteFill style={{background: '#8fc2f0'}}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{antialias: true}}>
        <Cam pos={[cam.pos[0] + Math.sin(t * 13) * (t > 2.6 ? 0.015 : 0), cam.pos[1], cam.pos[2]]} look={cam.look} fov={cam.fov} />
        <color attach="background" args={['#8fc2f0']} />
        <fog attach="fog" args={['#c4dcf2', 30, 140]} />
        <hemisphereLight args={['#e6f2ff', '#7a6a55', 1.1]} />
        <directionalLight position={[12, 30, 10]} intensity={3} color="#fff3dc" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-30} shadow-camera-right={30} shadow-camera-top={40} shadow-camera-bottom={-40} />
        <primitive object={street} />
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.06, 0]}><planeGeometry args={[600, 600]} /><M c="#4a4d52" /></mesh>
        {Array.from({length: 40}, (_, i) => { const x = ((i * 37) % 9 - 4) * 26, z = -40 - Math.floor(i / 9) * 30 - (i % 3) * 8, h = 18 + ((i * 13) % 5) * 9; return Math.abs(x) < 14 ? null : <mesh key={i} position={[x, h / 2, z]} castShadow><boxGeometry args={[16, h, 16]} /><M c={['#b9b2a6', '#9aa7b4', '#c7bba8', '#8e98a3'][i % 4]} r={0.8} /></mesh>; })}
        {Array.from({length: 14}, (_, i) => <mesh key={`c${i}`} position={[((i * 23) % 11 - 5) * 7, 22 + (i % 3) * 4, -20 - i * 9]} scale={[3 + (i % 3), 1.1, 2.2]}><sphereGeometry args={[1.6, 10, 8]} /><meshStandardMaterial color="#ffffff" transparent opacity={0.85} roughness={1} /></mesh>)}
        {t > 2.6 && Array.from({length: 26}, (_, i) => { const zz = heroP[2] + 4 - (((t * 30 + i * 3.1) % 16)); return <mesh key={`w${i}`} position={[((i * 7) % 9 - 4) * 0.8, 15 + ((i * 5) % 7) * 0.35, zz]}><boxGeometry args={[0.02, 0.02, 1.6]} /><meshBasicMaterial color="#ffffff" transparent opacity={0.55} /></mesh>; })}
        <Hero p={heroP} rot={rot} time={t} fly={fly} />
      </ThreeCanvas>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 42%, transparent 50%, rgba(0,0,0,.4) 100%)'}} />
      <div style={{position: 'absolute', top: 1180, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, fontSize: 118, color: '#fff', WebkitTextStroke: '14px #000', paintOrder: 'stroke fill'}}>{t < 2.6 ? 'HE' : t < 4.8 ? 'FLEW' : 'AWAY'}</div>
    </AbsoluteFill>
  );
};
export const TF_SECONDS = 6;
const Tank = ({p, ry = 0}) => (
  <group position={p} rotation={[0, ry, 0]}>
    <mesh castShadow position={[0, 0.9, 0]}><boxGeometry args={[3.4, 1.0, 6.4]} /><M c="#4b5238" r={0.8} /></mesh>
    {[-1, 1].map((sd) => <group key={sd}><mesh castShadow position={[sd * 1.85, 0.6, 0]}><boxGeometry args={[0.8, 1.2, 6.8]} /><M c="#1e1f1a" /></mesh>
      {Array.from({length: 6}, (_, k) => <mesh key={k} position={[sd * 1.86, 0.55, -2.6 + k * 1.04]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.45, 0.45, 0.84, 14]} /><M c="#2e3026" /></mesh>)}</group>)}
    <mesh castShadow position={[0, 1.75, -0.3]}><boxGeometry args={[2.4, 0.8, 2.8]} /><M c="#525a3e" r={0.8} /></mesh>
    <mesh castShadow position={[0, 1.8, 2.4]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.13, 0.15, 4, 10]} /><M c="#3a4030" /></mesh>
  </group>
);
export const BlockyTaskForce = () => {
  const f = useCurrentFrame(), t = f / FPS, K = 0.62;
  const street = useMemo(() => { const m = streetKit(); m.material = new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.8}); m.castShadow = m.receiveShadow = true; return m; }, []);
  const hz = -5 + t * 1.1, walk = (t * 1.1) * 2 * Math.PI / 1.5;
  const close = t >= 3.2;
  const cam = close ? {pos: [1.3, 1.5, hz + 3.6 - (t - 3.2) * 0.25], look: [0.05, 1.35, hz], fov: 38} : {pos: [2.0, 0.55, hz + 8.5 - t * 0.5], look: [0.3, 1.5, hz - 3], fov: 42};
  const squad = [[0, 0, 1], [-1.1, -1.2, 2], [1.15, -1.0, 3], [-0.3, -2.6, 4], [1.6, -2.8, 5]];
  return (
    <AbsoluteFill style={{background: '#3a2a1c'}}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{antialias: true}}>
        <Cam pos={[cam.pos[0] + Math.sin(t * 1.3) * 0.02, cam.pos[1] + Math.sin(t * 2) * 0.01, cam.pos[2]]} look={cam.look} fov={cam.fov} />
        <color attach="background" args={['#a0643a']} />
        <fog attach="fog" args={['#8a5a36', 8, 46]} />
        <hemisphereLight args={['#ffb070', '#2a1c12', 0.7]} />
        <directionalLight position={[-6, 8, -20]} intensity={2.2} color="#ff9a4a" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-15} shadow-camera-right={15} shadow-camera-top={20} shadow-camera-bottom={-20} />
        <directionalLight position={[6, 6, 10]} intensity={0.5} color="#7aa0ff" />
        <primitive object={street} />
        <Tank p={[-2.4, 0, hz - 5]} ry={0.05} />
        {Array.from({length: 22}, (_, i) => { const a = i * 2.4, k = (t * 0.5 + i * 0.29) % 5; return <mesh key={i} position={[2 + Math.cos(a) * 4, 1 + k * 2, -26 + Math.sin(a) * 4]} scale={1 + k * 0.6}><sphereGeometry args={[1, 8, 6]} /><meshStandardMaterial color="#3a2e26" transparent opacity={0.3} depthWrite={false} /></mesh>; })}
        {Array.from({length: 10}, (_, i) => <mesh key={`e${i}`} position={[(i * 1.7) % 6 - 3, ((t * 1.5 + i * 0.4) % 4), -10 - (i % 4) * 3]}><sphereGeometry args={[0.04, 6, 4]} /><meshBasicMaterial color="#ffb347" toneMapped={false} /></mesh>)}
        {squad.map(([x, z, sd]) => <Person key={sd} scale={K} p={[x, 0, hz + z]} soldier tf rifle skin="#e0ac85" walk={walk + sd * 0.9} time={t} seed={sd} armR={-0.9} armL={-1.25} mood={sd === 1 && close ? 'angry' : 'calm'} />)}
      </ThreeCanvas>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 42%, transparent 45%, rgba(0,0,0,.6) 100%)'}} />
      <svg width={1080} height={1920} style={{position: 'absolute', opacity: 0.14, mixBlendMode: 'overlay'}}><filter id="g3"><feTurbulence type="fractalNoise" baseFrequency="0.9" seed={f % 17} /></filter><rect width={1080} height={1920} filter="url(#g3)" /></svg>
      <div style={{position: 'absolute', top: 1180, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, fontSize: 118, color: '#fff', WebkitTextStroke: '14px #000', paintOrder: 'stroke fill'}}>{t < 1.6 ? 'TASK' : t < 3.2 ? 'FORCE' : 'ANTI-HERO'}</div>
    </AbsoluteFill>
  );
};
export const SOLDIER_SECONDS = 6;
export const BlockySoldier = () => {
  const f = useCurrentFrame(), t = f / FPS, K = 0.62;
  const street = useMemo(() => { const m = streetKit(); m.material = new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.8}); m.castShadow = m.receiveShadow = true; return m; }, []);
  const hz = -6 + t * 1.2, walk = (t * 1.2) * 2 * Math.PI / 1.5;
  const close = t >= 3.4;
  const cam = close ? {pos: [2.2, 1.45, hz + 3.4], look: [0.2, 1.3, hz], fov: 36} : {pos: [2.4, 0.9, hz + 7.5 - t * 0.4], look: [0, 1.4, hz - 2], fov: 40};
  return (
    <AbsoluteFill style={{background: '#c8b48e'}}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{antialias: true}}>
        <Cam pos={[cam.pos[0] + Math.sin(t * 1.3) * 0.02, cam.pos[1], cam.pos[2]]} look={cam.look} fov={cam.fov} />
        <color attach="background" args={['#d9c7a2']} />
        <fog attach="fog" args={['#cbb894', 12, 60]} />
        <hemisphereLight args={['#fff0d6', '#6a5a40', 1.0]} />
        <directionalLight position={[10, 14, 6]} intensity={3.0} color="#ffd9a8" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-15} shadow-camera-right={15} shadow-camera-top={20} shadow-camera-bottom={-20} />
        <primitive object={street} />
        {[[-1.8, -4, 0.3, '#5b6b3a'], [2.4, -14, -0.2, '#5b6b3a']].map(([x, z, r, c], i) => <Car key={i} p={[x, 0, z]} ry={r} color={c} />)}
        {Array.from({length: 7}, (_, i) => <mesh key={i} castShadow position={[-2.8 + (i % 4) * 0.62, 0.22 + Math.floor(i / 4) * 0.4, -9]}><boxGeometry args={[0.6, 0.38, 0.42]} /><M c="#b9a476" r={1} /></mesh>)}
        {Array.from({length: 18}, (_, i) => { const a = i * 2.4; return <mesh key={`sm${i}`} position={[-8 + Math.cos(a) * 3, 2 + ((t * 0.6 + i * 0.37) % 6), -30 + Math.sin(a) * 3]} scale={1 + ((t * 0.6 + i * 0.37) % 6) * 0.5}><sphereGeometry args={[0.8, 8, 6]} /><meshStandardMaterial color="#5a5550" transparent opacity={0.35} depthWrite={false} /></mesh>; })}
        <Person scale={K} p={[0, 0, hz]} soldier rifle skin="#e0ac85" walk={walk} time={t} seed={5} armR={-0.9} armL={-1.25} mood={close ? 'angry' : 'calm'} look={close ? [0.5, 0] : [0, 0]} />
        <Person scale={K} p={[1.0, 0, hz - 1.3]} soldier rifle skin="#8d5a3b" walk={walk + 2.4} time={t} seed={6} armR={-0.9} armL={-1.25} mood="worried" />
      </ThreeCanvas>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 42%, transparent 50%, rgba(0,0,0,.45) 100%)'}} />
      <div style={{position: 'absolute', top: 1180, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, fontSize: 118, color: '#fff', WebkitTextStroke: '14px #000', paintOrder: 'stroke fill'}}>{t < 3.4 ? 'SOLDIERS' : 'WAR'}</div>
    </AbsoluteFill>
  );
};
export const WALK_SECONDS = 7;
export const BlockyWalk = () => {
  const f = useCurrentFrame(), t = f / FPS;
  const street = useMemo(() => { const m = streetKit(); m.material = new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.8}); m.castShadow = m.receiveShadow = true; return m; }, []);
  const z = 8 - t * 2.2; // hero walks toward -z? no: toward camera (+z)
  const hz = -8 + t * 1.5, K = 0.62, stride = (d) => d * 2 * Math.PI / 1.5; // phase from distance, so feet do not slide // K: people at real-world scale next to the shops (about 1.8 m)
  const shot2 = t >= 3.6;
  const cam = t >= 4.6 ? {pos: [6.3, 1.6, hz + 3.6 - (t - 4.6) * 0.25], look: [6.3, 1.45, hz - 0.2], fov: 38} : shot2 ? {pos: [3.0, 1.05, hz + 3.2], look: [6.3, 1.4, hz - 0.6], fov: 42} : {pos: [5.2, 1.25, hz + 7.5 - t * 0.3], look: [6.3, 1.9, hz - 4], fov: 40};
  return (
    <AbsoluteFill style={{background: '#a9cdf0'}}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{antialias: true}}>
        <Cam pos={[cam.pos[0] + Math.sin(t * 1.3) * 0.02, cam.pos[1] + Math.sin(t * 9.5) * 0.01, cam.pos[2]]} look={cam.look} fov={cam.fov} />
        <color attach="background" args={['#a9cdf0']} />
        <fog attach="fog" args={['#cfe0ef', 25, 90]} />
        <hemisphereLight args={['#dcecff', '#8a7a62', 1.1]} />
        <directionalLight position={[-12, 18, 10]} intensity={3.2} color="#fff1d8" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-20} shadow-camera-right={20} shadow-camera-top={30} shadow-camera-bottom={-30} shadow-bias={-0.0003} />
        <primitive object={street} />
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.06, 0]}><planeGeometry args={[400, 400]} /><M c="#4a4d52" /></mesh>
        {/* parked and passing cars */}
        {[[2.1, -6, 0, '#c0392b'], [2.1, 14, 0, '#2c3e50'], [-2.1, 4 - t * 6, Math.PI, '#f1c40f'], [2.1, -22, 0, '#ecf0f1'], [-2.1, 30 - t * 6, Math.PI, '#2980b9']].map(([x, z, r, c], i) => <Car key={i} p={[x, 0, z]} ry={r} color={c} />)}
        {/* trees in planters, benches, bins, hydrants along the right sidewalk */}
        {[-26, -12, 10, 30].map((zz) => <Tree key={zz} p={[4.75, 0.16, zz]} />)}
        {[0, 24].map((zz) => <Bench2 key={zz} p={[7.0, 0.16, zz]} />)}
        {[-12, 12].map((zz) => <Bin key={zz} p={[4.7, 0.16, zz]} />)}
        {[-3, 21].map((zz) => <Hydrant key={zz} p={[4.6, 0.16, zz]} />)}
        <TrafficLight p={[4.5, 0.16, 26]} t={t} />
        {Array.from({length: 5}, (_, i) => <mesh key={`b${i}`} position={[-60 + i * 30, 30 + (i % 2) * 15, -140]}><boxGeometry args={[22, 60 + (i % 3) * 30, 20]} /><M c="#9fb3c8" r={1} /></mesh>)}
        {/* hero walks toward camera, a friend beside him */}
        <Person scale={K} p={[5.9, 0.16, hz]} ry={0} shirt="#d63a2f" print="#1b1b1b" pants="#1f2a44" skin="#f5cd8a" hair="#1b120c" hairStyle="side" walk={stride(t * 1.5) + 0.01} time={t} seed={1} mood={t < 1.6 ? 'calm' : t < 3.2 ? 'laugh' : t < 4.6 ? 'happy' : 'surprised'} look={t < 3.2 ? [0.8, 0] : t < 4.6 ? [0, 0] : [0, 0.6]} headTurn={t < 3.2 ? 0.35 : 0} backpack="#2d6a4f" watch="#d4d4d4" />
        <Person scale={K} p={[6.75, 0.16, hz - 0.4]} ry={0} shirt="#f2f2f2" jacket="#26303e" pants="#3d4a5c" skin="#c68b59" hair="#e8c35a" hairStyle="spiky" walk={stride(t * 1.5) + 2.2} time={t} seed={2} talk={t < 3.0 ? 1 : 0} look={t < 3.0 ? [-0.8, 0] : [0, 0.6]} headTurn={t < 3.0 ? -0.35 : 0} mood="happy" />
        {/* passers-by */}
        <Person scale={K} p={[-5.8, 0.16, 6 - t * 2]} ry={Math.PI} shirt="#2e7d32" jacket="#8d6e63" walk={stride(t * 2)} time={t} seed={3} hairStyle="bun" mood="calm" />
        <Person scale={K} p={[6.4, 0.16, -16 + t * 1.6]} ry={0} shirt="#f2f2f2" print="#e74c3c" pants="#c8b28a" walk={stride(t * 1.6)} time={t} seed={4} hair="#7a4a2a" mood="calm" />
      </ThreeCanvas>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 42%, transparent 50%, rgba(0,0,0,.45) 100%)'}} />
      <svg width={1080} height={1920} style={{position: 'absolute', opacity: 0.1, mixBlendMode: 'overlay'}}><filter id="g2"><feTurbulence type="fractalNoise" baseFrequency="0.9" seed={f % 17} /></filter><rect width={1080} height={1920} filter="url(#g2)" /></svg>
      <div style={{position: 'absolute', top: 1180, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, fontSize: 118, color: '#fff', WebkitTextStroke: '14px #000', paintOrder: 'stroke fill'}}>{['MONTHS', 'LATER', 'EVERY', 'STREET'][Math.min(3, Math.floor(t / 1.75))]}</div>
    </AbsoluteFill>
  );
};

export {Person, Cape, Hero, Cam, M, S, Car, Tree, Bench2, Bin, Hydrant, TrafficLight, Tank, OldLamp, textTex, limbGeo, torsoGeo, headGeo};

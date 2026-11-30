// Blocky-toy story reel (Rinsly-style look, our own characters): cinematic 3D scenes with blocky people,
// one big white word at a time, film grain. Test episode: "In this world, sleep is illegal."
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame} from 'remotion';
import '@fontsource/montserrat/900.css';

const FPS = 30, clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'};
export const BLOCKY_WORDS = [["IN", 0.0], ["THIS", 0.24], ["WORLD", 0.48], ["SLEEP", 0.72], ["IS", 1.04], ["ILLEGAL", 1.12], ["IF", 1.92], ["THEY", 2.16], ["CATCH", 2.32], ["YOU", 2.56], ["WITH", 2.72], ["YOUR", 2.88], ["EYES", 3.04], ["CLOSED", 3.28], ["FOR", 3.6], ["MORE", 3.76], ["THAN", 3.92], ["TEN", 4.12], ["SECONDS", 4.32], ["YOU", 4.8], ["DISAPPEAR", 4.96], ["MY", 5.84], ["NAME", 6.08], ["IS", 6.24], ["ARJUN", 6.32], ["AND", 6.96], ["LAST", 7.12], ["NIGHT", 7.2], ["I", 7.36], ["FELL", 7.52], ["ASLEEP", 7.68], ["IN", 7.92], ["MATH", 8.08], ["CLASS", 8.4]];
export const BLOCKY_SECONDS = 10;

// Classic blocky-avatar proportions (2-stud torso, 1-stud limbs, small rounded-cylinder head), smooth plastic.
const S = 0.55; // one stud
const torsoGeo = new RoundedBoxGeometry(2 * S, 2 * S, 1 * S, 2, 0.025);
const limbGeo = new RoundedBoxGeometry(1 * S, 2 * S, 1 * S, 2, 0.025);
const headGeo = (() => { // a cylinder with rounded top and bottom edges
  const r = 0.62 * S, h = 0.6 * S, b = 0.14 * S, pts = [new THREE.Vector2(0, -h)];
  for (let i = 0; i <= 6; i++) { const a = -Math.PI / 2 + (i / 6) * Math.PI / 2; pts.push(new THREE.Vector2(r - b + Math.cos(a) * b, -h + b + Math.sin(a) * b)); }
  for (let i = 0; i <= 6; i++) { const a = (i / 6) * Math.PI / 2; pts.push(new THREE.Vector2(r - b + Math.cos(a) * b, h - b + Math.sin(a) * b)); }
  pts.push(new THREE.Vector2(0, h));
  return new THREE.LatheGeometry(pts, 48);
})();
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
// A blocky avatar. eyes: 0 closed .. 1 open. hairStyle: 'spiky' | 'side' | 'bun' | 'none'.
const Person = ({p = [0, 0, 0], ry = 0, skin = '#f5cd8a', shirt = '#3d7be0', pants = '#2b2f3a', hair = '#3b2a1e', eyes = 1, walk = 0, armL = 0, armR = 0, headTilt = 0, headTurn = 0, scale = 1, visor, hat, sit = 0, hairStyle = 'side', mood = 'calm'}) => {
  const sw = Math.sin(walk) * 0.75, plastic = {r: 0.38, m: 0.0};
  const hr = 0.62 * S, fz = hr + 0.005; // face plane just in front of the head
  return (
    <group position={p} rotation={[0, ry, 0]} scale={scale}>
      {[-1, 1].map((sd) => <group key={sd} position={[sd * 0.5 * S, 2 * S, 0]} rotation={[sit ? -Math.PI / 2 : sd * -sw, 0, 0]}><mesh geometry={limbGeo} castShadow position={[0, -S, 0]}><M c={pants} {...plastic} /></mesh></group>)}
      <mesh geometry={torsoGeo} castShadow position={[0, 3 * S, 0]}><M c={shirt} {...plastic} /></mesh>
      {[[-1, armL, -sw], [1, armR, sw]].map(([sd, a, s]) => (
        <group key={sd} position={[sd * 1.5 * S, 3.9 * S, 0]} rotation={[s + a, 0, 0]}>
          <mesh geometry={limbGeo} castShadow position={[0, -0.9 * S, 0]}><M c={skin} {...plastic} /></mesh>
          <mesh castShadow position={[0, -0.45 * S, 0]}><boxGeometry args={[1.02 * S, 0.95 * S, 1.02 * S]} /><M c={shirt} {...plastic} /></mesh>
        </group>
      ))}
      <group position={[0, 4.6 * S, 0]} rotation={[headTilt, headTurn, 0]}>
        <mesh geometry={headGeo} castShadow><M c={skin} {...plastic} /></mesh>
        {/* face decal */}
        {[-0.2, 0.2].map((x) => (
          <group key={x} position={[x * S, 0.08 * S, fz]}>
            <mesh scale={[1, Math.max(0.12, eyes), 1]}><circleGeometry args={[0.075 * S, 20]} /><meshBasicMaterial color="#111" /></mesh>
            <mesh position={[0, 0.2 * S, 0.001]} rotation={[0, 0, (mood === 'angry' ? -0.35 : mood === 'worried' ? 0.3 : 0) * (x > 0 ? -1 : 1)]}><planeGeometry args={[0.2 * S, 0.035 * S]} /><meshBasicMaterial color="#111" /></mesh>
          </group>
        ))}
        {mood === 'scared'
          ? <mesh position={[0, -0.22 * S, fz]}><circleGeometry args={[0.07 * S, 20]} /><meshBasicMaterial color="#111" /></mesh>
          : <mesh position={[0, -0.2 * S, fz]} rotation={[0, 0, mood === 'happy' || mood === 'calm' ? 0 : Math.PI]}><ringGeometry args={[0.12 * S, 0.15 * S, 24, 1, Math.PI * 1.15, Math.PI * 0.7]} /><meshBasicMaterial color="#111" /></mesh>}
        {!hat && hairStyle === 'spiky' && Array.from({length: 9}, (_, k) => <mesh key={k} castShadow position={[(k % 3 - 1) * 0.35 * S, 0.62 * S, (Math.floor(k / 3) - 1) * 0.35 * S]} rotation={[(Math.floor(k / 3) - 1) * 0.5, 0, -(k % 3 - 1) * 0.5]}><coneGeometry args={[0.22 * S, 0.7 * S, 5]} /><M c={hair} r={0.6} /></mesh>)}
        {!hat && hairStyle !== 'none' && <mesh castShadow position={[0, 0.5 * S, -0.06 * S]} scale={[1.08, 0.42, 1.08]}><sphereGeometry args={[hr, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2]} /><M c={hair} r={0.6} /></mesh>}
        {!hat && hairStyle === 'side' && <mesh castShadow position={[0.12 * S, 0.62 * S, 0.3 * S]} rotation={[0.3, 0, -0.35]}><boxGeometry args={[1.0 * S, 0.22 * S, 0.5 * S]} /><M c={hair} r={0.6} /></mesh>}
        {!hat && hairStyle === 'bun' && <mesh castShadow position={[0, 0.85 * S, -0.3 * S]}><sphereGeometry args={[0.3 * S, 16, 12]} /><M c={hair} r={0.6} /></mesh>}
        {hat && <><mesh castShadow position={[0, 0.62 * S, 0]}><cylinderGeometry args={[0.66 * S, 0.66 * S, 0.4 * S, 32]} /><M c={hat} r={0.35} /></mesh><mesh position={[0, 0.45 * S, 0.5 * S]}><boxGeometry args={[1.2 * S, 0.06 * S, 0.5 * S]} /><M c={hat} /></mesh></>}
        {visor && <mesh position={[0, 0.08 * S, fz + 0.02]}><boxGeometry args={[1.05 * S, 0.26 * S, 0.06 * S]} /><M c="#ff2b3a" e="#ff1a2e" ei={2.5} /></mesh>}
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
export const WALK_SECONDS = 7;
export const BlockyWalk = () => {
  const f = useCurrentFrame(), t = f / FPS;
  const tex = useMemo(() => ({brick: brickTex(), fac: [20, 35, 210, 0].map(facadeTex)}), []);
  const z = 8 - t * 2.2; // hero walks toward -z? no: toward camera (+z)
  const hz = -10 + t * 2.4;
  const shot2 = t >= 3.6;
  const cam = shot2 ? {pos: [7.5, 1.5, hz + 2.5], look: [0.4, 1.6, hz], fov: 32} : {pos: [0.9, 1.7, hz + 10.5 - t * 0.4], look: [0.3, 1.6, hz - 2], fov: 32};
  return (
    <AbsoluteFill style={{background: '#a9cdf0'}}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{antialias: true}}>
        <Cam pos={[cam.pos[0] + Math.sin(t * 1.3) * 0.02, cam.pos[1] + Math.sin(t * 9.5) * 0.01, cam.pos[2]]} look={cam.look} fov={cam.fov} />
        <color attach="background" args={['#a9cdf0']} />
        <fog attach="fog" args={['#cfe0ef', 25, 90]} />
        <hemisphereLight args={['#dcecff', '#8a7a62', 1.1]} />
        <directionalLight position={[-12, 18, 10]} intensity={3.2} color="#fff1d8" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-20} shadow-camera-right={20} shadow-camera-top={30} shadow-camera-bottom={-30} shadow-bias={-0.0003} />
        <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[20, 120]} /><meshStandardMaterial map={tex.brick} roughness={0.85} /></mesh>
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-12, 0.005, 0]} receiveShadow><planeGeometry args={[10, 120]} /><M c="#55575c" r={0.8} /></mesh>
        <mesh position={[-7, 0.08, 0]} receiveShadow><boxGeometry args={[0.3, 0.16, 120]} /><M c="#b9b6ae" /></mesh>
        {Array.from({length: 9}, (_, i) => (
          <mesh key={i} position={[6.5, 9, -40 + i * 10]} castShadow receiveShadow><boxGeometry args={[5, 18 + (i % 3) * 4, 9.8]} />
            <meshStandardMaterial map={tex.fac[i % 4]} roughness={0.8} /></mesh>
        ))}
        {Array.from({length: 6}, (_, i) => <mesh key={`l${i}`} position={[-20, 12, -40 + i * 16]} castShadow><boxGeometry args={[6, 24 + (i % 2) * 10, 14]} /><meshStandardMaterial map={tex.fac[(i + 2) % 4]} roughness={0.8} /></mesh>)}
        {[-30, -20, -10, 0, 10, 20].map((zz) => <OldLamp key={zz} p={[-6.4, 0, zz]} />)}
        {/* hero walks toward camera, a friend beside him */}
        <Person p={[0, 0, hz]} ry={0} shirt="#d63a2f" pants="#1f2a44" skin="#f5cd8a" hair="#1b120c" hairStyle="side" walk={t * 9} mood="calm" />
        <Person p={[1.3, 0, hz - 0.6]} ry={0} shirt="#26303e" pants="#26303e" skin="#c68b59" hair="#e8c35a" hairStyle="spiky" walk={t * 9 + 0.6} mood="happy" />
        {/* passers-by */}
        <Person p={[-3.2, 0, 6 - t * 2]} ry={Math.PI} shirt="#2e7d32" walk={t * 8} hairStyle="bun" mood="calm" />
        <Person p={[3.6, 0, -14 + t * 1.6]} ry={0} shirt="#f2f2f2" pants="#c8b28a" walk={t * 7} hair="#7a4a2a" mood="calm" />
      </ThreeCanvas>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 42%, transparent 50%, rgba(0,0,0,.45) 100%)'}} />
      <svg width={1080} height={1920} style={{position: 'absolute', opacity: 0.1, mixBlendMode: 'overlay'}}><filter id="g2"><feTurbulence type="fractalNoise" baseFrequency="0.9" seed={f % 17} /></filter><rect width={1080} height={1920} filter="url(#g2)" /></svg>
      <div style={{position: 'absolute', top: 1180, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, fontSize: 118, color: '#fff', WebkitTextStroke: '14px #000', paintOrder: 'stroke fill'}}>{['MONTHS', 'LATER', 'EVERY', 'STREET'][Math.min(3, Math.floor(t / 1.75))]}</div>
    </AbsoluteFill>
  );
};

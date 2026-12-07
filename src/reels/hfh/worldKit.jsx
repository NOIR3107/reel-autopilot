// Realism kit for Heroes for Hire: canvas textures (asphalt, concrete, water ripples), floating dust,
// and a detailed suspension bridge. Everything procedural, no image files.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {useCurrentFrame} from 'remotion';
import {Person, Car, Tree, Bench2, Bin, Hydrant} from '../Blocky.jsx';

const rnd = (i) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const cache = {};
const canvasTex = (key, w, h, draw, repeat = [1, 1], srgb = true) => {
  if (cache[key]) return cache[key];
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); t.anisotropy = 8; return (cache[key] = t);
};
const speckle = (g, w, h, n, cols, rmax) => { for (let i = 0; i < n; i++) { g.fillStyle = cols[i % cols.length]; g.globalAlpha = 0.25 + rnd(i * 3) * 0.5; const r = 0.5 + rnd(i * 7) * rmax; g.fillRect(rnd(i) * w, rnd(i + 99) * h, r, r); } g.globalAlpha = 1; };

// road surface: dark grain, tyre tracks, patches, a crack or two
export const asphaltTex = (rx = 8, ry = 1) => canvasTex(`asph${rx}${ry}`, 512, 256, (g, w, h) => {
  g.fillStyle = '#3a3c40'; g.fillRect(0, 0, w, h); speckle(g, w, h, 9000, ['#2b2d31', '#4a4c51', '#55575c', '#232427'], 2.2);
  g.fillStyle = '#2a2b2f'; g.globalAlpha = 0.35; for (const y of [0.3, 0.7]) g.fillRect(0, h * y - 10, w, 20); g.globalAlpha = 1;
  for (let i = 0; i < 5; i++) { g.fillStyle = '#34363a'; g.globalAlpha = 0.6; g.fillRect(rnd(i + 5) * w, rnd(i + 8) * h, 30 + rnd(i) * 60, 14 + rnd(i + 2) * 30); }
  g.globalAlpha = 0.7; g.strokeStyle = '#1e1f22'; g.lineWidth = 1.2; for (let i = 0; i < 4; i++) { g.beginPath(); let x = rnd(i + 30) * w, y = rnd(i + 40) * h; g.moveTo(x, y); for (let k = 0; k < 8; k++) { x += (rnd(i * 9 + k) - 0.3) * 18; y += (rnd(i * 5 + k) - 0.5) * 14; g.lineTo(x, y); } g.stroke(); } g.globalAlpha = 1;
}, [rx, ry]);
// weathered concrete: blotches, stains running down, panel joints
export const concreteTex = (rx = 1, ry = 1, base = '#9a968e') => canvasTex(`conc${rx}${ry}${base}`, 256, 256, (g, w, h) => {
  g.fillStyle = base; g.fillRect(0, 0, w, h); speckle(g, w, h, 3000, ['#8a867e', '#aaa69e', '#7e7a72'], 2);
  for (let i = 0; i < 30; i++) { g.fillStyle = i % 2 ? '#00000014' : '#ffffff10'; g.beginPath(); g.ellipse(rnd(i) * w, rnd(i + 3) * h, 10 + rnd(i + 6) * 40, 6 + rnd(i + 9) * 20, 0, 0, 7); g.fill(); }
  for (let i = 0; i < 14; i++) { const x = rnd(i + 20) * w; const grd = g.createLinearGradient(0, 0, 0, h); grd.addColorStop(0, '#00000000'); grd.addColorStop(0.4, '#0000001c'); grd.addColorStop(1, '#00000000'); g.fillStyle = grd; g.fillRect(x, rnd(i + 21) * h * 0.4, 2 + rnd(i) * 5, h); }
  g.strokeStyle = '#00000030'; g.lineWidth = 2; g.strokeRect(1, 1, w - 2, h - 2);
}, [rx, ry]);
// painted steel: slight mottling and rust streaks
export const steelTex = (base) => canvasTex(`steel${base}`, 128, 256, (g, w, h) => {
  g.fillStyle = base; g.fillRect(0, 0, w, h); speckle(g, w, h, 1200, ['#00000022', '#ffffff18'], 2);
  for (let i = 0; i < 6; i++) { g.fillStyle = '#5a2a1440'; g.fillRect(rnd(i) * w, rnd(i + 4) * h, 2, 20 + rnd(i + 8) * 60); }
  for (let y = 0; y < h; y += 32) { g.fillStyle = '#00000030'; g.fillRect(0, y, w, 2); for (let x = 6; x < w; x += 14) { g.fillStyle = '#00000040'; g.beginPath(); g.arc(x, y + 6, 1.6, 0, 7); g.fill(); } }
}, [1, 4]);
// ripple normal map for water (shifted over time by the caller)
export const rippleTex = () => canvasTex('ripple', 256, 256, (g, w, h) => {
  const img = g.createImageData(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    let nx = 0, ny = 0; for (let k = 1; k <= 4; k++) { const f = k * 2 * Math.PI / w * (k * 2 - 1), ph = rnd(k) * 6; nx += Math.cos(x * f + y * f * 0.37 + ph) / k; ny += Math.cos(y * f * 0.8 - x * f * 0.21 + ph * 2) / k; }
    const i = (y * w + x) * 4; img.data[i] = 128 + nx * 38; img.data[i + 1] = 128 + ny * 38; img.data[i + 2] = 255; img.data[i + 3] = 255;
  }
  g.putImageData(img, 0, 0);
}, [40, 40], false);

// dust and specks drifting in the light around a point (usually the shot's focus)
export const Dust = ({at = [0, 1.5, 0], n = 140, r = 6, color = '#fff4dc', size = 0.022}) => {
  const f = useCurrentFrame(), t = f / 30;
  const geo = useMemo(() => new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)), [n]);
  const pos = geo.attributes.position.array;
  for (let i = 0; i < n; i++) {
    const u = (rnd(i) + t * (0.004 + rnd(i + 3) * 0.006)) % 1;
    pos[i * 3] = at[0] + (rnd(i + 1) - 0.5) * r * 2 + Math.sin(t * 0.3 + i) * 0.2;
    pos[i * 3 + 1] = at[1] - r * 0.6 + u * r * 1.6;
    pos[i * 3 + 2] = at[2] + (rnd(i + 2) - 0.5) * r * 2 + Math.cos(t * 0.25 + i) * 0.2;
  }
  geo.attributes.position.needsUpdate = true;
  return <points geometry={geo}><pointsMaterial color={color} size={size} sizeAttenuation transparent opacity={0.55} depthWrite={false} toneMapped={false} /></points>;
};

const Mat = ({c, map, r = 0.7, m = 0, ...p}) => <meshStandardMaterial color={c} map={map} roughness={r} metalness={m} {...p} />;
const RED = '#b5482e';
// a box between two points (for truss members, cables, braces)
const Beam = ({a, b, w = 0.08, c = '#5b5f66', m = 0.5, map}) => {
  const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), mid = A.clone().add(B).multiplyScalar(0.5), len = A.distanceTo(B);
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.clone().sub(A).normalize());
  return <mesh position={mid} quaternion={q} castShadow><boxGeometry args={[w, len, w]} /><Mat c={c} m={m} r={0.45} map={map} /></mesh>;
};

// One half of the bridge, x from 0 (centre, where it snaps) to 40 (the shore anchorage), for side sd = ±1.
const Half = ({sd, t}) => {
  const asph = asphaltTex(8, 1), conc = concreteTex(4, 1, '#a39f97'), towerTex = steelTex(RED);
  const TX = 22, TOP = 18, SAG = 2.6, DECK = 0, Z = [-4.3, 4.3];
  // main cable: shore anchorage -> tower saddle -> sags to the centre
  const cable = useMemo(() => {
    const pts = [];
    for (let i = 0; i <= 24; i++) { const x = TX * (i / 24); const u = 1 - x / TX; pts.push(new THREE.Vector3(sd * x, SAG + (TOP - SAG) * (1 - u) ** 2, 0)); }
    for (let i = 1; i <= 10; i++) { const x = TX + (40 - TX) * (i / 10); pts.push(new THREE.Vector3(sd * x, TOP - (TOP - 0.8) * (i / 10), 0)); }
    return pts;
  }, [sd]);
  const tube = useMemo(() => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(cable), 120, 0.2, 10), [cable]);
  const yAt = (x) => { const u = 1 - x / TX; return x <= TX ? SAG + (TOP - SAG) * (1 - u) ** 2 : TOP - (TOP - 0.8) * ((x - TX) / (40 - TX)); };
  return (
    <group>
      {/* deck slab, asphalt, sidewalks with curbs, steel stiffening truss underneath */}
      <mesh castShadow receiveShadow position={[sd * 20, -0.3, 0]}><boxGeometry args={[40, 0.6, 9.4]} /><Mat c="#8d8a84" map={conc} /></mesh>
      <mesh receiveShadow position={[sd * 20, 0.005, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[40, 6.4]} /><Mat c="#ffffff" map={asph} r={0.85} /></mesh>
      {Array.from({length: 10}, (_, k) => <mesh key={k} position={[sd * (2 + k * 4), 0.012, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[2.2, 0.14]} /><Mat c="#f2f0e6" r={0.6} /></mesh>)}
      {[-1, 1].map((zs) => <mesh key={zs} position={[sd * 20, 0.012, zs * 3.05]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[40, 0.12]} /><Mat c="#e8d36a" r={0.6} /></mesh>)}
      {[-1, 1].map((zs) => <group key={zs}>
        <mesh castShadow receiveShadow position={[sd * 20, 0.12, zs * 3.95]}><boxGeometry args={[40, 0.24, 1.5]} /><Mat c="#b2aea6" map={conc} /></mesh>
        <mesh position={[sd * 20, 0.14, zs * 3.2]}><boxGeometry args={[40, 0.28, 0.12]} /><Mat c="#cfcbc3" /></mesh>
        {/* railing: top rail, mid rail, posts */}
        {[1.25, 0.75].map((y) => <mesh key={y} position={[sd * 20, y, zs * 4.65]}><boxGeometry args={[40, 0.07, 0.07]} /><Mat c="#8f9399" m={0.7} r={0.35} /></mesh>)}
        {Array.from({length: 41}, (_, k) => <mesh key={k} position={[sd * k, 0.7, zs * 4.65]}><boxGeometry args={[0.07, 1.2, 0.07]} /><Mat c="#8f9399" m={0.7} r={0.35} /></mesh>)}
        {/* street lamps */}
        {[6, 16, 30].map((x) => <group key={x} position={[sd * x, 0, zs * 4.3]}>
          <mesh castShadow position={[0, 2.6, 0]}><cylinderGeometry args={[0.06, 0.09, 5.2, 10]} /><Mat c="#3c3f45" m={0.6} r={0.4} /></mesh>
          <mesh position={[0, 5.15, -zs * 0.45]}><boxGeometry args={[0.1, 0.1, 0.9]} /><Mat c="#3c3f45" m={0.6} /></mesh>
          <mesh position={[0, 5.05, -zs * 0.85]}><boxGeometry args={[0.36, 0.12, 0.22]} /><meshBasicMaterial color="#fff1cf" toneMapped={false} /></mesh>
        </group>)}
        {/* stiffening truss under the deck edge */}
        <mesh position={[sd * 20, -1.4, zs * 4.4]}><boxGeometry args={[40, 0.18, 0.18]} /><Mat c="#4f5359" m={0.6} r={0.45} /></mesh>
        {Array.from({length: 20}, (_, k) => <Beam key={k} a={[sd * k * 2, -0.6, zs * 4.4]} b={[sd * (k * 2 + 2), -1.4, zs * 4.4]} w={0.1} c="#4f5359" />)}
        {Array.from({length: 21}, (_, k) => <mesh key={`v${k}`} position={[sd * k * 2, -1.0, zs * 4.4]}><boxGeometry args={[0.12, 0.8, 0.12]} /><Mat c="#4f5359" m={0.6} /></mesh>)}
      </group>)}
      {Array.from({length: 11}, (_, k) => <mesh key={`x${k}`} position={[sd * k * 4, -1.0, 0]}><boxGeometry args={[0.16, 0.16, 8.8]} /><Mat c="#4f5359" m={0.6} /></mesh>)}
      {/* tower: two tapered legs, three cross beams, saddle tops, concrete pier in the water */}
      <group position={[sd * TX, 0, 0]}>
        {Z.map((z) => <group key={z}>
          <mesh castShadow position={[0, (TOP - 6) / 2 - 3, z]} scale={[1, 1, 1]}><boxGeometry args={[1.2, TOP + 6, 1.2]} /><Mat c={RED} map={towerTex} m={0.35} r={0.5} /></mesh>
          <mesh position={[0, TOP + 0.4, z]}><boxGeometry args={[1.5, 0.6, 1.5]} /><Mat c="#8e3a26" m={0.4} r={0.5} /></mesh>
          {[2, 8, 14].map((y) => <mesh key={y} position={[0, y, z * 1.002]}><boxGeometry args={[1.32, 0.4, 1.32]} /><Mat c="#9c3f29" m={0.35} /></mesh>)}
        </group>)}
        {[6, 12, TOP - 0.6].map((y, k) => <group key={y}>
          <mesh castShadow position={[0, y, 0]}><boxGeometry args={[1.0, k === 2 ? 1.2 : 0.8, 8.6]} /><Mat c={RED} map={towerTex} m={0.35} r={0.5} /></mesh>
          {k < 2 && [-1, 1].map((d) => <Beam key={d} a={[0, y + 0.4, d * 3.4]} b={[0, y + 5.4, -d * 3.4]} w={0.18} c={RED} />)}
        </group>)}
        <mesh receiveShadow position={[0, -6.8, 0]}><boxGeometry args={[4.4, 3, 11.5]} /><Mat c="#8c887f" map={concreteTex(2, 1, '#8c887f')} /></mesh>
        <mesh position={[0, -5.95, 0]} rotation={[-Math.PI / 2, 0, 0]}><ringGeometry args={[5.9, 6.6 + Math.sin(t * 2) * 0.15, 40]} /><meshBasicMaterial color="#e8f2f4" transparent opacity={0.35} /></mesh>
      </group>
      {/* main cables and the vertical hangers */}
      {Z.map((z) => <group key={z} position={[0, 0, z]}>
        <mesh geometry={tube} castShadow><Mat c="#c9cdd2" m={0.6} r={0.35} /></mesh>
        {Array.from({length: 26}, (_, k) => { const x = 1 + k * 1.5; if (x > 39 || Math.abs(x - TX) < 0.8) return null; const y = yAt(x); return <mesh key={k} position={[sd * x, (y + 0.1) / 2, 0]}><boxGeometry args={[0.035, Math.max(0.2, y - 0.1), 0.035]} /><Mat c="#aeb3b9" m={0.6} r={0.4} /></mesh>; })}
      </group>)}
      {/* shore anchorage block */}
      <mesh castShadow position={[sd * 41, -2.5, 0]}><boxGeometry args={[5, 7, 12]} /><Mat c="#9a968e" map={concreteTex(2, 2)} /></mesh>
    </group>
  );
};

// Drop-in for the old RiverBridge: same props. snap 0..1 cracks the deck at x = 0 and the halves fall.
export const SuspensionBridge = ({snap = 0, t = 0, Backdrop, tint = '#b99a86'}) => {
  const water = rippleTex();
  water.offset.set(t * 0.01, t * 0.006);
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -6, 0]} receiveShadow>
        <planeGeometry args={[500, 500]} />
        <meshStandardMaterial color="#29495a" roughness={0.12} metalness={0.25} normalMap={water} normalScale={new THREE.Vector2(0.35, 0.35)} />
      </mesh>
      {[-1, 1].map((sd) => <group key={sd} rotation={[0, 0, sd * -snap * 0.32]}><Half sd={sd} t={t} /></group>)}
      {snap > 0 && Array.from({length: 26}, (_, i) => <mesh key={i} position={[(rnd(i) - 0.5) * 1.6, -snap * (1 + rnd(i + 3) * 5), (rnd(i + 6) - 0.5) * 8]} rotation={[rnd(i) * 3, rnd(i + 1) * 3, 0]}><boxGeometry args={[0.2 + rnd(i) * 0.4, 0.15 + rnd(i + 2) * 0.3, 0.2 + rnd(i + 4) * 0.4]} /><Mat c="#8d8a84" /></mesh>)}
      {Backdrop && <Backdrop t={t} tint={tint} />}
    </group>
  );
};

// ---- sky, sun, clouds and a hazy multi-layer skyline (replaces flat cut-out backdrops) ----
const mix = (a, b, k) => new THREE.Color(a).lerp(new THREE.Color(b), k).getStyle();
const skyTex = (zenith, horizon) => canvasTex(`sky${zenith}${horizon}`, 4, 512, (g, w, h) => {
  const grd = g.createLinearGradient(0, 0, 0, h);
  grd.addColorStop(0, zenith); grd.addColorStop(0.42, mix(zenith, horizon, 0.55)); grd.addColorStop(0.5, horizon); grd.addColorStop(1, mix(horizon, '#000000', 0.35));
  g.fillStyle = grd; g.fillRect(0, 0, w, h);
}, [1, 1]);
const cloudTex = () => canvasTex('cloud', 256, 128, (g, w, h) => {
  for (let i = 0; i < 26; i++) { const x = 40 + rnd(i) * 176, y = 50 + rnd(i + 5) * 40, r = 18 + rnd(i + 9) * 30; const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(255,255,255,0.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); }
}, [1, 1]);
export const glowTex = () => canvasTex('glow', 128, 128, (g, w, h) => { const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.6)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); }, [1, 1]);
const facadeTex = (seed, glass) => canvasTex(`fac${seed}${glass}`, 128, 256, (g, w, h) => {
  g.fillStyle = glass ? '#5a6f86' : ['#8f8a82', '#a49c90', '#7e8388', '#b0a89a'][seed % 4]; g.fillRect(0, 0, w, h);
  const cw = glass ? 16 : 12, ch = glass ? 10 : 16;
  for (let y = 4; y < h; y += ch + 4) for (let x = 4; x < w - 4; x += cw + 4) { const r = rnd(seed * 999 + x * 7 + y); g.fillStyle = glass ? (r < 0.15 ? '#c9d8e6' : r < 0.3 ? '#3e5268' : '#6d849b') : (r < 0.12 ? '#ffe1a6' : '#3a4250'); g.fillRect(x, y, cw, ch); }
  if (glass) { g.fillStyle = '#ffffff22'; for (let x = 0; x < w; x += 20) g.fillRect(x, 0, 2, h); }
}, [1, 1]);

// tint is the horizon colour (warm for dawn/sunset, pale for day); sunDir is where the glow sits
export const Sky = ({t = 0, tint = '#dfe9f2', zenith, sun = [-0.5, 0.18, -1], skyline = true, clouds = true, dome = true}) => {
  const warm = new THREE.Color(tint).getHSL({}).s > 0.25;
  const top = zenith || (warm ? '#6a7fa6' : '#4f86c6');
  const sd = new THREE.Vector3(...sun).normalize();
  const towers = useMemo(() => Array.from({length: 54}, (_, i) => { const layer = i % 3, a = -1.5 + rnd(i) * 3.0, d = 95 + layer * 45 + rnd(i + 2) * 15, h = 14 + rnd(i + 4) * (layer === 0 ? 30 : 55) + (i % 7 === 0 ? 40 : 0); return {a, d, h, w: 7 + rnd(i + 6) * 10, glass: rnd(i + 8) > 0.55, seed: i, layer}; }), []);
  return (
    <group>
      {dome && <mesh><sphereGeometry args={[320, 32, 16]} /><meshBasicMaterial map={skyTex(top, tint)} side={THREE.BackSide} fog={false} toneMapped={false} /></mesh>}
      {dome && <>{/* sun: a soft glow and a bright core, as camera-facing sprites */}
      <sprite position={sd.clone().multiplyScalar(290)} scale={[110, 110, 1]}><spriteMaterial map={glowTex()} color={warm ? '#ffcf96' : '#fff1d6'} transparent opacity={0.75} fog={false} toneMapped={false} depthWrite={false} /></sprite>
      <sprite position={sd.clone().multiplyScalar(289)} scale={[16, 16, 1]}><spriteMaterial map={glowTex()} color="#ffffff" fog={false} toneMapped={false} depthWrite={false} /></sprite></>}
      {clouds && Array.from({length: 14}, (_, i) => { const a = -1.6 + rnd(i + 40) * 3.2, d = 200 + rnd(i + 41) * 80; return (
        <mesh key={i} position={[Math.sin(a) * d + t * 0.8, 45 + rnd(i + 42) * 50, -Math.cos(a) * d]} rotation={[0, -a, 0]} scale={[60 + rnd(i) * 70, 26 + rnd(i + 1) * 20, 1]}>
          <planeGeometry args={[1, 1]} /><meshBasicMaterial map={cloudTex()} color={warm ? '#ffe2c8' : '#ffffff'} transparent opacity={0.85} fog={false} depthWrite={false} />
        </mesh>); })}
      {skyline && towers.map((b) => (
        <group key={b.seed} position={[Math.sin(b.a) * b.d, b.h / 2 - 6, -Math.cos(b.a) * b.d]} rotation={[0, -b.a, 0]}>
          <mesh><boxGeometry args={[b.w, b.h, b.w]} /><meshStandardMaterial map={facadeTex(b.seed, b.glass)} color={mix('#ffffff', tint, 0.25 + b.layer * 0.22)} roughness={b.glass ? 0.25 : 0.9} metalness={b.glass ? 0.4 : 0} /></mesh>
          {b.seed % 5 === 0 && <mesh position={[0, b.h / 2 + 4, 0]}><cylinderGeometry args={[0.2, 0.5, 8, 6]} /><meshStandardMaterial color="#6b6f76" /></mesh>}
        </group>))}
    </group>
  );
};

// Street life for any shot on the streetKit road: parked and passing cars, trees, benches, bins, hydrants and
// people walking on both sidewalks. Kept out of the action zone near the origin (z -6..10) so nothing blocks the cast.
const CAR_COLORS = ['#c0392b', '#ecf0f1', '#2c3e50', '#2980b9', '#f1c40f', '#7f8c8d', '#16a085', '#1b1b1f'];
const WALKER = [['#e74c3c', '#2b2f3a', 'side', '#f2c79b'], ['#3498db', '#3a3a44', 'bun', '#8d5a3b'], ['#f39c12', '#24364f', 'messy', '#e0ac85'], ['#27ae60', '#2b2f3a', 'spiky', '#c68b59'], ['#9b59b6', '#3d3d3d', 'side', '#f7d7b5'], ['#ecf0f1', '#1f2a44', 'bun', '#d9a37a']];
export const StreetLife = ({t = 0, near = 10, far = -70, people = true, traffic = true}) => {
  const zs = (step, off) => { const out = []; for (let z = near + 14 + off; z > far; z -= step) if (z < -6 || z > near) out.push(z); return out; };
  return (
    <group>
      {zs(11, 0).map((z, k) => <Car key={`pc${k}`} p={[(k % 2 ? 1 : -1) * 2.9, 0, z]} ry={k % 2 ? Math.PI : 0} color={CAR_COLORS[k % CAR_COLORS.length]} />)}
      {traffic && [0, 1].map((k) => { const z = far + ((t * 9 + k * 45) % (Math.abs(far) - 12)); return <Car key={`mc${k}`} p={[k ? 1.1 : -1.1, 0, k ? far + near - z - 20 : z - 20]} ry={k ? Math.PI : 0} color={CAR_COLORS[(k * 3 + 2) % 8]} />; })}
      {zs(9, 4).flatMap((z, k) => [-1, 1].map((sd) => <Tree key={`t${k}${sd}`} p={[sd * 5.9, 0.16, z + sd * 2]} />))}
      {zs(17, 7).flatMap((z, k) => [<Bench2 key={`b${k}`} p={[(k % 2 ? 1 : -1) * 6.6, 0.16, z]} />, <Bin key={`n${k}`} p={[(k % 2 ? -1 : 1) * 4.7, 0.16, z + 3]} />, <Hydrant key={`h${k}`} p={[(k % 2 ? 1 : -1) * 4.6, 0.16, z - 4]} />])}
      {people && WALKER.map(([sh, pa, hs, sk], k) => {
        const dir = k % 2 ? 1 : -1, span = Math.abs(far) - 20, z = -14 - ((t * 1.4 + k * 9) % span);
        return <Person key={`w${k}`} scale={0.7} p={[(k % 2 ? 1 : -1) * (5.0 + (k % 3) * 0.5), 0.16, dir > 0 ? z : -14 - span - z - 14]} ry={dir > 0 ? Math.PI : 0} shirt={sh} pants={pa} hairStyle={hs} skin={sk} walk={t * 6 + k} time={t} seed={200 + k} />;
      })}
    </group>
  );
};

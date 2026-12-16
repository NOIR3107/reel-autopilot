// Steam engine props for the "how does a steam engine work" sample.
import * as THREE from 'three';
import { materials } from './materials.js';

const shadow = o => { o.traverse(c => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } }); return o; };
let P = null;
export function paints() {
  if (P) return P;
  const M = materials();
  P = {
    green: new THREE.MeshPhysicalMaterial({ color: 0x1f6b3a, roughness: 0.35, clearcoat: 0.8, clearcoatRoughness: 0.2 }),
    red: new THREE.MeshPhysicalMaterial({ color: 0xc0302a, roughness: 0.35, clearcoat: 0.8, clearcoatRoughness: 0.2 }),
    black: new THREE.MeshPhysicalMaterial({ color: 0x1c1d20, roughness: 0.45, clearcoat: 0.5 }),
    brass: new THREE.MeshPhysicalMaterial({ color: 0xe0b24a, metalness: 1, roughness: 0.22, clearcoat: 0.5 }),
    steel: M.steel, steelBright: M.steelBright, wood: M.wood,
    water: new THREE.MeshPhysicalMaterial({ color: 0x3aa0ff, roughness: 0.05, transmission: 0.2, transparent: true, opacity: 0.85, clearcoat: 1 }),
    glass: new THREE.MeshPhysicalMaterial({ color: 0xcfe8ff, roughness: 0.05, transparent: true, opacity: 0.18, side: THREE.DoubleSide, depthWrite: false }),
    puff: new THREE.MeshStandardMaterial({ color: 0xf4f6fa, roughness: 1, transparent: true }),
    coal: new THREE.MeshStandardMaterial({ color: 0x222226, roughness: 0.6, metalness: 0.2, flatShading: true }),
    ember: new THREE.MeshStandardMaterial({ color: 0x331008, emissive: 0xff5a10, emissiveIntensity: 2.5, flatShading: true }),
    dial: new THREE.MeshStandardMaterial({ color: 0xf6f1e4, roughness: 0.5 }),
    redZone: new THREE.MeshStandardMaterial({ color: 0xe02a20, roughness: 0.5, side: THREE.DoubleSide }),
    rail: M.steelBright, sleeper: M.woodDark,
  };
  return P;
}
const mesh = (g, m, p = [0, 0, 0], r = [0, 0, 0]) => { const o = new THREE.Mesh(g, m); o.position.set(...p); o.rotation.set(...r); return o; };
const cyl = (r, h, m, p, rot, seg = 48) => mesh(new THREE.CylinderGeometry(r, r, h, seg), m, p, rot);

// a spoked wheel in the XY plane (axle along z)
export function wheel(R = 0.45, m) {
  const C = paints(), g = new THREE.Group();
  g.add(mesh(new THREE.TorusGeometry(R, R * 0.07, 12, 64), m || C.red));
  g.add(mesh(new THREE.TorusGeometry(R * 1.02, R * 0.045, 10, 64), C.steel, [0, 0, -R * 0.03]));
  for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; g.add(mesh(new THREE.BoxGeometry(R * 0.06, R * 0.95, R * 0.05), m || C.red, [Math.cos(a) * R * 0.48, Math.sin(a) * R * 0.48, 0], [0, 0, a - Math.PI / 2])); }
  g.add(cyl(R * 0.16, R * 0.22, C.brass, [0, 0, 0], [Math.PI / 2, 0, 0]));
  return shadow(g);
}

// little cartoon locomotive facing +x; .chimney = smoke spawn point (local); .wheels for spinning
export function locomotive() {
  const C = paints(), g = new THREE.Group();
  const boiler = cyl(0.42, 2.0, C.green, [0.2, 1.0, 0], [0, 0, Math.PI / 2], 64); g.add(boiler);
  g.add(cyl(0.43, 0.06, C.black, [1.2, 1.0, 0], [0, 0, Math.PI / 2], 64));
  g.add(cyl(0.3, 0.07, C.brass, [1.24, 1.0, 0], [0, 0, Math.PI / 2], 48));
  for (const x of [-0.5, 0.2, 0.9]) g.add(cyl(0.435, 0.05, C.brass, [x, 1.0, 0], [0, 0, Math.PI / 2], 64));
  for (let i = 0; i < 22; i++) { const a = i / 22 * Math.PI * 2; for (const x of [-0.47, 0.23, 0.93]) g.add(mesh(new THREE.SphereGeometry(0.012, 8, 6), C.brass, [x, 1 + Math.cos(a) * 0.44, Math.sin(a) * 0.44])); }
  const stack = new THREE.Group(); stack.position.set(0.9, 1.42, 0); g.add(stack);
  stack.add(mesh(new THREE.CylinderGeometry(0.11, 0.09, 0.45, 32), C.black, [0, 0.12, 0]));
  stack.add(mesh(new THREE.CylinderGeometry(0.17, 0.11, 0.14, 32), C.black, [0, 0.38, 0]));
  g.add(mesh(new THREE.SphereGeometry(0.13, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), C.brass, [0.1, 1.42, 0])); // dome
  const cab = new THREE.Group(); cab.position.set(-1.05, 1.2, 0); g.add(cab);
  cab.add(mesh(new THREE.BoxGeometry(0.7, 0.9, 0.95), C.red, [0, 0, 0]));
  cab.add(mesh(new THREE.BoxGeometry(0.85, 0.08, 1.1), C.black, [0, 0.49, 0]));
  for (const z of [0.48, -0.48]) cab.add(mesh(new THREE.BoxGeometry(0.32, 0.3, 0.02), C.black, [0.05, 0.18, z]));
  g.add(mesh(new THREE.BoxGeometry(2.9, 0.14, 0.9), C.black, [0, 0.55, 0])); // frame
  g.add(mesh(new THREE.BoxGeometry(0.12, 0.3, 1.0), C.red, [1.42, 0.5, 0])); // buffer beam
  g.add(mesh(new THREE.ConeGeometry(0.42, 0.5, 4), C.steel, [1.55, 0.32, 0], [0, 0, -Math.PI / 2])); // cow catcher
  g.wheels = [];
  for (const x of [0.75, 0, -0.75]) for (const z of [0.5, -0.5]) { const w = wheel(0.33); w.position.set(x, 0.36, z); g.add(w); g.wheels.push(w); }
  const rod = new THREE.Group(); g.add(rod); g.rod = rod;
  rod.add(mesh(new THREE.BoxGeometry(1.6, 0.05, 0.03), C.steelBright));
  g.add(cyl(0.16, 0.55, C.black, [1.05, 0.62, 0.52], [0, 0, Math.PI / 2], 32)); // cylinder
  g.chimney = new THREE.Vector3(0.9, 1.95, 0);
  return shadow(g);
}

// track along x
export function track(len = 40) {
  const C = paints(), g = new THREE.Group();
  for (const z of [0.5, -0.5]) g.add(mesh(new THREE.BoxGeometry(len, 0.06, 0.06), C.rail, [0, 0.03, z]));
  for (let x = -len / 2; x < len / 2; x += 0.55) g.add(mesh(new THREE.BoxGeometry(0.18, 0.05, 1.4), C.sleeper, [x, 0.0, 0]));
  return shadow(g);
}

// deterministic puffs: call puffs.update(t, origin, rate, rise, drift)
export function puffs(n = 18, seed = 1) {
  const C = paints(), g = new THREE.Group();
  const list = [];
  let s = seed; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < n; i++) {
    const p = new THREE.Group(), mat = C.puff.clone();
    for (let k = 0; k < 4; k++) p.add(mesh(new THREE.IcosahedronGeometry(0.5 + r() * 0.35, 3), mat, [(r() - 0.5) * 0.7, (r() - 0.5) * 0.4, (r() - 0.5) * 0.7]));
    p.mat = mat; p.jit = [r(), r(), r()]; g.add(p); list.push(p);
  }
  g.update = (t, o, { rate = 0.5, rise = 1.2, drift = [-1.5, 0, 0], size = 0.35, life = 3 } = {}) => {
    list.forEach((p, i) => {
      const age = ((t - i * rate) % (n * rate) + n * rate) % (n * rate);
      const vis = age < life && t - i * rate > -life * 0;
      p.visible = vis && t >= i * rate - n * rate;
      const k = age / life;
      p.position.set(o.x + drift[0] * age + (p.jit[0] - 0.5) * 0.3, o.y + rise * age * (1 - k * 0.3), o.z + drift[2] * age + (p.jit[1] - 0.5) * 0.3);
      p.scale.setScalar(size * (0.35 + 1.6 * Math.sqrt(k)));
      p.mat.opacity = Math.min(1, k * 8) * (1 - k) ** 1.5;
    });
  };
  return g;
}

// horizontal boiler with a cut-away front showing water + firebox beneath; returns parts
export function boilerCut() {
  const C = paints(), g = new THREE.Group();
  const shell = mesh(new THREE.CylinderGeometry(0.6, 0.6, 2.4, 64, 1, true, Math.PI * 0.5, Math.PI), C.green, [0, 1.3, 0], [0, 0, Math.PI / 2]);
  shell.material = C.green.clone(); shell.material.side = THREE.DoubleSide; g.add(shell);
  const inner = mesh(new THREE.CylinderGeometry(0.585, 0.585, 2.38, 64, 1, true, Math.PI * 0.5, Math.PI), new THREE.MeshStandardMaterial({ color: 0x8a6a4a, roughness: 0.6, side: THREE.BackSide }), [0, 1.3, 0], [0, 0, Math.PI / 2]); g.add(inner);
  for (const x of [-1.2, 1.2]) g.add(mesh(new THREE.CircleGeometry(0.6, 64), C.black, [x, 1.3, 0], [0, x < 0 ? Math.PI / 2 : -Math.PI / 2, 0]));
  for (const x of [-0.8, 0, 0.8]) g.add(mesh(new THREE.TorusGeometry(0.605, 0.025, 8, 64, Math.PI), C.brass, [x, 1.3, 0], [0, Math.PI / 2, -Math.PI / 2]));
  // water: lower half-cylinder, flat top at y=1.3+lvl
  const wm = C.water.clone(); wm.opacity = 0.75; wm.clippingPlanes = [new THREE.Plane(new THREE.Vector3(0, -1, 0), 1.42)]; wm.clipShadows = true; wm.side = THREE.DoubleSide;
  const water = mesh(new THREE.CylinderGeometry(0.57, 0.57, 2.34, 64), wm, [0, 1.3, 0], [0, 0, Math.PI / 2]);
  const surf = mesh(new THREE.PlaneGeometry(2.34, 1.0), new THREE.MeshPhysicalMaterial({ color: 0x7cc4ff, roughness: 0.05, clearcoat: 1, transparent: true, opacity: 0.6 }), [0, 1.42, 0], [-Math.PI / 2, 0, 0]); g.add(surf);
  g.add(water);
  // firebox
  const fb = new THREE.Group(); fb.position.set(0, 0.35, 0); g.add(fb);
  fb.add(mesh(new THREE.BoxGeometry(2.4, 0.7, 1.3), C.black, [0, 0, -0.1]));
  fb.add(mesh(new THREE.BoxGeometry(1.8, 0.5, 0.02), new THREE.MeshStandardMaterial({ color: 0x120604 }), [0, 0.02, 0.56]));
  const coals = [];
  let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 46; i++) { const c = mesh(new THREE.DodecahedronGeometry(0.06 + r() * 0.05, 0), r() < 0.6 ? C.ember : C.coal, [(r() - 0.5) * 1.7, -0.18 + r() * 0.12, 0.3 + r() * 0.25], [r() * 3, r() * 3, 0]); fb.add(c); coals.push(c); }
  g.parts = { shell, water, fb, coals };
  return shadow(g);
}

// pressure gauge facing +z; .needle rotation.z from +2.3 (0) to -2.3 (max)
export function gauge() {
  const C = paints(), g = new THREE.Group();
  g.add(cyl(0.3, 0.08, C.brass, [0, 0, 0], [Math.PI / 2, 0, 0]));
  g.add(mesh(new THREE.CircleGeometry(0.26, 64), C.dial, [0, 0, 0.041]));
  g.add(mesh(new THREE.RingGeometry(0.19, 0.24, 48, 1, -2.3, 1.1), C.redZone, [0, 0, 0.043], [0, 0, 0]));
  for (let i = 0; i <= 10; i++) { const a = 2.3 - i * 0.46 + Math.PI / 2; g.add(mesh(new THREE.BoxGeometry(0.012, 0.045, 0.004), C.black, [Math.cos(a) * 0.215, Math.sin(a) * 0.215, 0.045], [0, 0, a - Math.PI / 2])); }
  const n = new THREE.Group(); n.position.z = 0.05; g.add(n);
  n.add(mesh(new THREE.BoxGeometry(0.018, 0.2, 0.006), C.red, [0, 0.09, 0]));
  n.add(cyl(0.025, 0.02, C.black, [0, 0, 0.005], [Math.PI / 2, 0, 0]));
  g.add(mesh(new THREE.CircleGeometry(0.265, 64), new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.12, roughness: 0, clearcoat: 1 }), [0, 0, 0.07]));
  g.needle = n;
  return shadow(g);
}

// cut-away double-acting cylinder along x with piston, rod, crank and flywheel.
// set(theta): crank angle; returns piston x
export function engineCut() {
  const C = paints(), g = new THREE.Group();
  const L = 1.4, R = 0.32; // cylinder length/radius, centre at x=0, y=1
  const half = (m) => mesh(new THREE.CylinderGeometry(R + 0.04, R + 0.04, L, 64, 1, true, Math.PI, Math.PI), m, [0, 1, 0], [0, 0, Math.PI / 2]);
  const back = half(C.black.clone()); back.material.side = THREE.DoubleSide; g.add(back);
  const bore = mesh(new THREE.CylinderGeometry(R, R, L, 64, 1, true, Math.PI, Math.PI), new THREE.MeshStandardMaterial({ color: 0x9aa0a8, metalness: 0.6, roughness: 0.35, side: THREE.BackSide }), [0, 1, 0], [0, 0, Math.PI / 2]); g.add(bore);
  const glass = mesh(new THREE.CylinderGeometry(R + 0.04, R + 0.04, L, 64, 1, true, 0, Math.PI), C.glass, [0, 1, 0], [0, 0, Math.PI / 2]); g.add(glass);
  for (const x of [-L / 2, L / 2]) { g.add(cyl(R + 0.07, 0.08, C.black, [x, 1, 0], [0, 0, Math.PI / 2])); g.add(mesh(new THREE.TorusGeometry(R + 0.05, 0.02, 8, 64), C.brass, [x, 1, 0], [0, Math.PI / 2, 0])); }
  // steam chest on top with ports and a slide valve
  g.add(mesh(new THREE.BoxGeometry(L * 0.9, 0.22, 0.5), C.red, [0, 1 + R + 0.18, -0.05]));
  for (const x of [-L / 2 + 0.12, L / 2 - 0.12]) g.add(mesh(new THREE.BoxGeometry(0.1, 0.1, 0.3), C.black, [x, 1 + R + 0.03, 0]));
  const valve = mesh(new THREE.BoxGeometry(0.42, 0.1, 0.36), C.brass, [0, 1 + R + 0.12, 0.08]); g.add(valve);
  g.add(cyl(0.07, 0.8, C.steel, [0, 1 + R + 0.55, -0.05], [0, 0, 0])); // inlet pipe
  // piston + rod + crosshead
  const piston = new THREE.Group(); g.add(piston);
  piston.add(cyl(R - 0.01, 0.16, C.steelBright, [0, 1, 0], [0, 0, Math.PI / 2]));
  for (const dx of [-0.05, 0.05]) piston.add(mesh(new THREE.TorusGeometry(R - 0.01, 0.012, 8, 64), C.brass, [dx, 1, 0], [0, Math.PI / 2, 0]));
  piston.add(cyl(0.04, 1.75, C.steelBright, [0.875, 1, 0], [0, 0, Math.PI / 2]));
  piston.add(mesh(new THREE.BoxGeometry(0.16, 0.14, 0.14), C.black, [1.75, 1, 0]));
  // flywheel + crank
  const CX = 3.0, CR = 0.32, CONN = 1.25;
  const fly = wheel(0.85, C.red); fly.position.set(CX, 1, -0.22); g.add(fly);
  const crank = new THREE.Group(); crank.position.set(CX, 1, 0); g.add(crank);
  crank.add(mesh(new THREE.BoxGeometry(CR + 0.12, 0.12, 0.06), C.steel, [CR / 2, 0, -0.08]));
  crank.add(cyl(0.05, 0.16, C.brass, [CR, 0, 0], [Math.PI / 2, 0, 0]));
  const conn = new THREE.Group(); g.add(conn);
  conn.add(mesh(new THREE.BoxGeometry(CONN, 0.07, 0.05), C.steelBright, [CONN / 2, 0, 0]));
  g.add(mesh(new THREE.BoxGeometry(0.3, 0.5, 0.5), C.black, [CX, 0.25, -0.22])); // bearing block
  g.add(mesh(new THREE.BoxGeometry(5.2, 0.12, 1.0), C.wood, [1.3, 0.06, 0])); // base
  g.add(mesh(new THREE.BoxGeometry(L + 0.2, 0.62, 0.5), C.black, [0, 0.36, -0.1]));
  // steam blobs inside (two chambers)
  const steamL = [], steamR = [];
  const sm = () => new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xbfd8ff, emissiveIntensity: 0.25, roughness: 1, transparent: true, opacity: 0.85 });
  for (let i = 0; i < 9; i++) { const a = mesh(new THREE.IcosahedronGeometry(0.12, 2), sm()); g.add(a); steamL.push(a); const b = mesh(new THREE.IcosahedronGeometry(0.12, 2), sm()); g.add(b); steamR.push(b); }
  g.valve = valve; g.parts = { piston, crank, conn, fly };
  g.set = (th, side) => {
    // crank pin; crosshead x = pin.x - sqrt(CONN^2 - pin.y^2)
    const px = CX + CR * Math.cos(th), py = CR * Math.sin(th);
    const xh = px - Math.sqrt(CONN * CONN - py * py);
    const pistonX = xh - 1.75; piston.position.x = pistonX;
    crank.rotation.z = th; fly.rotation.z = th;
    conn.position.set(xh, 1, 0.02); conn.rotation.z = Math.atan2(py, px - xh);
    // which side gets steam: side 0 = left (pushes piston +x), 1 = right
    valve.position.x = side === 0 ? -0.18 : 0.18;
    const fill = (arr, x0, x1, on) => arr.forEach((m, i) => {
      const f = (i + 0.5) / arr.length, ang = i * 2.4;
      m.visible = on && x1 - x0 > 0.03;
      m.position.set(x0 + (x1 - x0) * f, 1 + Math.sin(ang) * 0.17, Math.cos(ang) * 0.17);
      m.scale.setScalar(Math.max(0.3, Math.min(1.0, (x1 - x0) / 0.5)));
    });
    fill(steamL, -L / 2 + 0.03, pistonX - 0.08, side === 0);
    fill(steamR, pistonX + 0.08, L / 2 - 0.03, side === 1);
    return pistonX;
  };
  g.set(Math.PI, 0);
  return shadow(g);
}

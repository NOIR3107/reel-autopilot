// Fridge cutaway (side wall toward +z removed), refrigerant loop with flowing particles, microwave + arm props.
import * as THREE from 'three';
import { paints } from './steam.js';
import { glowSprite } from './props.js';

const sh = o => { o.traverse(c => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } }); return o; };
const M = (g, m, p = [0, 0, 0], r = [0, 0, 0]) => { const o = new THREE.Mesh(g, m); o.position.set(...p); o.rotation.set(...r); return o; };
const V = (x, y, z) => new THREE.Vector3(x, y, z);

// loop points (x = depth, back at -x; y = up; z = width)
function loopPoints() {
  const P = [], K = {};
  K.evap0 = P.length;
  for (let r = 0; r < 4; r++) { const y = 1.88 - r * 0.12; const a = r % 2 ? 0.15 : -0.36, b = r % 2 ? -0.36 : 0.15; P.push(V(a, y, -0.47), V(b, y, -0.47)); }
  K.evap1 = P.length - 1;
  P.push(V(-0.36, 1.4, -0.47), V(-0.66, 1.4, -0.3), V(-0.72, 0.42, -0.12));
  K.comp = P.length; P.push(V(-0.74, 0.26, 0.0));
  P.push(V(-0.72, 0.42, 0.14), V(-0.62, 0.5, 0.36));
  K.cond0 = P.length - 1;
  for (let r = 0; r < 8; r++) { const y = 0.5 + r * 0.2; const z = r % 2 ? 0.36 : -0.4; P.push(V(-0.62, y, z)); P.push(V(-0.62, y + 0.2, z)); }
  K.cond1 = P.length - 1;
  K.valve = P.length; P.push(V(-0.62, 2.08, 0.0));
  P.push(V(-0.42, 2.08, -0.3), V(-0.36, 1.88, -0.47));
  return { P, K };
}

export function fridgeCut() {
  const C = paints(), g = new THREE.Group();
  const shell = new THREE.MeshPhysicalMaterial({ color: 0xe9ecef, roughness: 0.3, clearcoat: 0.6 });
  const liner = new THREE.MeshStandardMaterial({ color: 0xdfe9f2, roughness: 0.6, side: THREE.DoubleSide });
  const foam = new THREE.MeshStandardMaterial({ color: 0xf2d98a, roughness: 0.9 });
  // walls (no +z wall): back, front door, top, bottom, far side
  g.add(M(new THREE.BoxGeometry(0.08, 2.1, 1.1), shell, [-0.5, 1.05, 0]));
  g.add(M(new THREE.BoxGeometry(0.1, 2.1, 1.1), shell, [0.5, 1.05, 0]));
  g.add(M(new THREE.BoxGeometry(1.08, 0.1, 1.1), shell, [0, 2.1, 0]));
  g.add(M(new THREE.BoxGeometry(1.08, 0.16, 1.1), shell, [0, 0.08, 0]));
  g.add(M(new THREE.BoxGeometry(1.08, 2.1, 0.06), liner, [0, 1.05, -0.53]));
  // cut edges show the insulation foam
  for (const [x, w] of [[-0.5, 0.08], [0.5, 0.1]]) g.add(M(new THREE.BoxGeometry(w * 0.7, 2.06, 0.01), foam, [x, 1.05, 0.555]));
  g.add(M(new THREE.BoxGeometry(1.0, 0.07, 0.01), foam, [0, 2.1, 0.555]));
  g.add(M(new THREE.BoxGeometry(0.03, 0.5, 0.05), C.steelBright, [0.57, 1.5, 0.45])); // handle
  // shelves + food
  const glass = new THREE.MeshPhysicalMaterial({ color: 0xcfe8ff, roughness: 0.05, transparent: true, opacity: 0.35 });
  for (const y of [0.55, 0.95, 1.35]) g.add(M(new THREE.BoxGeometry(0.88, 0.02, 1.0), glass, [0, y, -0.02]));
  const cols = [0xe0392f, 0x3fa35b, 0xf2b52a, 0x2f8cff, 0xffffff, 0xff8a3d];
  let s = 4; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const food = [];
  for (const y of [0.56, 0.96, 1.36, 0.17]) for (let i = 0; i < 4; i++) {
    const x = -0.3 + i * 0.2 + (r() - 0.5) * 0.05, z = -0.2 + (r() - 0.5) * 0.4, c = cols[(i + Math.floor(y * 10)) % cols.length];
    const m = new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.4, clearcoat: 0.5 });
    const k = r();
    const o = k < 0.35 ? M(new THREE.CylinderGeometry(0.05, 0.05, 0.28, 24), m, [x, y + 0.14, z]) : k < 0.7 ? M(new THREE.BoxGeometry(0.13, 0.16, 0.13), m, [x, y + 0.08, z]) : M(new THREE.SphereGeometry(0.07, 24, 16), m, [x, y + 0.07, z]);
    g.add(o); food.push(o);
  }
  // refrigerant loop
  const { P, K } = loopPoints();
  const path = new THREE.CurvePath();
  for (let i = 0; i < P.length; i++) path.add(new THREE.LineCurve3(P[i], P[(i + 1) % P.length]));
  const copper = new THREE.MeshPhysicalMaterial({ color: 0xc8794a, metalness: 1, roughness: 0.28 });
  path.curves.forEach(cv => g.add(new THREE.Mesh(new THREE.TubeGeometry(cv, 2, 0.018, 10), copper)));
  P.forEach(p => g.add(M(new THREE.SphereGeometry(0.018, 10, 8), copper, [p.x, p.y, p.z])));
  // compressor + valve
  const compM = new THREE.MeshStandardMaterial({ color: 0x1c1e22, roughness: 0.4, metalness: 0.3, emissive: 0xff4a20, emissiveIntensity: 0 });
  const comp = M(new THREE.SphereGeometry(0.15, 32, 20), compM, [-0.76, 0.26, 0.0]); comp.scale.set(1, 1.15, 1); g.add(comp);
  g.add(M(new THREE.CylinderGeometry(0.17, 0.17, 0.04, 32), C.black, [-0.76, 0.1, 0]));
  const valveM = new THREE.MeshPhysicalMaterial({ color: 0xe0b24a, metalness: 1, roughness: 0.2, emissive: 0x58a6ff, emissiveIntensity: 0 });
  g.add(M(new THREE.CylinderGeometry(0.04, 0.04, 0.12, 20), valveM, [-0.62, 2.08, 0.0], [Math.PI / 2, 0, 0]));
  // cumulative lengths -> u for key points
  const lens = path.getCurveLengths(), total = path.getLength();
  const uAt = i => (i === 0 ? 0 : lens[i - 1] / total);
  const U = { evap0: uAt(K.evap0), evap1: uAt(K.evap1), comp: uAt(K.comp), cond0: uAt(K.cond0), cond1: uAt(K.cond1), valve: uAt(K.valve) };
  // particles
  const N = 160, inst = new THREE.InstancedMesh(new THREE.SphereGeometry(0.022, 10, 8), new THREE.MeshBasicMaterial({ toneMapped: false }), N);
  g.add(inst);
  const ICE = new THREE.Color(0x8fd8ff), GAS = new THREE.Color(0xd6ecff), HOT = new THREE.Color(0xff4a20), WARM = new THREE.Color(0xffb070);
  const col = new THREE.Color(), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3();
  const colorAt = u => {
    if (u < U.evap1) return col.copy(ICE).lerp(GAS, u / U.evap1);
    if (u < U.comp) return col.copy(GAS);
    if (u < U.cond0) return col.copy(HOT);
    if (u < U.cond1) return col.copy(HOT).lerp(WARM, (u - U.cond0) / (U.cond1 - U.cond0));
    if (u < U.valve) return col.copy(WARM);
    return col.copy(ICE);
  };
  g.flow = (t, speed = 0.06, show = 1) => {
    for (let i = 0; i < N; i++) {
      const u = (t * speed + i / N) % 1;
      const p = path.getPointAt(u);
      sc.setScalar(show); m4.compose(p, q, sc); inst.setMatrixAt(i, m4); inst.setColorAt(i, colorAt(u));
    }
    inst.instanceMatrix.needsUpdate = true; if (inst.instanceColor) inst.instanceColor.needsUpdate = true;
  };
  // heat blobs: inside (food -> evaporator) and outside (condenser -> room)
  const heatIn = [], heatOut = [];
  for (let i = 0; i < 16; i++) { const s1 = glowSprite(0xff7a30, 0.12); g.add(s1); heatIn.push([s1, food[i % food.length].position.clone(), r()]); }
  for (let i = 0; i < 26; i++) { const s2 = glowSprite(0xff5a20, 0.2); g.add(s2); heatOut.push([s2, V(-0.62, 0.5 + r() * 1.5, -0.4 + r() * 0.76), r()]); }
  g.heat = (t, inK = 1, outK = 1) => {
    heatIn.forEach(([s1, from, ph]) => { const k = (t * 0.45 + ph) % 1; const to = V(-0.1 + ph * 0.2, 1.75, -0.45); s1.position.lerpVectors(from, to, k).add(V(0, Math.sin(k * 9 + ph * 6) * 0.03, 0)); s1.material.opacity = inK * Math.sin(Math.PI * k); });
    heatOut.forEach(([s2, from, ph]) => { const k = (t * 0.35 + ph) % 1; s2.position.set(from.x - k * 0.9, from.y + k * 0.5, from.z + Math.sin(k * 7 + ph * 9) * 0.06); s2.material.opacity = outK * Math.sin(Math.PI * k) * 0.9; s2.scale.setScalar(0.15 + k * 0.25); });
  };
  g.mats = { compM, valveM }; g.U = U; g.path = path;
  g.flow(0, 0.06, 1); g.heat(0, 0, 0);
  return sh(g);
}

export function microwave() {
  const g = new THREE.Group();
  const body = new THREE.MeshPhysicalMaterial({ color: 0x2a2d33, roughness: 0.35, clearcoat: 0.6 });
  g.add(M(new THREE.BoxGeometry(1.2, 0.7, 0.8), body, [0, 0.35, 0]));
  g.add(M(new THREE.BoxGeometry(0.8, 0.5, 0.02), new THREE.MeshStandardMaterial({ color: 0xffd98a, emissive: 0xffb040, emissiveIntensity: 0.9 }), [-0.15, 0.36, 0.41]));
  g.add(M(new THREE.BoxGeometry(0.26, 0.55, 0.02), new THREE.MeshStandardMaterial({ color: 0x111316, roughness: 0.3 }), [0.42, 0.36, 0.41]));
  for (let i = 0; i < 6; i++) g.add(M(new THREE.CylinderGeometry(0.022, 0.022, 0.02, 16), new THREE.MeshStandardMaterial({ color: 0x9aa0a8 }), [0.36 + (i % 2) * 0.12, 0.52 - Math.floor(i / 2) * 0.1, 0.42], [Math.PI / 2, 0, 0]));
  const lcd = M(new THREE.BoxGeometry(0.18, 0.06, 0.01), new THREE.MeshBasicMaterial({ color: 0x58ffa0, toneMapped: false }), [0.42, 0.6, 0.425]); g.add(lcd);
  return sh(g);
}

export function arm() {
  const g = new THREE.Group();
  const skin = new THREE.MeshPhysicalMaterial({ color: 0xd9a07a, roughness: 0.55, sheen: 0.4 });
  const a = M(new THREE.CapsuleGeometry(0.28, 2.4, 12, 48), skin, [0, 0.9, 0], [0, 0, Math.PI / 2]); g.add(a);
  const water = new THREE.MeshPhysicalMaterial({ color: 0xbfe6ff, roughness: 0, transmission: 0.6, transparent: true, opacity: 0.8, clearcoat: 1 });
  const drops = [];
  let s = 8; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 26; i++) {
    const x = -1.0 + r() * 2.0, ang = (r() - 0.5) * 1.6;
    const d = M(new THREE.SphereGeometry(0.035 + r() * 0.03, 16, 12), water, [x, 0.9 + Math.cos(ang) * 0.28, Math.sin(ang) * 0.28]);
    d.scale.y = 0.6; g.add(d); drops.push([d, r()]);
  }
  const vapor = [];
  for (let i = 0; i < 26; i++) { const v = glowSprite(0xcfe8ff, 0.18); g.add(v); vapor.push([v, drops[i][0].position.clone(), r()]); }
  g.update = (t) => {
    drops.forEach(([d, ph]) => { const k = Math.max(0, 1 - t * (0.18 + ph * 0.15)); d.scale.set(k, k * 0.6, k); });
    vapor.forEach(([v, p, ph]) => { const k = (t * 0.5 + ph) % 1; v.position.set(p.x + Math.sin(k * 6 + ph) * 0.05, p.y + 0.05 + k * 0.8, p.z); v.material.opacity = Math.sin(Math.PI * k) * 0.6; });
  };
  return sh(g);
}

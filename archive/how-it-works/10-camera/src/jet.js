// Jet engine (turbofan) cutaway, airliner and fridge props. Engine axis = x, intake at +x.
import * as THREE from 'three';
import { paints } from './steam.js';
import { glowSprite } from './props.js';

const sh = o => { o.traverse(c => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } }); return o; };
const M = (g, m, p = [0, 0, 0], r = [0, 0, 0]) => { const o = new THREE.Mesh(g, m); o.position.set(...p); o.rotation.set(...r); return o; };
// tube along x between x0 (back) and x1 (front); half = only the far half (z < 0) so we can see inside
function tube(r0, r1, x0, x1, mat, half) {
  const g = half ? new THREE.CylinderGeometry(r1, r0, x1 - x0, 96, 1, true, Math.PI * 0.5, Math.PI) : new THREE.CylinderGeometry(r1, r0, x1 - x0, 96, 1, true);
  const m = M(g, mat, [(x0 + x1) / 2, 0, 0], [0, 0, -Math.PI / 2]);
  return m;
}
// a disc of n blades at x, hub radius rh, tip radius rt
function bladeRow(x, rh, rt, n, mat, twist = 0.5, chord = 0.08) {
  const g = new THREE.Group(); g.position.x = x;
  for (let i = 0; i < n; i++) {
    const h = new THREE.Group(); h.rotation.x = i / n * Math.PI * 2;
    const b = M(new THREE.BoxGeometry(chord * 0.25, rt - rh, chord), mat, [0, (rt + rh) / 2, 0], [0, twist, 0]);
    h.add(b); g.add(h);
  }
  g.add(M(new THREE.CylinderGeometry(rh, rh, chord * 1.2, 48), mat, [0, 0, 0], [0, 0, Math.PI / 2]));
  return g;
}

export function turbofan() {
  const C = paints(), g = new THREE.Group();
  const cowl = C.steelBright.clone(); cowl.side = THREE.DoubleSide;
  const inner = new THREE.MeshStandardMaterial({ color: 0x3a3f47, metalness: 0.6, roughness: 0.4, side: THREE.DoubleSide });
  const comp = new THREE.MeshPhysicalMaterial({ color: 0x9fb4cc, metalness: 1, roughness: 0.25 });
  const turb = new THREE.MeshPhysicalMaterial({ color: 0xc98a45, metalness: 1, roughness: 0.3 });
  const fanM = new THREE.MeshPhysicalMaterial({ color: 0x6c7480, metalness: 1, roughness: 0.2, clearcoat: 0.6 });
  // nacelle (outer) + core cowl, both cut open
  g.add(tube(0.98, 1.02, -0.4, 1.6, cowl, true));
  g.add(tube(0.95, 0.99, -0.4, 1.6, inner, true));
  g.add(M(new THREE.TorusGeometry(1.0, 0.05, 16, 96, Math.PI), C.steelBright, [1.6, 0, 0], [0, Math.PI / 2, Math.PI / 2]));
  g.add(tube(0.34, 0.5, -1.4, 0.9, inner, true));
  g.add(tube(0.36, 0.52, -1.4, 0.9, C.steelBright.clone(), true));
  // fan + spinner
  const fan = new THREE.Group(); g.add(fan);
  fan.add(bladeRow(1.3, 0.2, 0.93, 22, fanM, 0.7, 0.22));
  fan.add(M(new THREE.ConeGeometry(0.2, 0.42, 48), C.black, [1.6, 0, 0], [0, 0, -Math.PI / 2]));
  // compressor: 8 rows that get shorter (the air gets squeezed)
  const compG = new THREE.Group(); g.add(compG);
  for (let i = 0; i < 8; i++) { const x = 0.85 - i * 0.11, rt = 0.46 - i * 0.022; compG.add(bladeRow(x, 0.17 + i * 0.012, rt, 26, comp, 0.6, 0.06)); }
  // combustion chamber ring + flames
  const comb = M(new THREE.TorusGeometry(0.3, 0.07, 16, 64), new THREE.MeshStandardMaterial({ color: 0x5a3a2a, metalness: 0.5, roughness: 0.5 }), [-0.15, 0, 0], [0, Math.PI / 2, 0]); g.add(comb);
  const flames = [];
  for (let i = 0; i < 12; i++) { const a = Math.PI * (0.5 + i / 11); const s = glowSprite(i % 2 ? 0xff6a10 : 0xffb040, 0.25); s.position.set(-0.18, Math.sin(a) * 0.3, Math.cos(a) * 0.3); g.add(s); flames.push(s); }
  // turbine: 4 rows, gold
  const turbG = new THREE.Group(); g.add(turbG);
  for (let i = 0; i < 4; i++) turbG.add(bladeRow(-0.5 - i * 0.14, 0.18, 0.36 + i * 0.03, 30, turb, -0.6, 0.07));
  // shaft + exhaust plug
  const shaftM = new THREE.MeshStandardMaterial({ color: 0xb9c2cc, metalness: 0.9, roughness: 0.25, emissive: 0xF08A5D, emissiveIntensity: 0 });
  g.add(M(new THREE.CylinderGeometry(0.05, 0.05, 2.9, 24), shaftM, [0.1, 0, 0], [0, 0, Math.PI / 2]));
  g.add(M(new THREE.ConeGeometry(0.2, 0.55, 48), C.black, [-1.65, 0, 0], [0, 0, Math.PI / 2]));
  g.parts = { fan, compG, turbG, flames, shaftM };
  g.spin = (a) => { fan.rotation.x = a; compG.rotation.x = a * 1.6; turbG.rotation.x = a * 1.6; };
  return sh(g);
}

// air particles through the engine. mode: 'all' | 'core' | 'bypass'. returns {mesh, update(t, opts)}
export function airflow(n = 420, seed = 3) {
  let s = seed; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const geo = new THREE.SphereGeometry(0.018, 8, 6);
  const mat = new THREE.MeshBasicMaterial({ toneMapped: false });
  const mesh = new THREE.InstancedMesh(geo, mat, n);
  const P = []; for (let i = 0; i < n; i++) P.push({ off: r(), ang: Math.PI * (0.5 + r()), r0: Math.sqrt(r()) * 0.9, sp: 0.8 + r() * 0.4 });
  const m4 = new THREE.Matrix4(), col = new THREE.Color(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), pos = new THREE.Vector3();
  const COLD = new THREE.Color(0x7cc4ff), HOT = new THREE.Color(0xff7a20), WHITE = new THREE.Color(0xe9f3ff), BY = new THREE.Color(0x58a6ff);
  const update = (t, { mode = 'all', speed = 0.35, show = 1 } = {}) => {
    P.forEach((p, i) => {
      const core = p.r0 < 0.42;
      let vis = show > 0 && (mode === 'all' || (mode === 'core') === core);
      // u: 0 at x=2.4, 1 at far exit. core air slows in compressor (squeeze), speeds up after fire
      const u = ((t * speed * p.sp + p.off) % 1);
      let x, rad = p.r0, c = COLD, size = 1;
      if (!core) { x = 2.4 - u * 5.2; c = BY; }
      else {
        // piecewise: intake 2.4..0.9 fast, compressor 0.9..0 slow, combustor/turbine/exhaust fast
        if (u < 0.3) { x = 2.4 - (u / 0.3) * 1.5; }
        else if (u < 0.65) { const k = (u - 0.3) / 0.35; x = 0.9 - k * 0.95; rad = p.r0 * (1 - 0.45 * k); c = col.copy(COLD).lerp(WHITE, k); }
        else { const k = (u - 0.65) / 0.35; x = -0.05 - k * 3.6; rad = p.r0 * 0.55 * (1 + 0.6 * k); c = col.copy(HOT).lerp(new THREE.Color(0xff3a20), k); size = 1.2; }
        rad = Math.min(rad, 0.4);
      }
      if (x > 2.4 || x < -3.0) vis = false;
      pos.set(x, Math.sin(p.ang) * rad, Math.cos(p.ang) * rad);
      sc.setScalar(vis ? size * show : 0);
      m4.compose(pos, q, sc); mesh.setMatrixAt(i, m4); mesh.setColorAt(i, c);
    });
    mesh.instanceMatrix.needsUpdate = true; if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  };
  return { mesh, update };
}

// a simple twin-engine airliner, nose toward +x, wings along z
export function airliner() {
  const g = new THREE.Group();
  const white = new THREE.MeshPhysicalMaterial({ color: 0xf2f3f5, roughness: 0.35, clearcoat: 0.7 });
  const blue = new THREE.MeshPhysicalMaterial({ color: 0x2b3be5, roughness: 0.35, clearcoat: 0.7 });
  const grey = new THREE.MeshPhysicalMaterial({ color: 0xb8bfc8, metalness: 0.5, roughness: 0.35 });
  const dark = new THREE.MeshStandardMaterial({ color: 0x15171b, roughness: 0.3 });
  g.add(M(new THREE.CylinderGeometry(0.32, 0.32, 3.6, 48), white, [0, 0, 0], [0, 0, Math.PI / 2]));
  const nose = M(new THREE.SphereGeometry(0.32, 48, 24), white, [1.8, 0, 0]); nose.scale.set(1.4, 1, 1); g.add(nose);
  g.add(M(new THREE.ConeGeometry(0.32, 1.2, 48), white, [-2.4, 0.08, 0], [0, 0, Math.PI / 2]));
  g.add(M(new THREE.BoxGeometry(3.4, 0.05, 0.66), blue, [-0.2, -0.05, 0.0], [0, 0, 0])); // belly stripe hidden inside fuselage
  for (const z of [0.33, -0.33]) g.add(M(new THREE.BoxGeometry(3.6, 0.06, 0.012), blue, [0, -0.02, z]));
  for (let i = 0; i < 14; i++) for (const z of [0.318, -0.318]) g.add(M(new THREE.BoxGeometry(0.06, 0.07, 0.01), dark, [1.2 - i * 0.2, 0.1, z]));
  g.add(M(new THREE.BoxGeometry(0.22, 0.1, 0.5), dark, [2.05, 0.12, 0], [0, 0, -0.5]));
  // wings (swept)
  for (const sd of [1, -1]) {
    const w = new THREE.Shape(); w.moveTo(0.5, 0); w.lineTo(-0.5, 0); w.lineTo(-1.2, 2.6); w.lineTo(-0.9, 2.6); w.lineTo(0.5, 0);
    const wing = M(new THREE.ExtrudeGeometry(w, { depth: 0.05, bevelEnabled: false }), grey, [0, -0.18, 0], [-Math.PI / 2 * sd, 0, 0]);
    g.add(wing);
    const ts = new THREE.Shape(); ts.moveTo(0.1, 0); ts.lineTo(-0.35, 0); ts.lineTo(-0.6, 0.9); ts.lineTo(-0.4, 0.9); ts.lineTo(0.1, 0);
    g.add(M(new THREE.ExtrudeGeometry(ts, { depth: 0.04, bevelEnabled: false }), grey, [-2.3, 0.1, 0], [-Math.PI / 2 * sd, 0, 0]));
  }
  const fin = new THREE.Shape(); fin.moveTo(0.2, 0); fin.lineTo(-0.5, 0); fin.lineTo(-0.85, 1.0); fin.lineTo(-0.5, 1.0); fin.lineTo(0.2, 0);
  g.add(M(new THREE.ExtrudeGeometry(fin, { depth: 0.04, bevelEnabled: false }), blue, [-2.1, 0.25, -0.02]));
  // engines under the wings
  g.engines = [];
  for (const z of [1.0, -1.0]) {
    const e = new THREE.Group(); e.position.set(0.15, -0.42, z); g.add(e);
    e.add(M(new THREE.CylinderGeometry(0.21, 0.18, 0.75, 48, 1, true), grey, [0, 0, 0], [0, 0, Math.PI / 2]));
    e.add(M(new THREE.TorusGeometry(0.21, 0.025, 12, 48), white, [0.37, 0, 0], [0, Math.PI / 2, 0]));
    const fan = new THREE.Group(); fan.position.x = 0.3; e.add(fan);
    for (let i = 0; i < 18; i++) { const h = new THREE.Group(); h.rotation.x = i / 18 * Math.PI * 2; h.add(M(new THREE.BoxGeometry(0.01, 0.16, 0.05), dark, [0, 0.11, 0], [0, 0.6, 0])); fan.add(h); }
    fan.add(M(new THREE.ConeGeometry(0.05, 0.12, 24), dark, [0.06, 0, 0], [0, 0, -Math.PI / 2]));
    e.add(M(new THREE.BoxGeometry(0.4, 0.2, 0.04), grey, [0.05, 0.2, 0]));
    e.fan = fan; g.engines.push(e);
  }
  return sh(g);
}

export function fridge() {
  const g = new THREE.Group();
  const body = new THREE.MeshPhysicalMaterial({ color: 0xe9ecef, roughness: 0.3, clearcoat: 0.6 });
  const dark = new THREE.MeshStandardMaterial({ color: 0x1c1e22, roughness: 0.4 });
  const steel = paints().steelBright;
  g.add(M(new THREE.BoxGeometry(1.1, 2.2, 1.0), body, [0, 1.1, 0]));
  g.add(M(new THREE.BoxGeometry(1.0, 2.1, 0.02), new THREE.MeshStandardMaterial({ color: 0xcfe8ff, emissive: 0x9fd0ff, emissiveIntensity: 0.6 }), [0, 1.1, 0.49]));
  const door = new THREE.Group(); door.position.set(0.55, 0, 0.5); g.add(door);
  door.add(M(new THREE.BoxGeometry(1.1, 1.45, 0.08), body, [-0.55, 0.78, 0.04]));
  door.add(M(new THREE.BoxGeometry(0.05, 0.5, 0.05), steel, [-0.98, 0.95, 0.12]));
  const top = M(new THREE.BoxGeometry(1.1, 0.7, 0.08), body, [0, 1.84, 0.54]); g.add(top);
  g.add(M(new THREE.BoxGeometry(0.05, 0.3, 0.05), steel, [-0.43, 1.84, 0.62]));
  g.add(M(new THREE.BoxGeometry(1.12, 0.02, 0.1), dark, [0, 1.48, 0.55]));
  g.door = door;
  return sh(g);
}

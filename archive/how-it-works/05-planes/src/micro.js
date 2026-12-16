// Microwave cutaway, wave rays, water molecules, door mesh and a food cross-section.
import * as THREE from 'three';
import { paints } from './steam.js';
import { glowSprite } from './props.js';

const sh = o => { o.traverse(c => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } }); return o; };
const M = (g, m, p = [0, 0, 0], r = [0, 0, 0]) => { const o = new THREE.Mesh(g, m); o.position.set(...p); o.rotation.set(...r); return o; };
const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const CAV = { x0: -0.6, x1: 0.22, y0: 0.06, y1: 0.58, z0: -0.36, z1: 0.36 }; // cooking cavity

// cut-away microwave: top + front removed, so we look down into the cavity and the electronics bay
export function microCut() {
  const C = paints(), g = new THREE.Group();
  const caseM = new THREE.MeshPhysicalMaterial({ color: 0x2a2d33, roughness: 0.35, clearcoat: 0.6, side: THREE.DoubleSide });
  const cavM = new THREE.MeshStandardMaterial({ color: 0xd8dde3, metalness: 0.7, roughness: 0.35, side: THREE.DoubleSide });
  const { x0, x1, y0, y1, z0, z1 } = CAV;
  g.add(M(new THREE.BoxGeometry(1.24, 0.04, 0.8), caseM, [0, 0.02, 0]));            // base
  g.add(M(new THREE.BoxGeometry(0.04, 0.62, 0.8), caseM, [-0.64, 0.33, 0]));         // left
  g.add(M(new THREE.BoxGeometry(0.04, 0.62, 0.8), caseM, [0.64, 0.33, 0]));          // right
  g.add(M(new THREE.BoxGeometry(1.24, 0.62, 0.04), caseM, [0, 0.33, -0.42]));        // back
  // cavity walls (floor, back, left, right divider)
  g.add(M(new THREE.PlaneGeometry(x1 - x0, z1 - z0), cavM, [(x0 + x1) / 2, y0, 0], [-Math.PI / 2, 0, 0]));
  g.add(M(new THREE.PlaneGeometry(x1 - x0, y1 - y0), cavM, [(x0 + x1) / 2, (y0 + y1) / 2, z0]));
  g.add(M(new THREE.PlaneGeometry(z1 - z0, y1 - y0), cavM, [x0, (y0 + y1) / 2, 0], [0, Math.PI / 2, 0]));
  g.add(M(new THREE.PlaneGeometry(z1 - z0, y1 - y0), cavM, [x1, (y0 + y1) / 2, 0], [0, -Math.PI / 2, 0]));
  // the cut edge of the top, as a thin frame
  for (const [w, d, x, z] of [[1.24, 0.04, 0, -0.4], [1.24, 0.04, 0, 0.4], [0.04, 0.8, -0.62, 0], [0.04, 0.8, 0.62, 0]]) g.add(M(new THREE.BoxGeometry(w, 0.02, d), new THREE.MeshStandardMaterial({ color: 0xF08A5D }), [x, 0.64, z]));
  // turntable + bowl of soup
  const plate = new THREE.Group(); plate.position.set((x0 + x1) / 2, y0 + 0.02, 0); g.add(plate);
  plate.add(M(new THREE.CylinderGeometry(0.3, 0.3, 0.015, 64), new THREE.MeshPhysicalMaterial({ color: 0xe6f2ff, roughness: 0.05, transparent: true, opacity: 0.55, clearcoat: 1 })));
  plate.add(M(new THREE.SphereGeometry(0.15, 48, 16, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), new THREE.MeshPhysicalMaterial({ color: 0xf6f1e8, roughness: 0.3, clearcoat: 0.6, side: THREE.DoubleSide }), [0.06, 0.15, 0.02]));
  const soupM = new THREE.MeshStandardMaterial({ color: 0xe8a33d, roughness: 0.4, emissive: 0xff3a10, emissiveIntensity: 0 });
  plate.add(M(new THREE.CircleGeometry(0.14, 48), soupM, [0.06, 0.12, 0.02], [-Math.PI / 2, 0, 0]));
  // electronics bay on the right: magnetron + waveguide into the cavity wall
  const mag = new THREE.Group(); mag.position.set(0.43, 0.3, -0.05); g.add(mag);
  mag.add(M(new THREE.BoxGeometry(0.2, 0.2, 0.2), new THREE.MeshStandardMaterial({ color: 0x9aa0a8, metalness: 0.8, roughness: 0.3 })));
  for (let i = 0; i < 8; i++) mag.add(M(new THREE.BoxGeometry(0.24, 0.006, 0.24), new THREE.MeshStandardMaterial({ color: 0xb8bec6, metalness: 0.8, roughness: 0.3 }), [0, -0.09 + i * 0.026, 0]));
  const magCore = new THREE.MeshStandardMaterial({ color: 0xc8794a, metalness: 1, roughness: 0.3, emissive: 0xff7a30, emissiveIntensity: 0 });
  mag.add(M(new THREE.CylinderGeometry(0.05, 0.05, 0.1, 24), magCore, [0, 0.14, 0]));
  g.add(M(new THREE.BoxGeometry(0.22, 0.1, 0.12), new THREE.MeshStandardMaterial({ color: 0x9aa0a8, metalness: 0.8, roughness: 0.3 }), [0.32, 0.47, -0.05])); // waveguide
  g.add(M(new THREE.BoxGeometry(0.12, 0.18, 0.18), new THREE.MeshStandardMaterial({ color: 0x24282e, roughness: 0.6 }), [0.48, 0.12, 0.2])); // transformer
  g.add(M(new THREE.BoxGeometry(0.03, 0.56, 0.02), new THREE.MeshStandardMaterial({ color: 0x111316 }), [0.43, 0.33, 0.4])); // panel edge
  g.parts = { plate, soupM, magCore };
  return sh(g);
}

// wavy rays bouncing inside the cavity from the waveguide port. update(t, k) grows/advances them
export function waveRays(n = 6, seed = 5) {
  let s = seed; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const g = new THREE.Group(), rays = [];
  const { x0, x1, y0, y1, z0, z1 } = CAV;
  for (let i = 0; i < n; i++) {
    // bounce path
    const pts = [V(x1 - 0.01, 0.47, -0.05)], d = V(-1, -0.3 - r() * 0.5, (r() - 0.5) * 1.6).normalize();
    let p = pts[0].clone(), len = 0;
    while (len < 6) {
      const tx = d.x < 0 ? (x0 - p.x) / d.x : (x1 - p.x) / d.x, ty = d.y < 0 ? (y0 - p.y) / d.y : (y1 - p.y) / d.y, tz = d.z < 0 ? (z0 - p.z) / d.z : (z1 - p.z) / d.z;
      const tt = Math.min(tx, ty, tz); p = p.clone().addScaledVector(d, tt); pts.push(p); len += tt;
      if (tt === tx) d.x *= -1; else if (tt === ty) d.y *= -1; else d.z *= -1;
    }
    const curve = new THREE.CurvePath(); for (let j = 0; j < pts.length - 1; j++) curve.add(new THREE.LineCurve3(pts[j], pts[j + 1]));
    const N = 600, geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 3), 3));
    const line = new THREE.Line(geo, new THREE.LineBasicMaterial({ color: i % 2 ? 0xff6a8a : 0xffa0b8, transparent: true, toneMapped: false }));
    g.add(line); rays.push({ curve, line, N, ph: r() * 6 });
  }
  const up = V(0, 1, 0), tmp = V(0, 0, 0);
  g.update = (t, k = 1, lenK = 1) => {
    rays.forEach(({ curve, line, N, ph }) => {
      const L = curve.getLength(), head = Math.min(1, t * 0.35) * lenK, a = line.geometry.attributes.position;
      for (let j = 0; j < N; j++) {
        const u = head * j / (N - 1);
        const p = curve.getPointAt(Math.min(1, u)), tg = curve.getTangentAt(Math.min(1, u));
        const side = tmp.crossVectors(tg, up).normalize();
        if (side.lengthSq() < 0.01) side.set(1, 0, 0);
        const w = Math.sin(u * L * 52 - t * 18 + ph) * 0.018;
        a.setXYZ(j, p.x + side.x * w, p.y + Math.cos(u * L * 52 - t * 18 + ph) * 0.006 + side.y * w, p.z + side.z * w);
      }
      a.needsUpdate = true; line.material.opacity = k;
    });
  };
  return g;
}

// a water molecule: O (red) + two H (white) at 104.5 degrees
export function water() {
  const g = new THREE.Group();
  const O = new THREE.MeshPhysicalMaterial({ color: 0xe0392f, roughness: 0.25, clearcoat: 1, emissive: 0xff3a10, emissiveIntensity: 0 });
  const H = new THREE.MeshPhysicalMaterial({ color: 0xf4f6fa, roughness: 0.25, clearcoat: 1, emissive: 0xff5a20, emissiveIntensity: 0 });
  g.add(M(new THREE.SphereGeometry(0.22, 32, 24), O));
  for (const s of [1, -1]) { const a = (104.5 / 2) * Math.PI / 180 * s; g.add(M(new THREE.SphereGeometry(0.14, 32, 24), H, [Math.sin(a) * 0.27, -Math.cos(a) * 0.27, 0])); }
  g.mats = [O, H];
  return sh(g);
}

// door mesh: a metal plate with a grid of small holes (shown as dark discs)
export function doorMesh() {
  const g = new THREE.Group();
  g.add(M(new THREE.BoxGeometry(2.4, 1.8, 0.03), new THREE.MeshStandardMaterial({ color: 0x8a9099, metalness: 0.8, roughness: 0.35 })));
  const hole = new THREE.CircleGeometry(0.018, 12), hm = new THREE.MeshBasicMaterial({ color: 0x0b0c0e });
  const inst = new THREE.InstancedMesh(hole, hm, 46 * 34), m4 = new THREE.Matrix4();
  let k = 0; for (let i = 0; i < 46; i++) for (let j = 0; j < 34; j++) { m4.makeTranslation(-1.13 + i * 0.05 + (j % 2) * 0.025, -0.84 + j * 0.05, 0.017); inst.setMatrixAt(k++, m4); }
  g.add(inst);
  return sh(g);
}

// food cut in half: concentric rings on the cut face heat from the outside in. heat(t) 0..1
export function foodSection() {
  const g = new THREE.Group();
  const outer = new THREE.MeshStandardMaterial({ color: 0xc98a45, roughness: 0.6 });
  g.add(M(new THREE.CylinderGeometry(0.8, 0.8, 0.5, 64), outer, [0, 0, -0.25], [Math.PI / 2, 0, 0]));
  const rings = [];
  for (let i = 0; i < 8; i++) {
    const r0 = 0.8 - (i + 1) * 0.1, r1 = 0.8 - i * 0.1;
    const m = new THREE.MeshStandardMaterial({ color: 0x6aa0d8, roughness: 0.6, side: THREE.DoubleSide });
    const ring = M(new THREE.RingGeometry(Math.max(0.001, r0), r1, 64), m, [0, 0, 0.001]);
    g.add(ring); rings.push(m);
  }
  const COLD = new THREE.Color(0x6aa0d8), HOT = new THREE.Color(0xff4a20), c = new THREE.Color();
  g.heat = (t) => rings.forEach((m, i) => { const k = Math.max(0, Math.min(1, t * 2.2 - i * 0.22 * (i < 2 ? 0.3 : 1))); m.color.copy(c.copy(COLD).lerp(HOT, k)); });
  g.heat(0);
  return sh(g);
}

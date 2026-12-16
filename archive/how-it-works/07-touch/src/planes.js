// Wing section + airflow, arrows, runway, satellite + globe.
import * as THREE from 'three';
import { paints } from './steam.js';
import { glowSprite } from './props.js';

const sh = o => { o.traverse(c => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } }); return o; };
const M = (g, m, p = [0, 0, 0], r = [0, 0, 0]) => { const o = new THREE.Mesh(g, m); o.position.set(...p); o.rotation.set(...r); return o; };
const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const AOA = 6 * Math.PI / 180;

// NACA 2412-style airfoil, chord 2 (x -1..1). returns upper/lower y in wing frame
function foil(x) {
  const xi = (x + 1) / 2, t = 0.12, m = 0.02, p = 0.4;
  const yt = 5 * t * (0.2969 * Math.sqrt(Math.max(0, xi)) - 0.126 * xi - 0.3516 * xi ** 2 + 0.2843 * xi ** 3 - 0.1015 * xi ** 4) * 2;
  const yc = (xi < p ? m / p ** 2 * (2 * p * xi - xi ** 2) : m / (1 - p) ** 2 * (1 - 2 * p + 2 * p * xi - xi ** 2)) * 2 * 2.2;
  return [yc + yt, yc - yt];
}
// world y of the pitched wing surfaces at world x (wing pitched nose-up by AOA about its middle)
export const surf = x => { const [u, l] = foil(x); return [u - x * Math.sin(AOA), l - x * Math.sin(AOA)]; };

export function wingSection(span = 2.4) {
  const s = new THREE.Shape(), N = 60;
  for (let i = 0; i <= N; i++) { const x = 1 - 2 * i / N; s[i ? 'lineTo' : 'moveTo'](x, foil(x)[0]); }
  for (let i = 1; i <= N; i++) { const x = -1 + 2 * i / N; s.lineTo(x, foil(x)[1]); }
  const geo = new THREE.ExtrudeGeometry(s, { depth: span, bevelEnabled: false, curveSegments: 4 }); geo.translate(0, 0, -span);
  const g = new THREE.Group();
  const w = new THREE.Mesh(geo, new THREE.MeshPhysicalMaterial({ color: 0xd4d9df, metalness: 0.5, roughness: 0.3, clearcoat: 0.6 })); g.add(w);
  const face = new THREE.Mesh(new THREE.ShapeGeometry(s), new THREE.MeshStandardMaterial({ color: 0xF08A5D, roughness: 0.6 })); face.position.z = 0.002; g.add(face);
  g.rotation.z = -AOA;
  return sh(g);
}

// streamline particles around the wing (z just in front of the cut face)
export function flow({ lines = 16, per = 30, seed = 2 } = {}) {
  const streams = [];
  for (let i = 0; i < lines; i++) {
    const y0 = -1.35 + i * (2.7 / (lines - 1)); if (Math.abs(y0) < 0.18) continue;
    const xs = [], ys = [], ts = []; let T = 0;
    for (let k = 0; k <= 300; k++) {
      const x = -3.2 + k * 6.4 / 300;
      const win = Math.exp(-(((x) / 1.1) ** 4));
      const [u, l] = x > -1 && x < 1 ? surf(x) : [0, 0];
      const near = Math.exp(-Math.abs(y0) * 1.7);
      const dw = -0.5 * Math.exp(-Math.abs(y0) * 0.8) * (1 / (1 + Math.exp(-(x - 0.3) * 2.2)));
      let y = y0 + dw + (y0 > 0 ? Math.max(0, u) * near * win * 1.1 + 0.05 * near * win : Math.min(0, l) * near * win * 0.8);
      const sp = y0 > 0 ? 1 + 0.9 * near * win : 1 - 0.25 * near * win;
      if (k) T += Math.hypot(x - xs[k - 1], y - ys[k - 1]) / sp;
      xs.push(x); ys.push(y); ts.push(T);
    }
    streams.push({ y0, xs, ys, ts, T });
  }
  const n = streams.length * per;
  const inst = new THREE.InstancedMesh(new THREE.SphereGeometry(0.022, 10, 8), new THREE.MeshBasicMaterial({ toneMapped: false }), n);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), p = new THREE.Vector3(), col = new THREE.Color();
  const W = new THREE.Color(0xdfe9f5), FAST = new THREE.Color(0x58a6ff), SLOW = new THREE.Color(0xff6a4a);
  const at = (s, tau) => { let lo = 0, hi = s.ts.length - 1; while (hi - lo > 1) { const mid = (lo + hi) >> 1; if (s.ts[mid] < tau) lo = mid; else hi = mid; } const k = (tau - s.ts[lo]) / Math.max(1e-6, s.ts[hi] - s.ts[lo]); return [s.xs[lo] + (s.xs[hi] - s.xs[lo]) * k, s.ys[lo] + (s.ys[hi] - s.ys[lo]) * k]; };
  const g = new THREE.Group(); g.add(inst);
  const lm = new THREE.LineBasicMaterial({ color: 0x9fb4cc, transparent: true, opacity: 0.22 });
  streams.forEach(s => g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(s.xs.map((x, k) => new THREE.Vector3(x, s.ys[k], 0.03))), lm)));
  g.update = (t, { speed = 1.2, tint = 0, show = 1, only = null } = {}) => {
    lm.opacity = 0.22 * show;
    let i = 0;
    streams.forEach(s => per && [...Array(per)].forEach((_, j) => {
      const tau = ((t * speed + j / per * s.T) % s.T + s.T) % s.T;
      const [x, y] = at(s, tau);
      const vis = show > 0 && (!only || (only === 'top' ? s.y0 > 0 : s.y0 < 0));
      p.set(x, y, 0.05); sc.setScalar(vis ? show : 0); m4.compose(p, q, sc); inst.setMatrixAt(i, m4);
      inst.setColorAt(i, col.copy(W).lerp(s.y0 > 0 ? FAST : SLOW, tint * Math.exp(-Math.abs(s.y0) * 0.9) * Math.exp(-((x / 1.4) ** 2))));
      i++;
    }));
    inst.instanceMatrix.needsUpdate = true; if (inst.instanceColor) inst.instanceColor.needsUpdate = true;
  };
  g.streams = streams; g.at = at;
  return g;
}

// a flat arrow along +y (scale.y = length)
export function arrow(color = 0xF08A5D, w = 0.06) {
  const g = new THREE.Group(), m = new THREE.MeshBasicMaterial({ color, toneMapped: false, transparent: true });
  const shaft = M(new THREE.CylinderGeometry(w, w, 1, 16), m, [0, 0.5, 0]); g.add(shaft);
  const head = M(new THREE.ConeGeometry(w * 2.6, w * 5, 24), m, [0, 1, 0]); g.add(head);
  g.setLen = L => { shaft.scale.y = Math.max(0.001, L - w * 4); shaft.position.y = shaft.scale.y / 2; head.position.y = shaft.scale.y + w * 2.5; };
  g.mat = m;
  return g;
}

export function runway(len = 80) {
  const g = new THREE.Group();
  g.add(M(new THREE.BoxGeometry(len, 0.02, 3), new THREE.MeshStandardMaterial({ color: 0x2a2c31, roughness: 0.9 }), [0, 0.01, 0]));
  const dm = new THREE.MeshBasicMaterial({ color: 0xe9e6e1 });
  for (let x = -len / 2; x < len / 2; x += 3) g.add(M(new THREE.BoxGeometry(1.4, 0.025, 0.12), dm, [x, 0.012, 0]));
  for (const z of [1.35, -1.35]) g.add(M(new THREE.BoxGeometry(len, 0.025, 0.06), dm, [0, 0.012, z]));
  for (let x = -len / 2; x < len / 2; x += 4) for (const z of [1.6, -1.6]) { const l = glowSprite(0xffd28a, 0.18); l.position.set(x, 0.05, z); g.add(l); }
  return g;
}

export function globe() {
  const g = new THREE.Group();
  g.add(new THREE.Mesh(new THREE.SphereGeometry(1, 64, 48), new THREE.MeshPhysicalMaterial({ color: 0x1f4fb8, roughness: 0.5, clearcoat: 0.6 })));
  const lm = new THREE.LineBasicMaterial({ color: 0x8fb6ff, transparent: true, opacity: 0.35 });
  for (let i = -2; i <= 2; i++) { const r = Math.cos(i * 0.5), y = Math.sin(i * 0.5); const c = new THREE.EllipseCurve(0, 0, r * 1.002, r * 1.002); const l = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(c.getPoints(96)), lm); l.rotation.x = Math.PI / 2; l.position.y = y; g.add(l); }
  for (let i = 0; i < 6; i++) { const c = new THREE.EllipseCurve(0, 0, 1.002, 1.002); const l = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(c.getPoints(96)), lm); l.rotation.y = i * Math.PI / 6; g.add(l); }
  return sh(g);
}
export function satellite() {
  const C = paints(), g = new THREE.Group();
  g.add(M(new THREE.BoxGeometry(0.22, 0.22, 0.3), new THREE.MeshPhysicalMaterial({ color: 0xe0b24a, metalness: 1, roughness: 0.3 })));
  const pm = new THREE.MeshPhysicalMaterial({ color: 0x1b2a6b, metalness: 0.6, roughness: 0.25, clearcoat: 1 });
  for (const s of [1, -1]) { g.add(M(new THREE.BoxGeometry(0.62, 0.01, 0.22), pm, [s * 0.45, 0, 0])); g.add(M(new THREE.CylinderGeometry(0.01, 0.01, 0.16, 8), C.steel, [s * 0.13, 0, 0], [0, 0, Math.PI / 2])); }
  g.add(M(new THREE.ConeGeometry(0.07, 0.1, 24, 1, true), C.steelBright, [0, -0.16, 0], [Math.PI, 0, 0]));
  return sh(g);
}

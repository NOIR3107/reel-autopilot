// X-ray toilet: see-through ceramic, tank water, flapper, float, bowl water and the S-shaped trapway (siphon).
import * as THREE from 'three';
import { glowSprite } from './props.js';

const M = (g, m, p = [0, 0, 0], r = [0, 0, 0]) => { const o = new THREE.Mesh(g, m); o.position.set(...p); o.rotation.set(...r); return o; };
const V = (x, y, z = 0) => new THREE.Vector3(x, y, z);
// trapway from the bowl outlet, up over the weir, down into the floor drain
export const TRAP = new THREE.CatmullRomCurve3([V(0.32, 0.5), V(0.18, 0.46), V(0.08, 0.62), V(0.02, 0.8), V(-0.08, 0.84), V(-0.16, 0.72), V(-0.2, 0.45), V(-0.2, 0.15), V(-0.2, -0.25)]);
export const WEIR = 0.24; // u along TRAP where the top of the bend is

export function xrayToilet() {
  const g = new THREE.Group();
  const glass = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.15, transparent: true, opacity: 0.16, depthWrite: false, side: THREE.DoubleSide });
  const edge = new THREE.LineBasicMaterial({ color: 0xdfe6ee, transparent: true, opacity: 0.55 });
  const water = new THREE.MeshPhysicalMaterial({ color: 0x3aa0ff, roughness: 0.05, transparent: true, opacity: 0.75, clearcoat: 1 });
  const add = (geo, p, r) => { const m = M(geo, glass, p, r); g.add(m); const l = new THREE.LineSegments(new THREE.EdgesGeometry(geo, 30), edge); l.position.copy(m.position); l.rotation.copy(m.rotation); g.add(l); return m; };
  // tank
  add(new THREE.BoxGeometry(0.62, 0.62, 0.5), [-0.62, 1.42, 0]);
  add(new THREE.BoxGeometry(0.66, 0.04, 0.54), [-0.62, 1.75, 0]);
  const tankW = M(new THREE.BoxGeometry(0.58, 1, 0.46), water, [-0.62, 1.12, 0]); g.add(tankW);
  // flush valve + flapper
  g.add(M(new THREE.CylinderGeometry(0.06, 0.06, 0.06, 24), new THREE.MeshStandardMaterial({ color: 0x9aa0a8, metalness: 0.8, roughness: 0.3 }), [-0.5, 1.14, 0]));
  const flapHinge = new THREE.Group(); flapHinge.position.set(-0.58, 1.18, 0); g.add(flapHinge);
  flapHinge.add(M(new THREE.CylinderGeometry(0.075, 0.075, 0.025, 24), new THREE.MeshStandardMaterial({ color: 0xe0392f, roughness: 0.6 }), [0.08, 0, 0]));
  const chain = M(new THREE.CylinderGeometry(0.004, 0.004, 0.42, 6), new THREE.MeshStandardMaterial({ color: 0x9aa0a8 }), [-0.5, 1.42, 0]); g.add(chain);
  const handle = M(new THREE.BoxGeometry(0.14, 0.025, 0.04), new THREE.MeshStandardMaterial({ color: 0xc9ced6, metalness: 0.9, roughness: 0.2 }), [-0.38, 1.66, 0.27]); g.add(handle);
  // fill valve + float
  g.add(M(new THREE.CylinderGeometry(0.025, 0.025, 0.5, 16), new THREE.MeshStandardMaterial({ color: 0x6b6f94 }), [-0.84, 1.37, 0]));
  const floatArm = new THREE.Group(); floatArm.position.set(-0.84, 1.55, 0); g.add(floatArm);
  floatArm.add(M(new THREE.CylinderGeometry(0.008, 0.008, 0.26, 8), new THREE.MeshStandardMaterial({ color: 0x9aa0a8 }), [0.13, 0, 0], [0, 0, Math.PI / 2]));
  floatArm.add(M(new THREE.SphereGeometry(0.06, 24, 16), new THREE.MeshStandardMaterial({ color: 0xF08A5D, roughness: 0.4 }), [0.26, 0, 0]));
  // tank -> bowl channel and the bowl
  add(new THREE.CylinderGeometry(0.05, 0.05, 0.3, 20), [-0.4, 1.0, 0], [0, 0, 0.9]);
  const bowlGeo = new THREE.SphereGeometry(0.42, 48, 24, 0, Math.PI * 2, Math.PI * 0.5, Math.PI * 0.42); bowlGeo.scale(1, 1.1, 0.85);
  add(bowlGeo, [0.42, 0.98, 0]);
  add(new THREE.TorusGeometry(0.42, 0.03, 12, 48), [0.42, 0.98, 0], [Math.PI / 2, 0, 0]).scale.set(1, 0.85, 1);
  const bowlClip = new THREE.Plane(new THREE.Vector3(0, -1, 0), 0.9); const bowlWM = water.clone(); bowlWM.clippingPlanes = [bowlClip];
  const bowlW = M(new THREE.SphereGeometry(0.4, 48, 24, 0, Math.PI * 2, Math.PI * 0.5, Math.PI * 0.5), bowlWM, [0.42, 0.98, 0]); bowlW.scale.set(1, 1.1, 0.83); g.add(bowlW);
  const bowlTop = M(new THREE.CircleGeometry(1, 48), water, [0.42, 0.7, 0], [-Math.PI / 2, 0, 0]); g.add(bowlTop);
  // trapway (glass) + its water (rebuilt as it fills)
  add(new THREE.TubeGeometry(TRAP, 80, 0.075, 16, false), [0, 0, 0]);
  g.add(M(new THREE.BoxGeometry(1.6, 0.04, 0.7), new THREE.MeshStandardMaterial({ color: 0x2a2c31, roughness: 0.9 }), [0.0, -0.02, 0]));
  let trapW = null;
  const setTrap = (u0, u1) => {
    if (trapW) { g.remove(trapW); trapW.geometry.dispose(); trapW = null; }
    if (u1 - u0 < 0.01) return;
    const pts = []; for (let i = 0; i <= 40; i++) pts.push(TRAP.getPointAt(u0 + (u1 - u0) * i / 40));
    trapW = M(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 60, 0.066, 12, false), water); g.add(trapW);
  };
  // particles: falling water (tank -> bowl), siphon (trap -> drain), air bubbles, refill spray, sewer gas
  const mk = (n, col, size) => [...Array(n)].map(() => { const s = glowSprite(col, size); g.add(s); s.visible = false; return s; });
  const fall = mk(18, 0x7cc4ff, 0.07), sip = mk(26, 0x7cc4ff, 0.07), air = mk(10, 0xffffff, 0.06), spray = mk(10, 0xbfe6ff, 0.05), gas = mk(12, 0x9bd65b, 0.12);
  g.set = ({ tank = 1, bowl = 0.55, trap = [0, WEIR * 0.85], flap = 0, handleK = 0, t = 0, falling = 0, siphon = 0, bubbles = 0, refill = 0, sewer = 0 }) => {
    tankW.scale.y = Math.max(0.01, tank * 0.5); tankW.position.y = 1.13 + tank * 0.25;
    floatArm.rotation.z = -0.5 + tank * 0.5;
    flapHinge.rotation.z = flap * 1.1; chain.scale.y = 1 - flap * 0.25;
    handle.rotation.z = -handleK * 0.5;
    const lvl = 0.62 + bowl * 0.3; bowlTop.position.y = lvl; const rr = Math.sqrt(Math.max(0.001, 0.4 ** 2 - (lvl - 0.98) ** 2)) * 0.98; bowlTop.scale.set(rr, rr * 0.83, 1);
    bowlClip.constant = lvl; // world y == local y (the toilet only turns about y)
    bowlW.visible = bowl > 0.02; bowlTop.visible = bowl > 0.02;
    setTrap(trap[0], trap[1]);
    const P = (arr, on, fn) => arr.forEach((s, i) => { s.visible = on > 0; if (on > 0) { fn(s, i, ((t * 1.5 + i / arr.length) % 1)); s.material.opacity = on; } });
    P(fall, falling, (s, i, k) => s.position.set(-0.5 + k * 0.55 + Math.sin(i) * 0.03, 1.1 - k * 0.3 + Math.cos(i * 3) * 0.02, Math.sin(i * 2) * 0.12));
    P(sip, siphon, (s, i, k) => s.position.copy(TRAP.getPointAt(Math.min(1, k))).add(V(0, 0, Math.sin(i * 2) * 0.03)));
    P(air, bubbles, (s, i, k) => s.position.copy(TRAP.getPointAt(Math.max(0, 0.05 + (1 - k) * 0.25))).add(V(Math.sin(i) * 0.02, 0.03, 0)));
    P(spray, refill, (s, i, k) => s.position.set(-0.84 + Math.sin(i) * 0.05, 1.6 - k * 0.4, Math.cos(i) * 0.05));
    P(gas, sewer, (s, i, k) => s.position.set(-0.2 + Math.sin(i * 2 + t) * 0.03, -0.25 + k * 0.6, Math.cos(i) * 0.03));
    gas.forEach(s => { if (s.position.y > 0.3) s.material.opacity = 0; });
  };
  g.set({});
  return g;
}

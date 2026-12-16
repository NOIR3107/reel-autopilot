import * as THREE from 'three';
import { glowSprite } from './props.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { airliner } from './jet.js';
import { microwave } from './fridge.js';
import { microCut, waveRays, water, doorMesh, foodSection, CAV } from './micro.js';

export const DURATION = 51.84;
export const CAPTIONS = [
  [0.00, 'Your microwave heats'], [1.28, 'food by making'], [2.24, 'water dance'], [3.36, "Here's how a microwave"], [4.80, 'works'],
  [5.44, 'Inside'], [6.00, 'a part called'], [6.64, 'a magnetron fires'], [8.16, 'invisible waves'], [9.68, 'a lot like radio'], [10.96, 'waves'],
  [11.68, 'The metal walls'], [12.64, 'bounce them around'], [13.60, 'the box'], [14.48, 'so they hit'], [15.04, 'your food from'], [15.92, 'every side'],
  [16.72, 'Water molecules in the'], [18.08, 'food try to flip'], [19.12, 'back and forth'], [19.84, 'with the waves'], [21.12, 'about two and a'], [22.00, 'half billion times'], [23.12, 'a second'],
  [23.84, 'All that jiggling'], [24.80, 'turns into heat'], [26.08, 'So the food'], [26.72, 'heats itself'],
  [27.76, 'The waves leave'], [28.64, 'hot and cold'], [29.60, 'spots'], [30.40, 'so the plate'], [31.12, 'spins to even'], [32.00, 'them out'],
  [32.56, 'And the door?'], [33.52, 'That metal mesh'], [34.48, 'has holes too'], [35.36, 'small for the waves'], [36.40, 'to escape'], [37.12, 'but big enough'], [37.84, 'for light'], [38.80, 'So you can'], [39.44, 'watch'],
  [40.08, 'One myth'], [41.04, "microwaves don't cook"], [42.56, 'from the inside'], [43.44, 'out'], [44.08, 'They reach just'], [44.80, 'a few centimeters'], [46.00, 'in'], [46.24, 'and the heat'], [46.88, 'spreads from there'],
  [47.92, 'Follow'], [48.40, "and tomorrow I'll"], [49.60, 'show you how'], [50.16, 'planes stay up', 51.64],
];
export const FADES = [];
const lab = (lt, t0, t, sub, p) => ({ t, s: sub, p, a: range(lt, t0, t0 + 0.6) });
const HD = (a, b) => `<b>${a}</b> / ${b}`;

// S1: the closed microwave, running
function shotHook({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 5] });
  const mw = microwave(); mw.position.y = 0.6; scene.add(mw);
  const glow = glowSprite(0xffb040, 1.1); scene.add(glow);
  const c = cam(34);
  return {
    scene, camera: c,
    update(t) {
      mw.rotation.y = -0.35 + t * 0.05;
      scene.updateMatrixWorld(true);
      glow.position.copy(mw.localToWorld(V(-0.15, 0.36, 0.5))); glow.material.opacity = 0.55 + 0.1 * Math.sin(t * 5);
      const k = easeInOut(range(t, 0, 3.36));
      place(c, [lerp(2.4, 1.6, k), lerp(2.2, 1.9, k), lerp(6.4, 5.4, k)], [0, 0.95, 0]);
      return { dof: { focus: 4.5, aperture: 0, maxblur: 0 }, bloom: 0.5, header: HD('MICROWAVE', 'HOW IT WORKS'), labels: [lab(t, 0.6, 'Microwave oven', 'about 1,000 W', mw.localToWorld(V(0.3, 0.7, 0.2)))] };
    },
  };
}

// cut-away oven shots
const CAMS = {
  reveal: [[1.2, 2.2, 3.4], [0.6, 2.4, 2.4], [0, 0.4, 0], [-0.1, 0.35, 0]],
  magnetron: [[2.0, 1.9, 2.3], [1.6, 1.7, 1.9], [0.3, 0.35, 0], [0.15, 0.4, 0]],
  bounce: [[0.4, 2.3, 2.3], [-0.3, 2.0, 2.2], [-0.2, 0.3, 0], [-0.2, 0.3, 0]],
  spots: [[-0.19, 2.2, 0.35], [-0.19, 2.2, 0.3], [-0.19, 0.1, 0], [-0.19, 0.1, 0]],
};
function cutShot(sec, dur) {
  return ({ makeStage }) => {
    const scene = makeStage({ shadowSize: 2, sunDir: [-2, 7, 6] });
    const m = microCut(); scene.add(m);
    const rays = waveRays(sec === 'bounce' ? 9 : 4); scene.add(rays);
    const spots = [];
    if (sec === 'spots') for (let i = 0; i < 7; i++) { const s = glowSprite(i % 2 ? 0x58a6ff : 0xff4a20, 0.09); m.parts.plate.add(s); s.position.set(0.06 + Math.cos(i * 2.1) * 0.08, 0.14, 0.02 + Math.sin(i * 2.1) * 0.08); spots.push(s); }
    const c = cam(38);
    return {
      scene, camera: c,
      update(t) {
        const on = sec === 'reveal' ? 0 : 1;
        m.parts.magCore.emissiveIntensity = on * (1.5 + 0.3 * Math.sin(t * 30)) * easeOut(range(t, 0.2, 1.0));
        m.parts.plate.rotation.y = t * (sec === 'spots' ? 0.9 : 0.5);
        m.parts.soupM.emissiveIntensity = sec === 'bounce' ? 0.6 * easeIn(range(t, 2.0, 5.0)) : sec === 'spots' ? 0.3 : 0;
        rays.visible = sec !== 'reveal' && sec !== 'spots';
        rays.update(sec === 'magnetron' ? Math.max(0, t - 2.5) : t + 2, 0.9, sec === 'magnetron' ? 0.4 : 1);
        spots.forEach((s, i) => { s.material.opacity = easeOut(range(t, 0.6 + i * 0.1, 1.2 + i * 0.1)) * (0.8 + 0.2 * Math.sin(t * 7 + i)); });
        scene.updateMatrixWorld(true);
        const [a, b, l0, l1] = CAMS[sec], k = easeInOut(range(t, 0, dur)), s = shake(t, 0.4);
        place(c, [lerp(a[0], b[0], k) + s[0], lerp(a[1], b[1], k) + s[1], lerp(a[2], b[2], k)], [lerp(l0[0], l1[0], k), lerp(l0[1], l1[1], k), lerp(l0[2], l1[2], k)]);
        const R = { dof: { focus: 2, aperture: 0, maxblur: 0 }, bloom: 0.6 };
        const W = (x, y, z) => m.localToWorld(V(x, y, z));
        if (sec === 'reveal') return { ...R, header: HD('MICROWAVE', 'CUTAWAY') };
        if (sec === 'magnetron') return { ...R, header: HD('01', 'MAGNETRON'), labels: [lab(t, 1.2, 'Magnetron', 'makes the waves', W(0.43, 0.45, -0.05)), lab(t, 4.3, 'Microwaves', 'radio-like, ~12 cm long', W(0.0, 0.45, -0.05))] };
        if (sec === 'bounce') return { ...R, header: HD('02', 'METAL BOX'), labels: [lab(t, 0.6, 'Metal walls', 'bounce the waves', W(CAV.x0, 0.45, -0.2)), lab(t, 3.0, 'Food', 'hit from every side', W(-0.13, 0.18, 0.02))] };
        return { ...R, header: HD('04', 'TURNTABLE'), labels: [lab(t, 0.8, 'Hot spot', '', spots[0].getWorldPosition(V(0, 0, 0))), lab(t, 1.2, 'Cold spot', '', spots[1].getWorldPosition(V(0, 0, 0))), lab(t, 2.7, 'Turntable', 'evens it out', W(-0.19, 0.08, 0.3))] };
      },
    };
  };
}

// molecules flipping with the field, then jiggling hot
function shotMolecules(hot) {
  return ({ makeStage }) => {
    const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 5] });
    const mols = [];
    let s = 3; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < 9; i++) { const w = water(); w.position.set(-1.2 + (i % 3) * 1.2 + (r() - 0.5) * 0.3, 0.9 + Math.floor(i / 3) * 0.9 + (r() - 0.5) * 0.2, (r() - 0.5) * 0.6); w.userData.ph = r() * 6; w.userData.x = w.position.x; scene.add(w); mols.push(w); }
    const arrow = new THREE.Group(); scene.add(arrow); arrow.position.set(1.75, 1.8, 0);
    const am = new THREE.MeshBasicMaterial({ color: 0xff6a8a, toneMapped: false });
    arrow.add(new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.4, 16), am));
    const head = new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.25, 24), am); head.position.y = 0.8; arrow.add(head);
    const c = cam(36);
    return {
      scene, camera: c,
      update(t) {
        const f = Math.sin(t * Math.PI * (hot ? 3 : 1.6)); // slowed down field flip (real: 2.45 billion a second)
        arrow.scale.y = f; arrow.visible = !hot || t < 1.5;
        mols.forEach(w => {
          const ph = w.userData.ph;
          if (!hot) { w.rotation.z = f * 1.2 + Math.sin(t * 2 + ph) * 0.15; w.rotation.y = Math.sin(t * 1.3 + ph) * 0.3; }
          else { const j = easeIn(range(t, 0, 1.5)); w.rotation.z = Math.sin(t * 30 + ph) * (0.3 + j); w.position.x = w.userData.x + Math.sin(t * 40 + ph) * 0.04 * j; w.mats.forEach(m => { m.emissiveIntensity = 0.9 * j; }); }
        });
        const k = easeInOut(range(t, 0, hot ? 3.92 : 7.12));
        place(c, [lerp(0.6, -0.2, k), lerp(2.2, 1.9, k), lerp(6.2, 5.2, k)], [0, 1.75, 0]);
        const R = { dof: { focus: 5.5, aperture: 0, maxblur: 0 }, bloom: hot ? 0.9 : 0.4 };
        if (!hot) return { ...R, header: HD('03', 'WATER MOLECULES'), labels: [lab(t, 0.5, 'Water molecule', 'H₂O', mols[4].position.clone().add(V(0, 0.25, 0))), lab(t, 2.2, 'Wave', 'flips direction', arrow.position.clone().add(V(0, 0.5, 0))), lab(t, 4.4, '2.45 billion', 'flips every second', mols[7].position.clone())] };
        return { ...R, header: HD('03', 'HEAT'), labels: [lab(t, 0.6, 'Jiggling', '= heat', mols[4].position.clone().add(V(0, 0.25, 0)))] };
      },
    };
  };
}

// door mesh: big wave bounces off, light passes through
function shotDoor({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 5] });
  const d = doorMesh(); d.position.set(0, 1.6, 0); scene.add(d);
  const N = 300, geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 3), 3));
  const wave = new THREE.Line(geo, new THREE.LineBasicMaterial({ color: 0xff6a8a, toneMapped: false })); scene.add(wave);
  const lights = [];
  for (let i = 0; i < 9; i++) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.5, 8), new THREE.MeshBasicMaterial({ color: 0xffe08a, toneMapped: false })); l.rotation.x = Math.PI / 2; scene.add(l); lights.push(l); }
  const c = cam(36);
  return {
    scene, camera: c,
    update(t) {
      // the wave comes in from behind (z<0), hits the plate at z=0 and bounces back
      const a = geo.attributes.position, head = Math.min(1, t * 0.5);
      for (let j = 0; j < N; j++) {
        const u = j / (N - 1) * head * 2;  // 0..2: in, then back out
        const z = u < 1 ? -2.2 + u * 2.2 : -(u - 1) * 2.2, x = -0.4 + u * 0.4;
        a.setXYZ(j, x, 1.6 + Math.sin(u * 2.2 / 0.12 * Math.PI * 2 * 0.5 - t * 8) * 0.12, Math.min(-0.02, z));
      }
      a.needsUpdate = true;
      lights.forEach((l, i) => { const k = (t * 0.8 + i / 9) % 1; l.position.set(-0.8 + (i % 3) * 0.6, 1.2 + Math.floor(i / 3) * 0.4, -1.2 + k * 2.6); l.visible = t > 4.2; });
      const k = easeInOut(range(t, 0, 7.52));
      place(c, [lerp(3.6, 3.4, k), lerp(2.3, 2.1, k), lerp(1.4, 0.9, k)], [0, 1.55, -0.7]);
      return { dof: { focus: 3.5, aperture: 0, maxblur: 0 }, bloom: 0.6, header: HD('05', 'DOOR MESH'),
        labels: [lab(t, 1.0, 'Metal mesh', 'holes ~1 mm', V(0.4, 2.1, 0.02)), lab(t, 2.6, 'Microwave', '~12 cm: too big', V(-0.3, 1.7, -0.6)), lab(t, 4.6, 'Light', 'tiny waves: gets through', lights[4].position.clone())] };
    },
  };
}

// myth: heat reaches a few cm, then spreads inward
function shotMyth({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 5] });
  const f = foodSection(); f.position.set(0, 1.4, 0); scene.add(f);
  const c = cam(34);
  return {
    scene, camera: c,
    update(t) {
      f.heat(range(t, 1.0, 7.0));
      f.rotation.y = -0.3 + t * 0.03;
      scene.updateMatrixWorld(true);
      const k = easeInOut(range(t, 0, 7.84));
      place(c, [lerp(1.4, 0.8, k), lerp(2.0, 1.8, k), lerp(4.2, 3.6, k)], [0, 1.35, 0]);
      return { dof: { focus: 3.6, aperture: 0, maxblur: 0 }, bloom: 0.4, header: HD('MYTH', 'INSIDE-OUT? NO'),
        labels: [lab(t, 0.8, 'Outer layer', 'waves reach a few cm', f.localToWorld(V(0.72, 0.2, 0.01))), lab(t, 6.2, 'Middle', 'warms as heat spreads', f.localToWorld(V(0.05, 0.05, 0.01)))] };
    },
  };
}

// next time: planes + follow
function shotTeaser({ makeStage }) {
  const scene = makeStage({ shadowSize: 6, sunDir: [-3, 8, 5] });
  const p = airliner(); scene.add(p);
  const c = cam(34);
  return {
    scene, camera: c,
    update(t) {
      p.position.set(0, 1.8 + Math.sin(t * 1.3) * 0.05, 0); p.rotation.set(Math.sin(t) * 0.05, -0.4 + t * 0.05, 0.05);
      p.engines.forEach(e => { e.fan.rotation.x = t * 30; });
      scene.updateMatrixWorld(true);
      const k = easeOut(range(t, 0, 1.2));
      place(c, [lerp(5.0, 4.0, k), lerp(4.6, 4.2, k), lerp(9.0, 8.0, k)], [0, 1.6, 0]);
      return { dof: { focus: 8, aperture: 0, maxblur: 0 }, bloom: 0.4, header: HD('NEXT', 'HOW PLANES STAY UP'),
        labels: [lab(t, 1.0, 'Wings', 'tomorrow', p.localToWorld(V(-0.6, -0.1, -1.6)))], cta: range(t, 0, 0.4), off: 60 };
    },
  };
}

export const SHOTS = [
  { start: 0.0, end: 3.36, build: shotHook },
  { start: 3.36, end: 5.44, build: cutShot('reveal', 2.08) },
  { start: 5.44, end: 11.68, build: cutShot('magnetron', 6.24) },
  { start: 11.68, end: 16.72, build: cutShot('bounce', 5.04) },
  { start: 16.72, end: 23.84, build: shotMolecules(false) },
  { start: 23.84, end: 27.76, build: shotMolecules(true) },
  { start: 27.76, end: 32.56, build: cutShot('spots', 4.8) },
  { start: 32.56, end: 40.08, build: shotDoor },
  { start: 40.08, end: 47.92, build: shotMyth },
  { start: 47.92, end: DURATION + 1, build: shotTeaser },
];

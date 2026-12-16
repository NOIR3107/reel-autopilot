import * as THREE from 'three';
import { glowSprite, sparks } from './props.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { paints, locomotive, track, puffs, boilerCut, gauge, engineCut } from './steam.js';

export const DURATION = 44.9;

// [start, text, end?]
export const CAPTIONS = [
  [0.00, 'This machine moved'], [1.04, 'the whole world'], [2.24, 'And it runs'], [2.88, 'on boiling water'],
  [4.32, "Here's how"], [4.9, 'a steam engine'], [5.4, 'works'],
  [6.16, 'Fire heats water'], [7.44, 'inside a sealed'], [8.40, 'boiler'],
  [8.88, 'When water turns'], [9.92, 'into steam'], [10.96, 'it takes up'], [11.68, 'about 1,600'], [12.88, 'times more space'],
  [14.16, 'Trapped in the boiler'], [15.44, 'that steam builds'], [16.48, 'huge pressure'],
  [17.60, 'A pipe lets it'], [18.32, 'into a cylinder'], [19.68, 'where it shoves'], [20.40, 'a piston forward'],
  [21.68, 'Then a sliding'], [22.48, 'valve flips'], [23.60, 'and the steam'], [24.32, 'pushes the piston'], [25.36, 'back'],
  [25.84, 'Forward'], [26.32, 'Back'], [26.64, 'Forward'], [27.04, 'Back'],
  [27.60, 'A rod and a'], [28.32, 'crank turn that'], [29.56, 'back-and-forth push'], [30.40, 'into a spinning'], [31.20, 'wheel'],
  [31.68, 'The used steam'], [32.64, 'escapes up the chimney'], [34.16, "That's the chuff"], [34.96, 'you hear'],
  [35.44, 'Coal in'], [36.16, 'motion out'], [37.20, 'That simple idea'], [38.48, 'powered the Industrial'], [39.84, 'Revolution'],
  [40.64, 'Follow'], [41.12, "and tomorrow I'll"], [42.32, 'show you how'], [42.88, 'a jet engine'], [43.84, 'works', 44.7],
];
export const FADES = [];
const lab = (lt, t0, t, sub, p) => ({ t, s: sub, p, a: range(lt, t0, t0 + 0.6) });
const HD = (a, b) => `<b>${a}</b> / ${b}`;

// ============ SHOT 1: the loco turns on a dark studio turntable, callouts draw out (0 - 6.16) ============
function shotLoco({ makeStage }) {
  const scene = makeStage({ shadowSize: 4, sunDir: [-3, 7, 5] });
  const tt = new THREE.Mesh(new THREE.CylinderGeometry(2.3, 2.3, 0.08, 96), new THREE.MeshStandardMaterial({ color: 0x24272c, roughness: 0.5, metalness: 0.4 }));
  tt.position.y = 0.04; tt.receiveShadow = true; scene.add(tt);
  const loco = locomotive(); loco.position.y = 0.08; scene.add(loco);
  const pf = puffs(14, 3); scene.add(pf);
  const c = cam(34);
  return {
    scene, camera: c,
    update(t) {
      loco.rotation.y = lerp(-0.75, 0.35, easeInOut(range(t, 0, 6.16)));
      loco.wheels.forEach(w => { w.rotation.z = -t * 1.2; });
      scene.updateMatrixWorld(true);
      const W = (x, y, z) => loco.localToWorld(V(x, y, z));
      pf.update(t + 6, W(0.9, 1.95, 0), { rate: 0.4, rise: 1.2, drift: [0, 0, 0], size: 0.25, life: 3.2 });
      const k = easeInOut(range(t, 0, 6.16));
      place(c, [lerp(0.4, -0.2, k), lerp(3.8, 3.2, k), lerp(8.4, 7.2, k)], [0, lerp(1.2, 1.0, k), 0]);
      const L = [lab(t, 4.4, 'Chimney', 'smoke + used steam out', W(0.9, 1.95, 0)), lab(t, 4.55, 'Boiler', 'water + steam, sealed', W(0.3, 1.0, 0.42)),
        lab(t, 4.7, 'Cab + firebox', 'coal burns here', W(-1.05, 1.0, 0.48)), lab(t, 4.85, 'Cylinder', 'steam pushes a piston', W(1.05, 0.62, 0.7)), lab(t, 5.0, 'Driving wheels', 'turned by the rods', W(0, 0.36, 0.55))];
      return { dof: { focus: 7, aperture: 0, maxblur: 0 }, bloom: 0.3, labels: L, header: HD('STEAM LOCOMOTIVE', 'CUTAWAY') };
    },
  };
}

// ============ SHOT 2: fire heats water in the boiler (6.16 - 8.88) ============
function shotFire({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 });
  const b = boilerCut(); scene.add(b);
  const { fb, coals, water } = b.parts;
  const fire = [], light = new THREE.PointLight(0xff7a30, 0, 4); light.position.set(0, 0.7, 0.6); scene.add(light);
  for (let i = 0; i < 14; i++) { const s = glowSprite(i % 2 ? 0xff6a10 : 0xffc040, 0.3); s.position.set(-0.8 + i * 0.125, 0.35, 0.62); scene.add(s); fire.push(s); }
  const bub = [];
  const bm = new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.6, roughness: 0, clearcoat: 1 });
  for (let i = 0; i < 40; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.025 + (i % 4) * 0.008, 16, 12), bm); scene.add(m); bub.push(m); }
  const c = cam(34);
  return {
    scene, camera: c,
    update(t) {
      const heat = easeOut(range(t, 0, 1.2));
      fire.forEach((s, i) => { const f = 0.7 + 0.3 * Math.sin(t * 13 + i * 2.1) * Math.sin(t * 7 + i); s.scale.setScalar((0.2 + 0.15 * f) * (0.4 + heat)); s.material.opacity = 0.7; s.position.y = 0.32 + 0.06 * f; });
      light.intensity = (2.2 + Math.sin(t * 17) * 0.5) * heat;
      bub.forEach((m, i) => {
        const per = 0.9 + (i % 5) * 0.15, age = ((t * 1.3 + i * 0.37) % per) / per;
        m.visible = t > 0.5 + (i % 7) * 0.12;
        m.position.set(-1.0 + ((i * 0.61) % 2.0), 0.85 + age * 0.55, 0.1 + ((i * 0.37) % 0.4));
        m.scale.setScalar(0.6 + age * 0.8);
      });
      
      const k = easeInOut(range(t, 0, 2.72));
      const s = shake(t, 0.7);
      place(c, [lerp(3.4, 2.7, k) + s[0], lerp(2.1, 1.7, k) + s[1], lerp(4.7, 3.9, k)], [lerp(0.1, -0.1, k), 0.95, 0]);
      return { dof: { focus: c.position.distanceTo(V(0, 1, 0.3)), aperture: 0.002, maxblur: 0.006 }, bloom: 0.6, header: HD('01', 'BOILER'),
        labels: [lab(t, 0.3, 'Firebox', 'burning coal', V(0.3, 0.45, 0.6)), lab(t, 1.0, 'Water', 'heated from below', V(-0.3, 1.1, 0.45)), lab(t, 1.8, 'Boiler shell', 'riveted steel', V(-0.6, 1.85, 0.0))] };
    },
  };
}

// ============ SHOT 3: one drop of water becomes a huge cloud (8.88 - 14.16) ============
function shotDrop({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 });
  const C = paints();
  const ped = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.3, 0.9, 48), C.black); ped.position.y = 0.45; ped.castShadow = ped.receiveShadow = true; scene.add(ped);
  const plate = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.32, 0.04, 48), C.brass); plate.position.y = 0.92; scene.add(plate);
  const drop = new THREE.Mesh(new THREE.SphereGeometry(0.08, 48, 32), C.water.clone()); drop.castShadow = true; scene.add(drop);
  drop.geometry.translate(0, 0.08, 0);
  const pos = drop.geometry.attributes.position; // teardrop
  for (let i = 0; i < pos.count; i++) { const y = pos.getY(i); if (y > 0.1) { const k = (y - 0.1) / 0.06; pos.setX(i, pos.getX(i) * (1 - k * 0.7)); pos.setZ(i, pos.getZ(i) * (1 - k * 0.7)); pos.setY(i, y + k * 0.06); } }
  drop.geometry.computeVertexNormals();
  const cloud = new THREE.Group(); scene.add(cloud);
  const cm = C.puff.clone(); cm.emissive = new THREE.Color(0x9fb6d6); cm.emissiveIntensity = 0.12;
  let sd = 11; const r = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
  const blobs = [];
  for (let i = 0; i < 60; i++) { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 3), cm); const d = new THREE.Vector3(r() - 0.5, r() * 0.9, r() - 0.5).normalize(); m.userData = { d, s: 0.35 + r() * 0.5, f: 0.25 + r() * 0.75 }; m.castShadow = true; cloud.add(m); blobs.push(m); }
  const sp = sparks(80, { speed: 1.2, spread: 2, gravity: -1, life: 0.7, size: 0.03, seed: 5, color: [0.7, 0.85, 1], dir: V(0, 1, 0) }); sp.position.y = 0.95; scene.add(sp);
  const c = cam(34);
  return {
    scene, camera: c,
    update(t) {
      const T0 = 1.9; // drop flashes to steam at 10.78
      drop.position.y = 0.94; drop.visible = t < T0;
      drop.scale.setScalar(1 + (t > T0 - 0.4 ? Math.sin((t - T0 + 0.4) * 30) * 0.05 * (t - T0 + 0.4) * 2.5 : 0));
      const g = t < T0 ? 0 : easeOut(range(t, T0, T0 + 2.6));
      cm.opacity = t < T0 ? 0 : clamp((t - T0) / 0.25);
      blobs.forEach(m => { const R = g * 2.4 * m.userData.f; m.position.copy(m.userData.d).multiplyScalar(R).add(V(0, 0.95 + g * 1.0, 0)); m.scale.setScalar(0.05 + g * m.userData.s * (0.6 + 0.6 * m.userData.f)); });
      cloud.rotation.y = t * 0.08;
      sp.update(t - T0);
      // camera: macro on the drop, then pulls way back as the cloud grows
      const k = easeInOut(range(t, T0 - 0.1, T0 + 2.8));
      const s = shake(t, t > T0 && t < T0 + 0.4 ? 3 : 0.6);
      const dist = lerp(0.75, 7.2, k), h = lerp(1.0, 2.2, k);
      place(c, [Math.sin(0.4 + t * 0.05) * dist + s[0], h + s[1], Math.cos(0.4 + t * 0.05) * dist], [0, lerp(0.98, 1.9, k), 0]);
      return { dof: { focus: dist, aperture: 0, maxblur: 0 }, bloom: 0.5, header: HD('02', 'EXPANSION'),
        labels: t < T0 ? [lab(t, 0.3, 'Water', '1 ml', V(0.07, 1.0, 0))] : [lab(t, T0 + 1.0, 'Steam', '\u2248 1,600 ml', V(0.9, 1.6 + g, 0.5))] };
    },
  };
}

// ============ SHOT 4: pressure builds, gauge to red, boiler strains (14.16 - 17.6) ============
function shotPressure({ makeStage }) {
  const scene = makeStage({ shadowSize: 4 });
  const loco = locomotive(); scene.add(loco);
  const g = gauge(); g.position.set(-0.71, 1.45, 0.49); g.scale.setScalar(0.5); scene.add(g);
  const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.4, 16), paints().brass); pipe.position.set(-0.71, 1.3, 0.38); pipe.rotation.x = 0.6; scene.add(pipe);
  const hiss = sparks(90, { speed: 1.4, spread: 0.25, gravity: 0.6, life: 0.6, size: 0.05, seed: 8, color: [0.85, 0.9, 1], dir: V(0, 1, 0.2) });
  hiss.position.set(0.1, 1.55, 0); scene.add(hiss);
  const c = cam(30);
  return {
    scene, camera: c,
    update(t) {
      const p = easeIn(range(t, 0.2, 3.0));
      g.needle.rotation.z = lerp(2.3, -1.9, p) + (p > 0.8 ? Math.sin(t * 60) * 0.06 : 0);
      const sh = p > 0.6 ? (p - 0.6) * 2.5 : 0;
      loco.position.set(Math.sin(t * 70) * 0.004 * sh, Math.sin(t * 53) * 0.003 * sh, 0);
      loco.scale.set(1, 1 + Math.sin(t * 9) * 0.004 * sh, 1 + Math.sin(t * 9) * 0.008 * sh);
      hiss.update(t > 2.4 ? ((t - 2.4) % 0.6) : -1);
      const k = easeInOut(range(t, 0, 3.44));
      const s = shake(t, 0.8 + sh * 3);
      place(c, [lerp(-0.2, -0.5, k) + s[0], lerp(1.6, 1.5, k) + s[1], lerp(3.0, 2.0, k)], [-0.68, 1.42, 0.3]);
      return { dof: { focus: c.position.distanceTo(g.position), aperture: 0.003, maxblur: 0.006 }, bloom: 0.4, header: HD('03', 'PRESSURE'),
        labels: [lab(t, 0.6, 'Pressure gauge', 'needle into the red', g.localToWorld(V(0.2, 0.0, 0.05)))] };
    },
  };
}

// ============ SHOT 5: cut-away cylinder, piston forward / back (17.6 - 27.6) ============
// crank angle: pi -> 2pi is the forward stroke (steam left), 2pi -> 3pi is back (steam right)
function theta(t) { // t = time in shot
  if (t < 2.2) return Math.PI;                                  // pipe lets steam in
  if (t < 4.0) return Math.PI + Math.PI * easeInOut(range(t, 2.2, 4.0)); // forward
  if (t < 5.3) return 2 * Math.PI;                              // valve flips
  if (t < 7.6) return 2 * Math.PI + Math.PI * easeInOut(range(t, 5.3, 7.6)); // back
  if (t < 8.24) return 3 * Math.PI;
  // forward/back on the beat (25.84), then eases to a steady spin from 10 s (the crank part)
  const w1 = Math.PI / 0.4, w2 = Math.PI / 0.9, a = 10, L = 1.5, x = clamp((t - a) / L);
  const S = t < a ? 0 : t > a + L ? (t - a - L) + L / 2 : L * (x ** 3 - x ** 4 / 2); // integral of the smoothstep ramp
  return 3 * Math.PI + w1 * (t - 8.24) - (w1 - w2) * S;
}
function shotEngine({ makeStage }) {
  const scene = makeStage({ shadowSize: 4, sunDir: [-2, 7, 6] });
  const e = engineCut(); scene.add(e);
  const inflow = [];
  const im = new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xbfd8ff, emissiveIntensity: 0.3, roughness: 1, transparent: true, opacity: 0.85 });
  for (let i = 0; i < 10; i++) { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(0.06, 2), im); scene.add(m); inflow.push(m); }
  const c = cam(36);
  return {
    scene, camera: c,
    update(t) {
      const th = theta(t);
      const side = (Math.floor(th / Math.PI) % 2 === 1) ? 0 : 1; // pi..2pi -> left
      const px = e.set(th, t < 2.2 ? 0 : side);
      // steam pours down the inlet pipe into the chest
      inflow.forEach((m, i) => {
        const a = ((t * 1.6 + i / inflow.length) % 1);
        const vx = side === 0 ? -0.58 : 0.58;
        m.visible = t > 0.4 && t < 8.24;
        const y = 1 + 0.32 + 0.9 - a * 0.9;
        m.position.set(a > 0.75 ? lerp(0, vx, (a - 0.75) / 0.25) : 0, Math.max(1.4, y), -0.05 + (a > 0.75 ? 0.1 : 0));
        m.scale.setScalar(0.8 + 0.4 * Math.sin(i));
      });
      // camera: 3/4 view down the engine's length so it fits the tall frame
      let p, l, fov = 36;
      if (t < 4.0) { const k = easeInOut(range(t, 0, 4.0)); p = [lerp(-2.6, -1.5, k), lerp(2.6, 1.95, k), lerp(4.0, 2.5, k)]; l = [lerp(0.8, 0.05, k), lerp(1.0, 1.1, k), 0]; }
      else if (t < 8.24) { const k = easeInOut(range(t, 4.0, 5.3)); p = [lerp(-1.5, -1.25, k), lerp(1.95, 2.1, k), lerp(2.5, 2.2, k)]; l = [lerp(0.05, 0.1, k), lerp(1.1, 1.2, k), 0]; }
      else if (t < 10) { const k = easeInOut(range(t, 8.24, 10)); p = [lerp(-1.25, -2.8, k), lerp(2.1, 2.7, k), lerp(2.2, 4.3, k)]; l = [lerp(0.1, 1.3, k), 1.0, 0]; fov = 38; }
      else { const k = easeInOut(range(t, 10, 11.4)); p = [lerp(-2.8, 1.0, k), lerp(2.7, 2.0, k), lerp(4.3, 3.6, k)]; l = [lerp(1.3, 2.5, k), 1.0, 0]; fov = 38; }
      const s = shake(t, 0.7);
      c.fov = fov + 16; place(c, [p[0] + s[0], p[1] + s[1], p[2]], l);
      scene.updateMatrixWorld(true);
      const P = e.parts;
      if (t >= 10) return { dof: { focus: 3, aperture: 0, maxblur: 0 }, bloom: 0.45, header: HD('05', 'CRANK'),
        labels: [lab(t, 10.5, 'Connecting rod', 'pushes + pulls', P.conn.localToWorld(V(0.62, 0, 0.05))), lab(t, 11.0, 'Crank', 'turns a line into a circle', P.crank.localToWorld(V(0.32, 0, 0.1))),
          lab(t, 12.6, 'Flywheel', 'keeps it spinning', V(3.0, 1.85, -0.22))] };
      return { dof: { focus: c.position.distanceTo(V(px, 1, 0)), aperture: 0, maxblur: 0 }, bloom: 0.45, header: HD('04', 'CYLINDER'),
        labels: [lab(t, 0.3, 'Steam inlet', 'from the boiler', V(0, 2.0, -0.05)), lab(t, 0.9, 'Cylinder', 'double-acting', V(-0.5, 1.0, 0.36)),
          lab(t, 2.3, 'Piston', 'pushed both ways', P.piston.localToWorld(V(0, 1.2, 0.2))), lab(t, 4.1, 'Slide valve', 'swaps the steam side', e.valve.localToWorld(V(0, 0.05, 0.18))),
          ...(t > 8.0 ? [lab(t, 8.3, 'Crank + flywheel', 'push becomes spin', P.fly.localToWorld(V(0, 0.85, 0)))] : [])] };
    },
  };
}


// ============ SHOT 6: chuff! used steam out of the chimney (31.68 - 35.44) ============
function shotChimney({ makeStage }) {
  const scene = makeStage({ shadowSize: 5, sunDir: [-3, 7, 5] });
  const loco = locomotive(); scene.add(loco); scene.add(track(40));
  const pf = puffs(14, 9); scene.add(pf);
  const c = cam(34);
  return {
    scene, camera: c,
    update(t) {
      const x = -1 + t * 0.5; loco.position.x = x;
      loco.wheels.forEach(w => { w.rotation.z = -t * 0.5 / 0.33; });
      scene.updateMatrixWorld(true);
      const top = loco.localToWorld(V(0.9, 1.95, 0));
      pf.update(t + 6, top, { rate: 0.38, rise: 1.6, drift: [-0.9, 0, 0], size: 0.34, life: 3.4 });
      const k = easeInOut(range(t, 0, 3.76));
      const s = shake(t, 0.8);
      place(c, [x + lerp(3.0, 2.2, k) + s[0], lerp(2.3, 2.6, k) + s[1], lerp(6.4, 5.2, k)], [x + 0.5, lerp(1.4, 1.9, k), 0]);
      return { dof: { focus: 4, aperture: 0, maxblur: 0 }, bloom: 0.35, header: HD('06', 'EXHAUST'),
        labels: [lab(t, 0.5, 'Used steam', 'out every stroke = chuff', top.clone().add(V(0, 0.15, 0)))] };
    },
  };
}

// ============ SHOT 7: coal in, motion out (35.44 - 40.64) ============
function shotBigIdea({ makeStage }) {
  const scene = makeStage({ shadowSize: 8, sunDir: [-4, 8, 5] });
  const loco = locomotive(); scene.add(loco); scene.add(track(80));
  const pf = puffs(18, 5); scene.add(pf);
  const glow = glowSprite(0xff7a30, 0.5); scene.add(glow);
  const c = cam(36);
  return {
    scene, camera: c,
    update(t) {
      const x = -2 + t * 1.1; loco.position.x = x; loco.position.y = Math.abs(Math.sin(t * 9)) * 0.01;
      loco.wheels.forEach(w => { w.rotation.z = -t * 1.1 / 0.33; });
      scene.updateMatrixWorld(true);
      const W = (a, b, d) => loco.localToWorld(V(a, b, d));
      pf.update(t + 6, W(0.9, 1.95, 0), { rate: 0.28, rise: 1.3, drift: [-1.6, 0, 0], size: 0.32, life: 3.2 });
      glow.position.copy(W(-1.05, 0.95, 0.5)); glow.material.opacity = 0.6 + 0.2 * Math.sin(t * 13);
      const k = easeInOut(range(t, 0, 5.2));
      const s = shake(t, 0.6);
      place(c, [x + lerp(1.6, 2.8, k) + s[0], lerp(2.0, 3.0, k) + s[1], lerp(7.2, 9.0, k)], [x + 0.1, 0.9, 0]);
      return { dof: { focus: 5, aperture: 0, maxblur: 0 }, bloom: 0.5, header: t < 1.76 ? HD('07', 'COAL IN, MOTION OUT') : HD('STEAM POWER', 'INDUSTRIAL REVOLUTION'),
        labels: [lab(t, 0.0, 'Coal in', 'heat', W(-1.05, 0.95, 0.5)), lab(t, 0.72, 'Motion out', 'wheels turn', W(0, 0.36, 0.55))] };
    },
  };
}

// ============ SHOT 8: next time, a jet engine + follow (40.64 - end) ============
function jet() {
  const C = paints(), g = new THREE.Group();
  const nac = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.62, 2.0, 96, 1, true), C.steelBright.clone()); nac.material.side = THREE.DoubleSide; nac.rotation.z = Math.PI / 2; g.add(nac);
  const lip = new THREE.Mesh(new THREE.TorusGeometry(0.75, 0.06, 16, 96), C.steelBright); lip.rotation.y = Math.PI / 2; lip.position.x = 1.0; g.add(lip);
  const fan = new THREE.Group(); fan.position.x = 0.75; g.add(fan);
  for (let i = 0; i < 22; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.62, 0.12), C.steel); b.position.y = 0.36; const h = new THREE.Group(); h.rotation.x = i / 22 * Math.PI * 2; b.rotation.y = 0.5; h.add(b); fan.add(h); }
  const sp = new THREE.Mesh(new THREE.ConeGeometry(0.17, 0.4, 48), C.black); sp.rotation.z = -Math.PI / 2; sp.position.x = 0.95; g.add(sp);
  const noz = new THREE.Mesh(new THREE.ConeGeometry(0.3, 0.8, 48, 1, true), C.black); noz.rotation.z = Math.PI / 2; noz.position.x = -1.3; g.add(noz);
  g.fan = fan; g.position.y = 1.4;
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return g;
}
function shotTeaser({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 5] });
  const j = jet(); scene.add(j);
  const c = cam(34);
  return {
    scene, camera: c,
    update(t) {
      j.fan.rotation.x = t * (4 + 14 * easeIn(range(t, 0.5, 3)));
      j.rotation.y = -0.7 + t * 0.12; j.position.y = 1.4 + Math.sin(t * 1.5) * 0.03;
      scene.updateMatrixWorld(true);
      const k = easeOut(range(t, 0, 1.2));
      place(c, [lerp(1.8, 1.3, k), lerp(2.4, 2.1, k), lerp(8.0, 6.8, k)], [0, 1.3, 0]);
      return { dof: { focus: 4.5, aperture: 0, maxblur: 0 }, bloom: 0.4, header: HD('NEXT', 'JET ENGINE'),
        labels: [lab(t, 1.0, 'Jet engine', 'tomorrow', j.localToWorld(V(0.2, 0.7, 0)))], cta: range(t, 0, 0.4), off: 30 };
    },
  };
}

export const SHOTS = [
  { start: 0.0, end: 6.16, build: shotLoco },
  { start: 6.16, end: 8.88, build: shotFire },
  { start: 8.88, end: 14.16, build: shotDrop },
  { start: 14.16, end: 17.6, build: shotPressure },
  { start: 17.6, end: 31.68, build: shotEngine },
  { start: 31.68, end: 35.44, build: shotChimney },
  { start: 35.44, end: 40.64, build: shotBigIdea },
  { start: 40.64, end: DURATION + 1, build: shotTeaser },
];

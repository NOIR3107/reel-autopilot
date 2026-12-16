import * as THREE from 'three';
import { glowSprite } from './props.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { turbofan, airflow, airliner, fridge } from './jet.js';

export const DURATION = 42.64;
export const CAPTIONS = [
  [0.00, 'This engine pushes'], [1.04, 'a plane weighing'], [2.32, 'hundreds of tons'], [3.44, 'through the sky'],
  [4.48, "Here's how a jet"], [5.36, 'engine works'],
  [6.32, 'At the front'], [6.96, 'a giant fan'], [7.92, 'sucks in air'],
  [8.88, 'Behind it'], [9.60, 'rows of spinning'], [10.56, 'blades squeeze that'], [11.76, 'air'], [12.48, 'again and again'], [13.76, "until it's under"], [14.56, 'huge pressure'],
  [15.60, 'Then fuel is sprayed'], [16.80, 'in and set'], [17.44, 'on fire'],
  [18.16, 'The hot gas'], [19.04, 'expands and blasts'], [20.32, 'out the back'],
  [21.04, 'On the way out'], [21.92, 'it spins a turbine'], [23.60, 'which turns the fan'], [24.72, 'and compressor'], [25.36, 'at the front'],
  [26.24, 'Suck'], [26.56, 'Squeeze'], [27.04, 'Bang'], [27.44, 'Blow'],
  [28.00, 'Air goes back'], [28.80, 'so the plane'], [29.44, 'goes forward'], [30.48, "That's Newton's third"], [31.68, 'law'],
  [32.16, "And here's the twist"], [33.68, 'In big passenger jets'], [35.60, 'most of the push'], [36.48, 'comes from the fan'], [37.52, 'not the fire'],
  [38.48, 'Follow'], [39.04, "and tomorrow I'll"], [40.08, 'show you how'], [40.56, 'a fridge gets'], [41.52, 'cold', 42.44],
];
export const FADES = [];
const lab = (lt, t0, t, sub, p) => ({ t, s: sub, p, a: range(lt, t0, t0 + 0.6) });
const HD = (a, b) => `<b>${a}</b> / ${b}`;

// ---- the airliner flying over the dark stage (also used for Newton) ----
function planeShot(kind) {
  return ({ makeStage }) => {
    const scene = makeStage({ shadowSize: 6, sunDir: [-3, 8, 5] });
    const p = airliner(); scene.add(p);
    const trails = [];
    if (kind === 'newton') for (const e of p.engines) {
      for (let i = 0; i < 3; i++) { const a = new THREE.Mesh(new THREE.ConeGeometry(0.09, 0.25, 24), new THREE.MeshBasicMaterial({ color: 0x7cc4ff, toneMapped: false })); a.rotation.z = Math.PI / 2; scene.add(a); trails.push([a, e, i]); }
    }
    const fwd = new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.4, 32), new THREE.MeshBasicMaterial({ color: 0xF08A5D, toneMapped: false })); fwd.rotation.z = -Math.PI / 2;
    const fwdBar = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.8, 16), fwd.material); fwdBar.rotation.z = Math.PI / 2;
    if (kind === 'newton') { scene.add(fwd); scene.add(fwdBar); }
    const c = cam(34);
    return {
      scene, camera: c,
      update(t) {
        p.position.set(kind === 'newton' ? -0.6 + t * 0.25 : 0, 1.8 + Math.sin(t * 1.3) * 0.05, 0);
        p.rotation.set(Math.sin(t * 0.9) * 0.04, 0, 0.04);
        p.engines.forEach(e => { e.fan.rotation.x = t * 30; });
        scene.updateMatrixWorld(true);
        const eng = p.engines[0].localToWorld(V(0.2, 0, 0));
        trails.forEach(([a, e, i]) => { const k = ((t * 1.4 + i / 3) % 1); const w = e.localToWorld(V(-0.5 - k * 1.6, 0, 0)); a.position.copy(w); a.scale.setScalar(1 - k * 0.5); a.material.opacity = 1; });
        const nose = p.localToWorld(V(2.6, 0, 0));
        fwd.position.copy(nose).add(V(0.9 + 0.1 * Math.sin(t * 6), 0, 0)); fwdBar.position.copy(nose).add(V(0.45 + 0.1 * Math.sin(t * 6), 0, 0));
        let pos, look;
        if (kind === 'hook') { const k = easeInOut(range(t, 0, 4.48)); pos = [lerp(9.0, 6.5, k), lerp(3.2, 3.0, k), lerp(9.0, 7.6, k)]; look = [0, 1.6, 0]; }
        else if (kind === 'dive') { const k = easeInOut(range(t, 0, 1.84)); pos = [lerp(6.5, eng.x + 1.3, k), lerp(2.0, eng.y + 0.05, k), lerp(7.6, eng.z + 0.7, k)]; look = [lerp(0, eng.x, k), lerp(1.6, eng.y, k), lerp(0, eng.z, k)]; }
        else { const k = easeInOut(range(t, 0, 4.16)); pos = [p.position.x + lerp(1.0, 2.0, k), lerp(5.5, 5.0, k), lerp(10.5, 11.5, k)]; look = [p.position.x + 0.2, 1.7, 0]; }
        const s = shake(t, 0.5);
        place(c, [pos[0] + s[0], pos[1] + s[1], pos[2]], look);
        const R = { dof: { focus: 5, aperture: 0, maxblur: 0 }, bloom: 0.35 };
        if (kind === 'hook') return { ...R, header: HD('AIRLINER', 'TURBOFAN'), labels: [lab(t, 1.0, 'Jet engine', 'fan up to 3 m wide', eng)] };
        if (kind === 'dive') return { ...R, header: HD('JET ENGINE', 'CUTAWAY') };
        return { ...R, header: HD('06', 'THRUST'), labels: [lab(t, 0.2, 'Air pushed back', 'action', p.engines[0].localToWorld(V(-1.2, 0, 0))), lab(t, 1.3, 'Plane pushed forward', 'reaction', fwd.position.clone())] };
      },
    };
  };
}

// ---- the cut-away engine; each section picks a camera, labels and highlight ----
function engineShot(sec) {
  return ({ makeStage }) => {
    const scene = makeStage({ shadowSize: 4, sunDir: [-2, 7, 6] });
    const e = turbofan(); e.position.y = 1.4; scene.add(e);
    const air = airflow(); air.mesh.position.y = 1.4; scene.add(air.mesh);
    const flash = new THREE.PointLight(0xffffff, 0, 3); scene.add(flash);
    const c = cam(36);
    return {
      scene, camera: c,
      update(t) {
        const spin = (sec === 'fan' ? 3 : 7) * t + 2;
        e.spin(spin);
        const fire = sec === 'fan' || sec === 'compressor' ? 0 : 1;
        e.parts.flames.forEach((f, i) => { const k = 0.7 + 0.3 * Math.sin(t * 17 + i * 2.3); f.scale.setScalar(fire * (sec === 'fire' ? lerp(0.05, 0.32, easeOut(range(t, 0.6, 1.4))) : 0.28) * k); });
        e.parts.shaftM.emissiveIntensity = sec === 'turbine' ? 1.6 * easeOut(range(t, 2.3, 3.0)) : 0;
        const mode = sec === 'bypass' ? (t < 1.6 ? 'all' : 'split') : (sec === 'fan' ? 'all' : 'core');
        air.update(t, { mode: mode === 'split' ? 'all' : mode, speed: sec === 'exhaust' ? 0.5 : 0.32, show: sec === 'fan' ? easeOut(range(t, 0.2, 1.0)) : 1 });
        const W = (x, y, z) => e.localToWorld(V(x, y, z));
        scene.updateMatrixWorld(true);
        // cameras: 3/4 from the open (front, +z) side
        const cams = {
          fan: [[2.6, 2.4, 3.8], [3.2, 2.0, 3.0], [0.9, 1.4, 0]],
          compressor: [[1.6, 2.1, 2.6], [-0.2, 2.0, 2.4], [0.5, 1.4, 0], [0.2, 1.4, 0]],
          fire: [[0.4, 1.9, 2.1], [-0.2, 1.8, 1.9], [-0.15, 1.4, 0]],
          exhaust: [[-0.6, 2.0, 2.5], [-2.0, 2.2, 3.2], [-1.0, 1.4, 0], [-1.6, 1.4, 0]],
          turbine: [[-0.2, 2.0, 2.4], [0.8, 2.4, 3.6], [-0.6, 1.4, 0], [0.2, 1.4, 0]],
          beats: [[0.2, 2.9, 5.2], [0.0, 2.9, 5.0], [0.1, 1.4, 0]],
          bypass: [[0.6, 2.8, 5.0], [1.6, 2.4, 3.8], [0.1, 1.4, 0], [0.4, 1.4, 0]],
        }[sec];
        const dur = { fan: 2.56, compressor: 6.72, fire: 2.56, exhaust: 2.88, turbine: 5.2, beats: 1.76, bypass: 6.32 }[sec];
        const k = easeInOut(range(t, 0, dur));
        const a = cams[0], b = cams[1], l0 = cams[2], l1 = cams[3] || cams[2];
        const s = shake(t, 0.6);
        const L3 = [lerp(l0[0], l1[0], k), lerp(l0[1], l1[1], k), lerp(l0[2], l1[2], k)], D = 1.75; // pull every engine camera back
        place(c, [L3[0] + (lerp(a[0], b[0], k) - L3[0]) * D + s[0], L3[1] + (lerp(a[1], b[1], k) - L3[1]) * D + s[1], L3[2] + (lerp(a[2], b[2], k) - L3[2]) * D], L3);
        c.fov = 40;
        const R = { dof: { focus: 3, aperture: 0, maxblur: 0 }, bloom: 0.6 };
        if (sec === 'fan') return { ...R, header: HD('01', 'FAN'), labels: [lab(t, 0.6, 'Fan', '~20 wide blades', W(1.3, 0.75, -0.1)), lab(t, 1.6, 'Air in', 'over a ton every second', W(2.2, 0.3, 0))] };
        if (sec === 'compressor') return { ...R, header: HD('02', 'COMPRESSOR'), labels: [lab(t, 0.7, 'Compressor', 'rows of spinning blades', W(0.6, 0.42, -0.1)), lab(t, 5.2, 'Squeezed air', 'pressure way up', W(0.05, 0.22, -0.05))] };
        if (sec === 'fire') return { ...R, header: HD('03', 'COMBUSTION'), labels: [lab(t, 0.4, 'Combustion chamber', 'fuel + fire', W(-0.15, 0.3, -0.05))] };
        if (sec === 'exhaust') return { ...R, header: HD('04', 'EXHAUST'), labels: [lab(t, 0.6, 'Hot gas', 'blasts out the back', W(-2.0, 0.2, -0.1))] };
        if (sec === 'turbine') return { ...R, header: HD('05', 'TURBINE'), labels: [lab(t, 0.9, 'Turbine', 'spun by the hot gas', W(-0.7, 0.4, -0.1)), lab(t, 2.6, 'Shaft', 'drives the fan + compressor', W(0.4, 0.05, 0.02))] };
        if (sec === 'beats') {
          const beats = [[0, 'SUCK', W(1.3, 0.6, 0)], [0.32, 'SQUEEZE', W(0.5, 0.3, 0)], [0.8, 'BANG', W(-0.15, 0.3, 0)], [1.2, 'BLOW', W(-1.6, 0.2, 0)]];
          const cur = beats.filter(x => t >= x[0]).pop();
          flash.position.copy(cur[2]).add(V(0, 0, 0.6)); flash.intensity = 6 * Math.max(0, 1 - (t - cur[0]) / 0.3);
          return { ...R, header: HD('IN SHORT', cur[1]), labels: [{ t: cur[1], s: '', p: cur[2], a: 1 }] };
        }
        return { ...R, header: HD('07', 'BYPASS'), labels: [lab(t, 1.6, 'Bypass air', 'most of the push', W(1.0, 0.75, -0.2)), lab(t, 2.6, 'Core', 'the fire part', W(0.3, 0.2, -0.05))] };
      },
    };
  };
}

// ---- next time: a fridge + follow ----
function shotTeaser({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 5] });
  const f = fridge(); scene.add(f);
  const cold = glowSprite(0x9fd0ff, 1.6); cold.position.set(0, 1.0, 0.7); scene.add(cold);
  const c = cam(34);
  return {
    scene, camera: c,
    update(t) {
      f.door.rotation.y = -1.1 * easeOut(range(t, 0.4, 1.4));
      f.rotation.y = -0.45 + t * 0.06;
      cold.material.opacity = 0.5 * easeOut(range(t, 0.5, 1.5));
      scene.updateMatrixWorld(true);
      const k = easeOut(range(t, 0, 1.2));
      place(c, [lerp(2.4, 1.9, k), lerp(2.3, 2.1, k), lerp(8.0, 7.0, k)], [0, 1.15, 0]);
      return { dof: { focus: 4.5, aperture: 0, maxblur: 0 }, bloom: 0.5, header: HD('NEXT', 'FRIDGE'),
        labels: [lab(t, 1.0, 'Fridge', 'tomorrow', f.localToWorld(V(0.3, 2.0, 0.5)))], cta: range(t, 0, 0.4), off: 60 };
    },
  };
}

export const SHOTS = [
  { start: 0.0, end: 4.48, build: planeShot('hook') },
  { start: 4.48, end: 6.32, build: planeShot('dive') },
  { start: 6.32, end: 8.88, build: engineShot('fan') },
  { start: 8.88, end: 15.6, build: engineShot('compressor') },
  { start: 15.6, end: 18.16, build: engineShot('fire') },
  { start: 18.16, end: 21.04, build: engineShot('exhaust') },
  { start: 21.04, end: 26.24, build: engineShot('turbine') },
  { start: 26.24, end: 28.0, build: engineShot('beats') },
  { start: 28.0, end: 32.16, build: planeShot('newton') },
  { start: 32.16, end: 38.48, build: engineShot('bypass') },
  { start: 38.48, end: DURATION + 1, build: shotTeaser },
];

import * as THREE from 'three';
import { glowSprite } from './props.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { airliner } from './jet.js';
import { wingSection, flow, arrow, runway, globe, satellite, surf } from './planes.js';

export const DURATION = 52.22;
export const CAPTIONS = [
  [0.00, 'A big jet'], [0.88, 'weighs as much'], [1.60, 'as dozens of elephants'], [3.52, "So why doesn't"], [4.32, 'it fall out'], [4.88, 'of the sky?'],
  [5.84, "Here's how planes"], [6.72, 'stay up'],
  [7.44, "It's all about"], [8.00, 'the wings'], [8.96, "They're curved on top"], [10.24, 'and tilted slightly'], [11.44, 'upward'],
  [12.08, 'As the plane'], [12.80, 'speeds forward'], [13.92, 'the wing pushes'], [14.88, 'air down'], [16.00, 'And pushing air'], [16.96, 'down pushes the wing'], [18.08, 'up'],
  [18.56, 'At the same time'], [19.84, 'air rushing over'], [20.72, 'the curved top'], [21.68, 'speeds up'], [22.56, 'and its pressure'], [23.28, 'drops'],
  [24.08, 'Higher pressure underneath'], [25.68, 'lower pressure on top'], [27.36, 'That push is called'], [28.40, 'lift'],
  [29.04, 'The faster you go'], [30.24, 'the more lift'], [31.04, 'you get'], [31.84, "That's why planes"], [32.88, 'need a long'], [33.52, 'runway'],
  [34.24, "The engines don't"], [35.20, 'lift the plane'], [36.56, 'They just keep'], [37.12, 'it moving fast'], [38.32, 'so the wings'], [39.12, 'can do their job'],
  [40.32, 'And a common myth'], [41.68, 'the air over'], [42.40, "the top doesn't"], [43.28, 'race to meet'], [44.00, 'the air underneath'], [45.44, 'It actually gets'], [46.56, 'there first'],
  [47.44, 'Follow'], [47.92, "and tomorrow I'll"], [49.04, 'show you how'], [49.76, 'GPS knows where'], [51.12, 'you are', 52.02],
];
export const FADES = [];
const lab = (lt, t0, t, sub, p) => ({ t, s: sub, p, a: range(lt, t0, t0 + 0.6) });
const HD = (a, b) => `<b>${a}</b> / ${b}`;

// plane in the air: hook (weight arrow), dive to wing, engines (thrust + lift)
function planeShot(kind, dur) {
  return ({ makeStage }) => {
    const scene = makeStage({ shadowSize: 6, sunDir: [-3, 8, 5] });
    const p = airliner(); scene.add(p);
    const down = arrow(0xff5a5a, 0.07); scene.add(down);
    const up = arrow(0x58a6ff, 0.07); scene.add(up);
    const thr = [arrow(0xF08A5D, 0.05), arrow(0xF08A5D, 0.05)]; thr.forEach(a => { a.rotation.z = -Math.PI / 2; scene.add(a); });
    const c = cam(34);
    return {
      scene, camera: c,
      update(t) {
        p.position.set(0, 1.9 + Math.sin(t * 1.3) * 0.05, 0); p.rotation.set(Math.sin(t * 0.9) * 0.03, 0, 0.03);
        p.engines.forEach(e => { e.fan.rotation.x = t * 30; });
        scene.updateMatrixWorld(true);
        const mid = p.localToWorld(V(-0.2, 0, 0));
        down.visible = kind === 'hook'; down.position.copy(mid).add(V(0, -0.4, 0)); down.rotation.z = Math.PI; down.setLen(1.2 * easeOut(range(t, 3.6, 4.3)) + 0.001);
        up.visible = kind === 'engines'; up.position.copy(p.localToWorld(V(-0.3, -0.1, -1.4))); up.setLen(1.4 * easeOut(range(t, 3.4, 4.2)) + 0.001);
        thr.forEach((a, i) => { a.visible = kind === 'engines'; a.position.copy(p.engines[i].localToWorld(V(0.45, 0, 0))); a.setLen(1.1 * easeOut(range(t, 0.5, 1.3)) + 0.001); });
        let pos, look;
        const k = easeInOut(range(t, 0, dur));
        if (kind === 'hook') { pos = [lerp(6.5, 5.0, k), lerp(3.6, 3.2, k), lerp(9.5, 8.5, k)]; look = [0, 1.6, 0]; }
        else if (kind === 'dive') { const w = p.localToWorld(V(-0.4, -0.15, -1.6)); pos = [lerp(5.0, w.x + 1.2, k), lerp(3.2, w.y + 1.6, k), lerp(8.5, w.z + 5.0, k)]; look = [lerp(0, w.x, k), lerp(1.6, w.y, k), lerp(0, w.z, k)]; }
        else { pos = [lerp(5.5, 4.5, k), lerp(3.4, 3.0, k), lerp(8.8, 8.0, k)]; look = [0.4, 1.6, 0]; }
        const s = shake(t, 0.5);
        place(c, [pos[0] + s[0], pos[1] + s[1], pos[2]], look);
        const R = { dof: { focus: 8, aperture: 0, maxblur: 0 }, bloom: 0.35 };
        if (kind === 'hook') return { ...R, header: HD('AIRLINER', 'HOW IT FLIES'), labels: [lab(t, 1.0, '300+ tons', 'big jets at takeoff', p.localToWorld(V(1.4, 0.3, 0))), lab(t, 3.8, 'Weight', 'pulls it down', down.position.clone().add(V(0, -0.8, 0)))] };
        if (kind === 'dive') return { ...R, header: HD('WING', 'CROSS-SECTION') };
        return { ...R, header: HD('06', 'THRUST VS LIFT'), labels: [lab(t, 0.8, 'Engines', 'thrust: forward', thr[0].position.clone().add(V(0.9, 0, 0))), lab(t, 3.6, 'Wings', 'lift: up', up.position.clone().add(V(0, 1.2, 0)))] };
      },
    };
  };
}

// the wing cross-section with air flowing past
function wingShot(sec, dur) {
  return ({ makeStage }) => {
    const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 6] });
    const root = new THREE.Group(); root.position.y = 1.6; scene.add(root);
    const w = wingSection(); root.add(w);
    const f = flow(); root.add(f);
    const lift = arrow(0x58a6ff, 0.06); lift.position.set(0, 0.25, 0.1); root.add(lift);
    const dws = [0, 1, 2].map(i => { const a = arrow(0xff8a5a, 0.035); a.position.set(1.4 + i * 0.35, -0.15 - i * 0.08, 0.1); a.rotation.z = Math.PI + 0.35; root.add(a); return a; });
    const lo = glowSprite(0x2f7cff, 1.4), hi = glowSprite(0xff4a20, 1.3); lo.position.set(-0.1, 0.55, 0.05); hi.position.set(-0.1, -0.5, 0.05); root.add(lo); root.add(hi);
    // myth: two tracer dots that start together at the leading edge
    const tr = [0x58a6ff, 0xff6a4a].map(cl => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.06, 24, 16), new THREE.MeshBasicMaterial({ color: cl, toneMapped: false })); root.add(m); return m; });
    const c = cam(36);
    return {
      scene, camera: c,
      update(t) {
        const on = sec === 'shape' ? easeOut(range(t, 3.0, 4.0)) * 0.6 : 1;
        f.update(t, { speed: 1.2, tint: sec === 'fast' ? easeOut(range(t, 1.0, 2.5)) : sec === 'pressure' ? 1 : 0, show: on, only: sec === 'fast' ? null : null });
        lift.visible = sec === 'push' || sec === 'pressure'; lift.setLen((sec === 'push' ? 1.3 * easeOut(range(t, 4.8, 5.6)) : 1.3 + 0.6 * easeOut(range(t, 3.0, 4.3))) + 0.001);
        dws.forEach((a, i) => { a.visible = sec === 'push'; a.setLen(0.5 * easeOut(range(t, 2.6 + i * 0.15, 3.3 + i * 0.15)) + 0.001); });
        lo.visible = hi.visible = sec === 'pressure'; lo.material.opacity = 0.55 * easeOut(range(t, 1.2, 2.0)); hi.material.opacity = 0.55 * easeOut(range(t, 0.2, 1.0));
        // myth tracers: top goes faster, so it reaches the trailing edge first
        tr.forEach((m, i) => {
          m.visible = sec === 'myth';
          const sp = i ? 0.38 : 0.62, u = clamp((t - 1.2) * sp, 0, 1.3), x = -1.05 + u * 2.1;
          const [uY, lY] = x > -1 && x < 1 ? surf(x) : [0, 0];
          m.position.set(x, i ? Math.min(lY, 0) - 0.08 : Math.max(uY, 0) + 0.08, 0.15);
        });
        root.updateMatrixWorld(true);
        const cams = {
          shape: [[0.8, 2.2, 9.6], [0.4, 2.0, 8.6]], push: [[0.9, 2.0, 10.2], [1.2, 1.9, 10.0]], fast: [[0.5, 2.3, 9.2], [0.4, 2.2, 8.8]],
          pressure: [[0.4, 1.8, 9.8], [0.4, 1.8, 9.4]], myth: [[0.5, 1.9, 9.2], [0.7, 1.8, 8.9]],
        }[sec];
        const k = easeInOut(range(t, 0, dur)), s = shake(t, 0.4);
        place(c, [lerp(cams[0][0], cams[1][0], k) + s[0], lerp(cams[0][1], cams[1][1], k) + s[1], lerp(cams[0][2], cams[1][2], k)], [0.4, 1.55, 0]);
        const R = { dof: { focus: 9, aperture: 0, maxblur: 0 }, bloom: 0.6, off: 40 };
        const W = (x, y) => root.localToWorld(V(x, y, 0.05));
        if (sec === 'shape') return { ...R, header: HD('01', 'WING SHAPE'), labels: [lab(t, 1.5, 'Curved top', '', W(-0.1, surf(-0.1)[0])), lab(t, 3.9, 'Tilted up', '~ a few degrees', W(-0.95, surf(-0.95)[0] + 0.02))] };
        if (sec === 'push') return { ...R, header: HD('02', 'PUSH AIR DOWN'), labels: [lab(t, 2.8, 'Air pushed down', '', W(2.0, -0.5)), lab(t, 4.9, 'Wing pushed up', '', W(0, 1.5))] };
        if (sec === 'fast') return { ...R, header: HD('03', 'FASTER ON TOP'), labels: [lab(t, 1.6, 'Faster air', 'over the top', W(0.1, 0.45)), lab(t, 3.7, 'Pressure drops', '', W(-0.3, 0.75))] };
        if (sec === 'pressure') return { ...R, header: HD('04', 'LIFT'), labels: [lab(t, 0.4, 'High pressure', 'underneath', W(-0.1, -0.55)), lab(t, 1.6, 'Low pressure', 'on top', W(-0.1, 0.6)), lab(t, 3.4, 'Lift', 'the push up', W(0, 2.2))] };
        return { ...R, header: HD('MYTH', 'EQUAL TIME? NO'), labels: [lab(t, 1.4, 'Top air', 'gets there first', tr[0].getWorldPosition(V())), lab(t, 2.2, 'Bottom air', 'still on its way', tr[1].getWorldPosition(V()))] };
      },
    };
  };
}

// takeoff roll: faster -> more lift -> off the ground
function shotRunway({ makeStage }) {
  const scene = makeStage({ shadowSize: 10, sunDir: [-4, 9, 5] });
  scene.add(runway(140));
  const p = airliner(); scene.add(p);
  const up = arrow(0x58a6ff, 0.07); scene.add(up);
  const c = cam(36);
  return {
    scene, camera: c,
    update(t) {
      const x = -6 + 1.2 * t * t; // speeding up
      const rot = easeInOut(range(t, 3.0, 4.0)) * 0.14, climb = Math.max(0, t - 3.6) ** 2 * 0.35;
      p.position.set(x, 0.62 + climb, 0); p.rotation.set(0, 0, rot);
      p.engines.forEach(e => { e.fan.rotation.x = t * 40; });
      scene.updateMatrixWorld(true);
      up.position.copy(p.localToWorld(V(-0.3, -0.1, -1.4))); up.setLen(0.2 + 1.3 * clamp(t / 4.2) + 0.001);
      place(c, [x + 3.5, 1.6, 7.2], [x + 0.5, 1.0 + climb * 0.6, 0]);
      return { dof: { focus: 7, aperture: 0, maxblur: 0 }, bloom: 0.4, header: HD('05', 'SPEED = LIFT'),
        labels: [lab(t, 0.6, 'Lift', 'grows with speed', up.position.clone().add(V(0, 1.0, 0))), lab(t, 3.0, 'Runway', 'room to get fast', V(x - 2.5, 0.05, 1.2))] };
    },
  };
}

// next time: GPS satellite around a globe + follow
function shotTeaser({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 5] });
  const gl = globe(); gl.position.y = 1.6; scene.add(gl);
  const sats = [0, 1, 2].map(() => { const s = satellite(); s.scale.setScalar(0.8); scene.add(s); return s; });
  const c = cam(34);
  return {
    scene, camera: c,
    update(t) {
      gl.rotation.y = t * 0.15;
      sats.forEach((s, i) => { const a = t * 0.35 + i * 2.1, tilt = 0.5 + i * 0.4; s.position.set(Math.cos(a) * 1.7, 1.6 + Math.sin(a) * Math.sin(tilt) * 1.7, Math.sin(a) * Math.cos(tilt) * 1.7); s.lookAt(V(0, 1.6, 0)); });
      scene.updateMatrixWorld(true);
      const k = easeOut(range(t, 0, 1.2));
      place(c, [lerp(1.6, 1.2, k), lerp(3.0, 2.7, k), lerp(9.0, 8.2, k)], [0, 1.6, 0]);
      return { dof: { focus: 5.8, aperture: 0, maxblur: 0 }, bloom: 0.5, header: HD('NEXT', 'GPS'),
        labels: [lab(t, 1.0, 'GPS satellites', 'tomorrow', sats[0].position.clone())], cta: range(t, 0, 0.4), off: 60 };
    },
  };
}

export const SHOTS = [
  { start: 0.0, end: 5.84, build: planeShot('hook', 5.84) },
  { start: 5.84, end: 7.44, build: planeShot('dive', 1.6) },
  { start: 7.44, end: 12.08, build: wingShot('shape', 4.64) },
  { start: 12.08, end: 18.56, build: wingShot('push', 6.48) },
  { start: 18.56, end: 24.08, build: wingShot('fast', 5.52) },
  { start: 24.08, end: 29.04, build: wingShot('pressure', 4.96) },
  { start: 29.04, end: 34.24, build: shotRunway },
  { start: 34.24, end: 40.32, build: planeShot('engines', 6.08) },
  { start: 40.32, end: 47.44, build: wingShot('myth', 7.12) },
  { start: 47.44, end: DURATION + 1, build: shotTeaser },
];

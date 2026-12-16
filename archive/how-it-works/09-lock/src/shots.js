import * as THREE from 'three';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { lockCut, key, padlock, camera3d, RIGHT, WRONG, PX, SHEAR } from './lock.js';

export const DURATION = 46.92;
export const CAPTIONS = [
  [0.00, 'Your key is basically'], [1.28, 'a password made'], [2.32, 'of metal'], [3.12, "Here's how a lock"], [4.00, 'and key work'],
  [5.04, 'Inside the lock'], [6.00, 'is a cylinder'], [6.88, 'called the plug'], [8.08, 'If the plug turns'], [9.20, 'the lock opens'],
  [10.40, 'Little spring-loaded'], [11.60, 'pins drop down'], [12.64, 'into the plug'], [13.60, 'and stop it from'], [14.56, 'turning'],
  [15.20, 'Each pin is split'], [16.24, 'in two'], [16.96, 'and every split'], [17.92, 'sits at a different'], [18.64, 'height'],
  [19.20, 'When you slide'], [19.84, 'in the right key'], [21.12, 'its bumps push'], [22.16, 'every pin up'], [22.88, 'to exactly the right'], [24.00, 'height'],
  [24.56, 'Now every split'], [25.60, 'lines up with the'], [26.32, 'edge of the plug'], [27.52, 'called the shear'], [28.32, 'line'],
  [28.88, 'Nothing is blocking'], [29.92, 'it anymore'], [30.56, 'so the plug'], [31.20, 'turns'], [31.92, 'Click'],
  [32.56, 'Wrong key?'], [33.68, 'Even one pin'], [34.56, 'too high or too'], [35.28, 'low'], [35.60, 'and the plug'], [36.24, 'stays stuck'],
  [37.20, 'This design is over'], [38.37, '150'], [39.52, 'years old'], [40.40, 'and you probably'], [41.28, 'used one today'],
  [42.48, 'Follow'], [43.04, "and tomorrow I'll"], [44.32, 'show you how'], [44.88, 'a camera takes'], [45.68, 'a photo', 46.72],
];
export const FADES = [];
const lab = (lt, t0, t, sub, p) => ({ t, s: sub, p, a: range(lt, t0, t0 + 0.6) });
const HD = (a, b) => `<b>${a}</b> / ${b}`;

function shotPadlock(kind) {
  return ({ makeStage }) => {
    const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 5] });
    const pl = padlock(); pl.position.set(-0.2, 1.3, 0); pl.scale.setScalar(1.3); scene.add(pl);
    const k = key(RIGHT); k.scale.setScalar(0.28); scene.add(k);
    const c = cam(34);
    return {
      scene, camera: c,
      update(t) {
        const ins = easeOut(range(t, kind === 'hook' ? 0.4 : 0, kind === 'hook' ? 2.2 : 0.01));
        k.position.set(lerp(1.3, 0.25, ins), 1.17, 0.38); k.rotation.set(Math.PI / 2, 0, Math.PI); // key into the keyhole from the front
        k.rotation.set(0, -Math.PI / 2, 0); k.position.set(-0.2, 1.17, lerp(1.6, 0.95, ins));
        const open = kind === 'old' ? easeOut(range(t, 0.6, 1.2)) : 0;
        pl.shackle.position.y = open * 0.18; pl.shackle.rotation.y = open * 0.6;
        k.rotation.z = kind === 'old' ? -easeOut(range(t, 0.2, 0.6)) * Math.PI / 2 : 0;
        pl.rotation.y = kind === 'hook' ? -0.5 + t * 0.06 : -0.3;
        scene.updateMatrixWorld(true);
        const kk = easeInOut(range(t, 0, kind === 'hook' ? 3.12 : 5.28));
        place(c, [lerp(1.6, 1.1, kk), lerp(2.0, 1.8, kk), lerp(4.4, 3.8, kk)], [-0.1, 1.35, 0.2]);
        const R = { dof: { focus: 3.8, aperture: 0, maxblur: 0 }, bloom: 0.4 };
        if (kind === 'hook') return { ...R, header: HD('LOCK + KEY', 'HOW IT WORKS'), labels: [lab(t, 1.2, 'Key', 'a password made of metal', k.localToWorld(V(-1.95, 0, -0.25)))] };
        return { ...R, header: HD('PIN TUMBLER', '150+ YEARS OLD'), labels: [lab(t, 1.2, 'Pin-tumbler lock', 'Linus Yale Jr., 1860s', pl.localToWorld(V(0.3, 0.1, 0.1)))] };
      },
    };
  };
}

// the cut-away lock
const CAMS = {
  reveal: [[1.8, 1.4, 4.8], [0.6, 0.9, 4.4], [0, 0.3, -0.2]], plug: [[0.4, 0.8, 4.2], [0.2, 0.6, 3.8], [0, 0.1, -0.2]],
  pins: [[0.2, 1.0, 4.0], [0.0, 0.9, 3.6], [0, 0.4, -0.2]], split: [[0.3, 0.7, 2.6], [0.1, 0.6, 2.3], [0, 0.3, -0.2]],
  insert: [[-0.6, 0.8, 4.4], [0.0, 0.8, 4.0], [-0.3, 0.3, -0.2]], shear: [[0.0, 0.6, 3.0], [0.0, 0.5, 2.6], [0, 0.34, -0.2]],
  turn: [[1.6, 0.9, 3.8], [2.4, 1.0, 3.4], [0, 0.2, -0.2]], wrong: [[0.2, 0.7, 3.4], [0.1, 0.6, 3.0], [0, 0.3, -0.2]],
};
function cutShot(sec, dur) {
  return ({ makeStage }) => {
    const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 6] });
    const L = lockCut(); L.position.y = 0.2; scene.add(L);
    const kR = key(RIGHT), kW = key(WRONG, 0xc9ced6); L.add(kR); L.add(kW);
    const c = cam(36);
    return {
      scene, camera: c,
      update(t) {
        let st = { drop: 1 }, kx = null, useW = false, ang = 0;
        if (sec === 'reveal' || sec === 'plug') st = { drop: 0, plugGlow: sec === 'plug' ? 0.6 * easeOut(range(t, 1.6, 2.4)) : 0, angle: sec === 'plug' ? 0.5 * easeOut(range(t, 3.2, 3.8)) * (1 - easeIn(range(t, 4.4, 5.0))) : 0 };
        if (sec === 'pins') st = { drop: easeOut(range(t, 0.6, 2.0)), angle: 0.06 * Math.sin(clamp((t - 3.2) / 1.2) * Math.PI * 3) };
        if (sec === 'split') st = { drop: 1, glowPin: Math.floor(t / 0.7) % 5, glow: 1.2 };
        if (sec === 'insert') kx = lerp(-2.6, 0, easeInOut(range(t, 0.6, 4.4)));
        if (sec === 'shear') { kx = 0; st = { shearK: easeOut(range(t, 2.6, 3.4)) }; }
        if (sec === 'turn') { kx = 0; ang = -easeInOut(range(t, 2.0, 2.9)) * Math.PI / 2; st = { shearK: 1 - easeOut(range(t, 0, 0.6)) }; }
        if (sec === 'wrong') { useW = true; kx = lerp(-2.6, 0, easeInOut(range(t, 0.2, 1.8))); st = { glowPin: 2, glow: t > 2.0 ? 1.6 : 0, shearK: t > 2.0 ? 0.8 : 0, angle: t > 2.6 ? -0.06 * Math.sin(clamp((t - 2.6) / 1.2) * Math.PI * 3) : 0 }; }
        const kk = useW ? kW : kR;
        kR.visible = kx !== null && !useW; kW.visible = kx !== null && useW;
        if (kx !== null) { kk.position.set(kx, 0, 0); kk.rotation.x = ang; }
        L.set({ ...st, angle: st.angle ?? ang, prof: kx !== null ? kk.prof : null, keyX: kx ?? 0 });
        scene.updateMatrixWorld(true);
        const [a, b, l] = CAMS[sec], k = easeInOut(range(t, 0, dur)), s = shake(t, 0.3);
        const L3 = [l[0], l[1] + 0.2, l[2]], Dd = 1.7; // pull every lock camera back
        place(c, [L3[0] + (lerp(a[0], b[0], k) - L3[0]) * Dd + s[0], L3[1] + (lerp(a[1], b[1], k) - L3[1]) * Dd + s[1], L3[2] + (lerp(a[2], b[2], k) - L3[2]) * Dd], L3);
        const W = (x, y, z = 0) => L.localToWorld(V(x, y, z));
        const R = { dof: { focus: 6, aperture: 0, maxblur: 0 }, bloom: 0.5, off: 40 };
        if (sec === 'reveal') return { ...R, header: HD('LOCK', 'CUTAWAY') };
        if (sec === 'plug') return { ...R, header: HD('01', 'THE PLUG'), labels: [lab(t, 1.8, 'Plug', 'turns = unlocked', W(0.95, 0.1))] };
        if (sec === 'pins') return { ...R, header: HD('02', 'PINS'), labels: [lab(t, 1.2, 'Spring', 'pushes down', W(PX[4], 0.85)), lab(t, 1.8, 'Pins', 'block the plug', W(PX[3], 0.4)), lab(t, 3.4, 'Stuck', "can't turn", W(0.95, -0.05))] };
        if (sec === 'split') return { ...R, header: HD('03', 'SPLIT PINS'), labels: [lab(t, 0.4, 'Key pin', 'different lengths', W(PX[2], 0.0)), lab(t, 1.6, 'Driver pin', '', W(PX[2], 0.55))] };
        if (sec === 'insert') return { ...R, header: HD('04', 'RIGHT KEY'), labels: [lab(t, 1.6, 'Right key', 'bumps lift each pin', kR.localToWorld(V(0.6, -0.1, -0.21)))] };
        if (sec === 'shear') return { ...R, header: HD('05', 'SHEAR LINE'), labels: [lab(t, 2.8, 'Shear line', 'every split lines up', W(0.95, SHEAR))] };
        if (sec === 'turn') return { ...R, header: HD('06', 'CLICK'), labels: [lab(t, 2.4, 'Plug turns', 'unlocked', W(0.95, -0.2))] };
        return { ...R, header: HD('07', 'WRONG KEY'), labels: [lab(t, 2.0, 'One pin off', 'blocks the plug', W(PX[2], SHEAR + 0.02)), lab(t, 3.0, 'Stuck', '', W(0.95, -0.05))] };
      },
    };
  };
}

function shotTeaser({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 5] });
  const cm = camera3d(); cm.position.y = 1.3; scene.add(cm);
  const c = cam(34);
  return {
    scene, camera: c,
    update(t) {
      cm.rotation.y = -0.5 + t * 0.08;
      scene.updateMatrixWorld(true);
      const k = easeOut(range(t, 0, 1.2));
      place(c, [lerp(1.6, 1.2, k), lerp(2.0, 1.8, k), lerp(4.6, 4.0, k)], [0, 1.3, 0]);
      return { dof: { focus: 4, aperture: 0, maxblur: 0 }, bloom: 0.4, header: HD('NEXT', 'CAMERA'), labels: [lab(t, 1.0, 'Camera', 'tomorrow', cm.localToWorld(V(-0.15, 0.55, 0)))], cta: range(t, 0, 0.4), off: 60 };
    },
  };
}

export const SHOTS = [
  { start: 0.0, end: 3.12, build: shotPadlock('hook') },
  { start: 3.12, end: 5.04, build: cutShot('reveal', 1.92) },
  { start: 5.04, end: 10.4, build: cutShot('plug', 5.36) },
  { start: 10.4, end: 15.2, build: cutShot('pins', 4.8) },
  { start: 15.2, end: 19.2, build: cutShot('split', 4.0) },
  { start: 19.2, end: 24.56, build: cutShot('insert', 5.36) },
  { start: 24.56, end: 28.88, build: cutShot('shear', 4.32) },
  { start: 28.88, end: 32.56, build: cutShot('turn', 3.68) },
  { start: 32.56, end: 37.2, build: cutShot('wrong', 4.64) },
  { start: 37.2, end: 42.48, build: shotPadlock('old') },
  { start: 42.48, end: DURATION + 1, build: shotTeaser },
];

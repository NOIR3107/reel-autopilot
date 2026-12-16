import * as THREE from 'three';
import { glowSprite } from './props.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { globe, satellite } from './planes.js';
import { phone, mapScreen, clockFace, shell, finger } from './gps.js';

export const DURATION = 57.12;
export const CAPTIONS = [
  [0.00, 'Your phone knows'], [1.04, 'where you are'], [1.92, 'to within a few'], [2.72, 'meters'], [3.44, 'using satellites'], [4.40, '20,000 kilometers'], [6.08, 'up'],
  [6.64, "Here's how GPS"], [7.84, 'works'],
  [8.56, 'About 30 GPS'], [10.00, 'satellites circle the Earth'], [11.92, 'Each one carries'], [12.96, 'an atomic clock'],
  [14.32, 'Every moment'], [15.20, 'each satellite broadcasts'], [16.88, 'the exact time'], [18.00, 'and where it is'],
  [19.20, 'Your phone hears'], [20.08, 'that signal a tiny'], [21.36, 'moment later'], [22.64, 'Radio travels at the'], [24.00, 'speed of light'], [25.04, 'so that delay'], [25.92, 'tells you the distance'],
  [27.20, 'One satellite puts'], [28.32, 'you somewhere on a'], [29.12, 'giant sphere'], [30.24, 'Two narrow it to'], [31.36, 'a circle'], [32.32, 'Three'], [32.72, 'to a point'],
  [33.68, 'A fourth satellite'], [34.72, 'fixes the error'], [35.68, "in your phone's"], [36.40, 'cheap clock'],
  [37.36, "And here's the wild"], [38.48, 'part'], [39.20, 'Those satellite clocks'], [40.48, 'tick faster'], [41.52, "because of Einstein's"], [42.88, 'relativity'], [43.92, 'Without a fix'], [45.28, 'GPS would drift'], [46.80, 'by about 10'], [47.60, 'kilometers a day'],
  [48.88, 'Your phone never'], [49.68, 'sends anything up'], [51.04, 'It just listens'],
  [52.32, 'Follow'], [52.88, "and tomorrow I'll"], [54.08, 'show you how'], [54.64, 'a touchscreen feels'], [55.92, 'your finger', 56.92],
];
export const FADES = [];
const lab = (lt, t0, t, sub, p) => ({ t, s: sub, p, a: range(lt, t0, t0 + 0.6) });
const HD = (a, b) => `<b>${a}</b> / ${b}`;
const C0 = V(0, 1.6, 0), R0 = 1.0;                         // Earth centre, radius
const ME = V(0.35, 0.55, 0.76).normalize();                 // where "you" are, on the surface
const meAt = () => C0.clone().addScaledVector(ME, R0);
// orbit: 6 planes x 5 satellites, radius 2.3 (not to scale: real GPS is ~4x Earth's radius out)
function orbitPos(i, t, R = 2.3) { const pl = Math.floor(i / 5), j = i % 5; const inc = 0.96, node = pl * Math.PI / 3, a = t * 0.12 + j * 2 * Math.PI / 5 + pl * 0.5;
  const p = V(Math.cos(a) * R, 0, Math.sin(a) * R); p.applyAxisAngle(V(1, 0, 0), inc); p.applyAxisAngle(V(0, 1, 0), node); return p.add(C0); }
const FIX = [V(-0.6, 1.95, 1.2), V(1.95, 0.7, 0.7), V(0.6, 0.15, 2.0), V(1.3, 2.0, -0.4)].map(v => v.normalize().multiplyScalar(2.3).add(C0)); // 4 sats we use

function space(scene, n = 30) {
  const g = globe(); g.position.copy(C0); scene.add(g);
  const sats = []; for (let i = 0; i < n; i++) { const s = satellite(); s.scale.setScalar(0.45); scene.add(s); sats.push(s); }
  const lm = new THREE.LineBasicMaterial({ color: 0x8fb6ff, transparent: true, opacity: 0.18 });
  const rings = []; for (let pl = 0; pl < 6; pl++) { const pts = []; for (let k = 0; k <= 96; k++) { const a = k / 96 * Math.PI * 2, p = V(Math.cos(a) * 2.3, 0, Math.sin(a) * 2.3); p.applyAxisAngle(V(1, 0, 0), 0.96); p.applyAxisAngle(V(0, 1, 0), pl * Math.PI / 3); pts.push(p.add(C0)); } const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), lm); scene.add(l); rings.push(l); }
  const me = glowSprite(0x58ffa0, 0.35); scene.add(me); me.position.copy(meAt());
  return { g, sats, lm, me, place(t, fixed = false) { sats.forEach((s, i) => { s.position.copy(fixed && i < 4 ? FIX[i] : orbitPos(i, t)); s.lookAt(C0); }); } };
}

// S1: the phone with its blue dot
function shotPhone({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 5] });
  const p = phone(); p.position.set(0, 1.5, 0); scene.add(p);
  const c = cam(34);
  return {
    scene, camera: c,
    update(t) {
      p.redraw(t); p.rotation.y = -0.25 + t * 0.06; p.rotation.x = -0.1;
      scene.updateMatrixWorld(true);
      const k = easeInOut(range(t, 0, 3.44));
      place(c, [lerp(1.0, 0.6, k), lerp(2.0, 1.8, k), lerp(4.2, 3.4, k)], [0, 1.5, 0]);
      return { dof: { focus: 3.6, aperture: 0, maxblur: 0 }, bloom: 0.3, header: HD('GPS', 'HOW IT WORKS'), labels: [lab(t, 1.6, 'You', 'within a few meters', p.localToWorld(V(0, 0.0, 0.06)))] };
    },
  };
}

// space shots
function spaceShot(sec, dur) {
  return ({ makeStage }) => {
    const scene = makeStage({ shadowSize: 4, sunDir: [-3, 8, 6] });
    const S = space(scene, 30);
    const pulse = glowSprite(0xff6a8a, 0.35); scene.add(pulse);
    const rings = [0, 1, 2].map(() => { const r = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 24), new THREE.MeshBasicMaterial({ color: 0xff6a8a, wireframe: true, transparent: true, toneMapped: false })); scene.add(r); return r; });
    const shells = [0, 1, 2, 3].map(i => { const s = shell([0x58a6ff, 0xF08A5D, 0x58ffa0, 0xffd28a][i]); s.position.copy(FIX[i]); s.scale.setScalar(FIX[i].distanceTo(meAt())); scene.add(s); return s; });
    const c = cam(36);
    return {
      scene, camera: c,
      update(t) {
        const fixed = ['signal', 'spheres', 'fourth', 'listen'].includes(sec);
        S.place(sec === 'count' ? t + 3 : 5, fixed);
        S.g.rotation.y = t * 0.03;
        S.lm.opacity = fixed ? 0.08 : 0.2;
        S.sats.forEach((s, i) => { s.visible = !fixed || i < 4 || sec === 'listen'; });
        const sat = S.sats[0];
        // broadcast rings
        rings.forEach((r, i) => { const k = ((t * 0.5 + i / 3) % 1); r.visible = sec === 'broadcast'; r.position.copy(sat.position); r.scale.setScalar(0.1 + k * 2.2); r.material.opacity = 0.35 * (1 - k); });
        // signal pulse from satellite 0 to you
        const k1 = range(t, 0.6, 2.8) % 1;
        pulse.visible = sec === 'signal' || sec === 'listen'; pulse.position.lerpVectors(sec === 'listen' ? S.sats[(Math.floor(t * 1.4)) % 4].position : sat.position, meAt(), sec === 'listen' ? (t * 1.4) % 1 : k1);
        // spheres: one, two, three, four
        const sk = sec === 'spheres' ? [easeOut(range(t, 0.2, 1.0)), easeOut(range(t, 3.2, 4.0)), easeOut(range(t, 5.2, 5.8)), 0] : sec === 'fourth' ? [0.6, 0.6, 0.6, easeOut(range(t, 0.2, 0.9))] : [0, 0, 0, 0];
        shells.forEach((s, i) => s.fade(sk[i]));
        S.me.scale.setScalar(sec === 'fourth' ? lerp(0.6, 0.18, easeOut(range(t, 1.0, 2.2))) : sec === 'spheres' ? lerp(0.9, 0.3, easeOut(range(t, 5.2, 6.2))) : 0.3);
        scene.updateMatrixWorld(true);
        const cams = {
          wide: [[0.6, 2.6, 9.5], [0.4, 2.4, 8.5], C0, C0], count: [[2.0, 3.6, 8.5], [2.8, 3.4, 7.6], C0, sat.position],
          broadcast: [[sat.position.x + 1.6, sat.position.y + 0.8, sat.position.z + 3.2], [sat.position.x + 2.6, sat.position.y + 0.6, sat.position.z + 5.2], sat.position, sat.position],
          signal: [[1.8, 3.0, 8.2], [1.4, 2.6, 7.4], C0, meAt()], spheres: [[5.6, 5.4, 15.0], [5.0, 4.8, 13.6], meAt(), meAt()],
          fourth: [[5.0, 4.8, 13.6], [3.4, 3.2, 9.0], meAt(), meAt()], listen: [[1.4, 2.6, 6.4], [1.2, 2.3, 5.6], meAt(), meAt()],
        }[sec];
        const k = easeInOut(range(t, 0, dur)), sh = shake(t, 0.4);
        const L3 = cams[2].clone().lerp(cams[3], k);
        place(c, [lerp(cams[0][0], cams[1][0], k) + sh[0], lerp(cams[0][1], cams[1][1], k) + sh[1], lerp(cams[0][2], cams[1][2], k)], [L3.x, L3.y, L3.z]);
        const R = { dof: { focus: 8, aperture: 0, maxblur: 0 }, bloom: 0.55 };
        if (sec === 'wide') return { ...R, header: HD('GPS', 'SATELLITES'), labels: [lab(t, 0.2, 'Satellites', '~20,000 km up', S.sats[2].position.clone())] };
        if (sec === 'count') return { ...R, header: HD('01', 'THE SATELLITES'), labels: [lab(t, 0.8, '~30 satellites', '6 orbits', S.sats[7].position.clone()), lab(t, 3.4, 'Atomic clock', 'on board each one', sat.position.clone())] };
        if (sec === 'broadcast') return { ...R, header: HD('02', 'BROADCAST'), labels: [lab(t, 1.0, 'Signal', 'exact time + my position', sat.position.clone().add(V(0.6, 0.3, 0)))] };
        if (sec === 'signal') return { ...R, header: HD('03', 'DELAY = DISTANCE'), labels: [lab(t, 0.8, 'Signal', 'light speed', pulse.position.clone()), lab(t, 3.4, '~0.07 s trip', '20,000 km', meAt())] };
        if (sec === 'spheres') return { ...R, header: HD('04', ['ONE: A SPHERE', 'TWO: A CIRCLE', 'THREE: A POINT'][t < 3.1 ? 0 : t < 5.1 ? 1 : 2]), labels: [lab(t, 5.6, 'You', 'right here', meAt())] };
        if (sec === 'fourth') return { ...R, header: HD('05', 'FOURTH SATELLITE'), labels: [lab(t, 0.6, '4th satellite', "fixes your phone's clock", S.sats[3].position.clone())] };
        return { ...R, header: HD('07', 'RECEIVE ONLY'), labels: [lab(t, 0.5, 'Your phone', 'just listens', meAt())] };
      },
    };
  };
}

// S8: two clocks, then the dot drifting away
function shotEinstein({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 5] });
  const a = clockFace(0xfff3d6), b = clockFace(); a.position.set(-0.55, 2.1, 0); b.position.set(0.55, 2.1, 0); scene.add(a); scene.add(b);
  const sat = satellite(); sat.scale.setScalar(0.6); sat.position.set(-0.55, 2.75, 0); scene.add(sat);
  const g = globe(); g.position.set(0, 1.0, 0); g.scale.setScalar(0.9); scene.add(g);
  const pin = glowSprite(0x58ffa0, 0.3), truth = glowSprite(0xffffff, 0.2); scene.add(pin); scene.add(truth);
  const c = cam(36);
  return {
    scene, camera: c,
    update(t) {
      a.set(t * 7.5 * 1.15); b.set(t * 7.5); // exaggerated: real difference is 38 millionths of a second a day
      const drift = easeIn(range(t, 6.8, 11.0));
      const n0 = V(0.2, 0.5, 0.84).normalize(), n1 = n0.clone().applyAxisAngle(V(0, 1, 0), drift * 0.9);
      truth.position.copy(g.position).addScaledVector(n0, 0.92); pin.position.copy(g.position).addScaledVector(n1, 0.92);
      const showG = t > 6.3; g.visible = pin.visible = truth.visible = showG; a.visible = b.visible = sat.visible = !showG;
      scene.updateMatrixWorld(true);
      const k = easeInOut(range(t, 0, 11.52));
      place(c, showG ? [0.6, 1.8, 4.6] : [lerp(0.2, 0, k), 2.4, lerp(5.4, 4.8, k)], showG ? [0, 1.1, 0] : [0, 2.3, 0]);
      const R = { dof: { focus: 4, aperture: 0, maxblur: 0 }, bloom: 0.5, header: HD('06', 'EINSTEIN'), off: 20 };
      if (!showG) return { ...R, labels: [lab(t, 1.8, 'Satellite clock', 'ticks faster', a.position.clone().add(V(0, 0.3, 0))), lab(t, 2.6, 'Clock on Earth', '', b.position.clone().add(V(0, 0.3, 0))), lab(t, 4.4, '+38 µs a day', 'tiny, but it adds up', b.position.clone().add(V(0.2, -0.3, 0)))] };
      return { ...R, labels: [lab(t, 7.0, 'Where you are', '', truth.position.clone()), lab(t, 8.6, 'Where GPS says', '~10 km off per day', pin.position.clone())] };
    },
  };
}

// next time: a finger on a touchscreen + follow
function shotTeaser({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 5] });
  const p = phone((c, W, H, t) => { c.fillStyle = '#101216'; c.fillRect(0, 0, W, H); const r = ((t * 1.2) % 1) * 160; c.strokeStyle = `rgba(88,166,255,${1 - r / 160})`; c.lineWidth = 6; c.beginPath(); c.arc(180, 420, r, 0, 7); c.stroke(); c.fillStyle = '#58a6ff'; c.beginPath(); c.arc(180, 420, 14, 0, 7); c.fill(); });
  p.position.set(0, 1.5, 0); p.rotation.x = -0.2; scene.add(p);
  const f = finger(); scene.add(f);
  const c = cam(34);
  return {
    scene, camera: c,
    update(t) {
      p.redraw(t);
      const tap = Math.abs(Math.sin(t * Math.PI * 1.2)) ** 3;
      scene.updateMatrixWorld(true);
      const tip = p.localToWorld(V(0, 0.0, 0.07));
      f.scale.setScalar(0.7); f.position.copy(tip).add(V(0.0, 0.0, 0.03 + 0.25 * (1 - tap))); f.rotation.set(-1.1, 0, 0.7);
      const k = easeOut(range(t, 0, 1.2));
      place(c, [lerp(1.4, 1.0, k), lerp(2.2, 2.0, k), lerp(4.4, 3.8, k)], [0, 1.45, 0]);
      return { dof: { focus: 3.8, aperture: 0, maxblur: 0 }, bloom: 0.4, header: HD('NEXT', 'TOUCHSCREEN'), labels: [lab(t, 1.0, 'Touchscreen', 'tomorrow', p.localToWorld(V(0.3, 0.6, 0.06)))], cta: range(t, 0, 0.4), off: 60 };
    },
  };
}

export const SHOTS = [
  { start: 0.0, end: 3.44, build: shotPhone },
  { start: 3.44, end: 8.56, build: spaceShot('wide', 5.12) },
  { start: 8.56, end: 14.32, build: spaceShot('count', 5.76) },
  { start: 14.32, end: 19.2, build: spaceShot('broadcast', 4.88) },
  { start: 19.2, end: 27.2, build: spaceShot('signal', 8.0) },
  { start: 27.2, end: 33.68, build: spaceShot('spheres', 6.48) },
  { start: 33.68, end: 37.36, build: spaceShot('fourth', 3.68) },
  { start: 37.36, end: 48.88, build: shotEinstein },
  { start: 48.88, end: 52.32, build: spaceShot('listen', 3.44) },
  { start: 52.32, end: DURATION + 1, build: shotTeaser },
];

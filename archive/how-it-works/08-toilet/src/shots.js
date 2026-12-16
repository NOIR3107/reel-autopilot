import * as THREE from 'three';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { toilet } from './touch.js';
import { xrayToilet, TRAP, WEIR } from './flush.js';

export const DURATION = 47.99;
export const CAPTIONS = [
  [0.00, 'A toilet flush'], [1.04, 'has no pump'], [1.76, 'and no motor'], [2.88, "It's powered by one"], [4.16, 'clever bend in a'], [5.20, 'pipe'],
  [5.84, "Here's how a toilet"], [6.88, 'flushes'],
  [7.60, 'Press the handle'], [8.72, 'and a rubber'], [9.44, 'flap at the bottom'], [10.40, 'of the tank'], [10.96, 'lifts up'],
  [11.76, 'About six liters'], [12.88, 'of water dump'], [13.84, 'into the bowl'], [14.56, 'in a few seconds'],
  [15.60, 'The water rises'], [16.72, 'over the top'], [17.28, 'of the S-shaped'], [18.32, 'pipe behind the bowl'], [19.76, 'and fills it completely'],
  [21.28, 'That starts a siphon'], [22.80, 'The falling water'], [23.92, 'sucks everything in the'], [25.04, 'bowl down the drain'],
  [26.40, 'When the bowl'], [27.20, 'runs low'], [28.16, 'air gets into'], [29.04, 'the pipe and breaks'], [30.00, 'the siphon'], [31.04, "That's the gurgle"], [32.00, 'at the end'],
  [32.72, 'Then a float'], [33.44, 'drops'], [34.16, 'opens a valve'], [35.12, 'and refills the tank'], [36.64, 'until it rises'], [37.68, 'and shuts it off'],
  [38.72, 'And that bend'], [39.52, 'always keeps some'], [40.40, 'water in the bowl'], [41.68, 'which blocks the smell'], [42.96, 'from the sewer'],
  [43.92, 'Follow'], [44.40, "and tomorrow I'll"], [45.52, 'show you how'], [46.08, 'a lock and key'], [47.04, 'work', 47.79],
];
export const FADES = [];
const lab = (lt, t0, t, sub, p) => ({ t, s: sub, p, a: range(lt, t0, t0 + 0.6) });
const HD = (a, b) => `<b>${a}</b> / ${b}`;

function shotHook({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 5] });
  const tl = toilet(); tl.scale.setScalar(1.8); scene.add(tl);
  const c = cam(34);
  return {
    scene, camera: c,
    update(t) {
      tl.rotation.y = 0.6 - t * 0.05;
      scene.updateMatrixWorld(true);
      const k = easeInOut(range(t, 0, 2.88));
      place(c, [lerp(2.4, 2.0, k), lerp(2.8, 2.5, k), lerp(5.6, 5.0, k)], [0, 0.9, 0]);
      return { dof: { focus: 5, aperture: 0, maxblur: 0 }, bloom: 0.4, header: HD('TOILET', 'HOW IT FLUSHES'), labels: [lab(t, 0.9, 'No pump', 'no motor', tl.localToWorld(V(0, 0.83, -0.36)))] };
    },
  };
}

// state of the X-ray toilet over a shot
const S = {
  bend:   t => ({ t }),
  press:  t => ({ t, handleK: easeOut(range(t, 0.2, 0.6)) * (1 - easeIn(range(t, 2.6, 3.2))), flap: easeOut(range(t, 1.8, 2.6)), tank: 1 }),
  dump:   t => { const k = easeInOut(range(t, 0, 3.6)); return { t, flap: 1, tank: 1 - 0.85 * k, bowl: 0.55 + 0.45 * k, falling: 1 - easeIn(range(t, 3.0, 3.8)), trap: [0, WEIR * (0.85 + 0.15 * k)] }; },
  fill:   t => ({ t, flap: 1, tank: 0.15, bowl: 1, trap: [0, WEIR + (1 - WEIR) * easeInOut(range(t, 0.6, 4.8))] }),
  siphon: t => ({ t, flap: 1 - easeOut(range(t, 3.6, 4.6)), tank: 0.15, bowl: 1 - 0.85 * easeIn(range(t, 0.3, 4.8)), trap: [0, 1], siphon: 1 }),
  gurgle: t => ({ t, tank: 0.15, bowl: 0.12, trap: t < 1.6 ? [0, 1] : [0, WEIR * 0.5], siphon: 1 - easeOut(range(t, 1.2, 2.4)), bubbles: range(t, 1.6, 2.2) * (1 - range(t, 5.4, 6.2)) }),
  refill: t => { const k = easeInOut(range(t, 1.0, 5.4)); return { t, tank: 0.15 + 0.85 * k, bowl: 0.12 + 0.43 * k, trap: [0, WEIR * (0.5 + 0.35 * k)], refill: range(t, 1.0, 1.4) * (1 - range(t, 5.2, 5.6)) }; },
  seal:   t => ({ t, sewer: easeOut(range(t, 1.0, 2.0)) }),
};
const CAMS = { // from, to, look
  bend: [[1.2, 1.9, 4.6], [0.6, 1.4, 3.8], [0.0, 0.85, 0]], press: [[-0.2, 2.2, 2.8], [-0.4, 1.9, 2.4], [-0.55, 1.35, 0]],
  dump: [[0.4, 2.0, 3.8], [0.6, 1.8, 3.6], [0.0, 1.0, 0]], fill: [[0.6, 1.4, 2.8], [0.3, 1.2, 2.4], [0.05, 0.6, 0]],
  siphon: [[0.5, 1.5, 3.2], [0.3, 1.3, 3.0], [0.1, 0.6, 0]], gurgle: [[0.3, 1.2, 2.6], [0.2, 1.1, 2.3], [0.05, 0.6, 0]],
  refill: [[-0.6, 2.2, 2.8], [-0.7, 2.0, 2.6], [-0.62, 1.35, 0]], seal: [[0.4, 1.0, 2.6], [0.2, 0.8, 2.3], [-0.05, 0.45, 0]],
};
function xShot(sec, dur) {
  return ({ makeStage }) => {
    const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 6] });
    const x = xrayToilet(); x.rotation.y = -0.25; scene.add(x);
    const c = cam(38);
    return {
      scene, camera: c,
      update(t) {
        x.set(S[sec](t));
        scene.updateMatrixWorld(true);
        const [a, b, l] = CAMS[sec], k = easeInOut(range(t, 0, dur)), s = shake(t, 0.4);
        place(c, [lerp(a[0], b[0], k) + s[0], lerp(a[1], b[1], k) + s[1], lerp(a[2], b[2], k)], l);
        const W = (px, py, pz = 0) => x.localToWorld(V(px, py, pz));
        const R = { dof: { focus: 3, aperture: 0, maxblur: 0 }, bloom: 0.5 };
        const bend = W(-0.04, 0.88);
        if (sec === 'bend') return { ...R, header: HD('TOILET', 'X-RAY'), labels: [lab(t, 0.6, 'The clever bend', 'an S-shaped pipe', bend)] };
        if (sec === 'press') return { ...R, header: HD('01', 'HANDLE'), labels: [lab(t, 0.2, 'Handle', '', W(-0.38, 1.66, 0.27)), lab(t, 1.9, 'Flapper', 'lifts up', W(-0.5, 1.2))] };
        if (sec === 'dump') return { ...R, header: HD('02', 'TANK EMPTIES'), labels: [lab(t, 0.4, '~6 liters', 'in a few seconds', W(-0.62, 1.3)), lab(t, 2.4, 'Bowl fills', '', W(0.42, 0.95))] };
        if (sec === 'fill') return { ...R, header: HD('03', 'TRAPWAY'), labels: [lab(t, 1.0, 'S-shaped pipe', 'water spills over the top', bend), lab(t, 4.2, 'Completely full', '', W(-0.2, 0.3))] };
        if (sec === 'siphon') return { ...R, header: HD('04', 'SIPHON'), labels: [lab(t, 0.3, 'Siphon', 'falling water pulls', W(-0.2, 0.3)), lab(t, 2.6, 'Bowl empties', 'down the drain', W(0.42, 0.75))] };
        if (sec === 'gurgle') return { ...R, header: HD('05', 'GURGLE'), labels: [lab(t, 1.7, 'Air gets in', 'siphon breaks', W(0.2, 0.5))] };
        if (sec === 'refill') return { ...R, header: HD('06', 'REFILL'), labels: [lab(t, 0.3, 'Float', 'drops, opens the valve', W(-0.58, 1.55 - 0.1)), lab(t, 1.4, 'Fill valve', 'refills the tank', W(-0.84, 1.25)), lab(t, 4.9, 'Float rises', 'valve shuts off', W(-0.58, 1.6))] };
        return { ...R, header: HD('07', 'WATER SEAL'), labels: [lab(t, 0.4, 'Water seal', 'always stays in the bend', W(0.15, 0.5)), lab(t, 1.6, 'Sewer smell', 'blocked', W(-0.2, -0.1))] };
      },
    };
  };
}

// next time: a padlock and key + follow
function shotTeaser({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 5] });
  const brass = new THREE.MeshPhysicalMaterial({ color: 0xe0b24a, metalness: 1, roughness: 0.25 }), steel = new THREE.MeshPhysicalMaterial({ color: 0xc9ced6, metalness: 1, roughness: 0.2 });
  const lock = new THREE.Group(); lock.position.set(-0.2, 1.3, 0); scene.add(lock);
  lock.add(new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.6, 0.25), brass));
  const sh = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.045, 16, 48, Math.PI), steel); sh.position.y = 0.3; lock.add(sh);
  const key = new THREE.Group(); scene.add(key);
  const blade = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.08, 0.03), brass); blade.position.x = 0.25; key.add(blade);
  for (let i = 0; i < 5; i++) { const tth = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.03 + (i * 7 % 4) * 0.02, 0.03), brass); tth.position.set(0.12 + i * 0.075, -0.05 - (i * 7 % 4) * 0.01, 0); key.add(tth); }
  const bow = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.035, 16, 32), brass); bow.position.x = -0.08; key.add(bow);
  [lock, key].forEach(o => o.traverse(m => { if (m.isMesh) m.castShadow = true; }));
  const c = cam(34);
  return {
    scene, camera: c,
    update(t) {
      key.position.set(0.9 - easeOut(range(t, 0.3, 1.6)) * 0.45, 1.25, 0.14); key.rotation.set(0, 0, 0);
      lock.rotation.y = -0.3 + t * 0.05;
      scene.updateMatrixWorld(true);
      const k = easeOut(range(t, 0, 1.2));
      place(c, [lerp(1.0, 0.7, k), lerp(1.8, 1.7, k), lerp(4.0, 3.4, k)], [0.1, 1.35, 0]);
      return { dof: { focus: 3.4, aperture: 0, maxblur: 0 }, bloom: 0.4, header: HD('NEXT', 'LOCK + KEY'), labels: [lab(t, 1.0, 'Lock + key', 'tomorrow', lock.localToWorld(V(0.2, 0.5, 0)))], cta: range(t, 0, 0.4), off: 60 };
    },
  };
}

export const SHOTS = [
  { start: 0.0, end: 2.88, build: shotHook },
  { start: 2.88, end: 7.6, build: xShot('bend', 4.72) },
  { start: 7.6, end: 11.76, build: xShot('press', 4.16) },
  { start: 11.76, end: 15.6, build: xShot('dump', 3.84) },
  { start: 15.6, end: 21.28, build: xShot('fill', 5.68) },
  { start: 21.28, end: 26.4, build: xShot('siphon', 5.12) },
  { start: 26.4, end: 32.72, build: xShot('gurgle', 6.32) },
  { start: 32.72, end: 38.8, build: xShot('refill', 6.08) },
  { start: 38.8, end: 43.92, build: xShot('seal', 5.12) },
  { start: 43.92, end: DURATION + 1, build: shotTeaser },
];

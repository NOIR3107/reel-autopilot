import * as THREE from 'three';
import { glowSprite } from './props.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { fridge } from './jet.js';
import { fridgeCut, microwave, arm } from './fridge.js';

export const DURATION = 47.48;
export const CAPTIONS = [
  [0.00, "Your fridge doesn't"], [0.96, 'make cold'], [1.84, 'It moves heat'], [3.12, "Here's how a fridge"], [4.08, 'works'],
  [4.72, 'A special liquid'], [5.84, 'called refrigerant'], [7.12, 'flows through pipes'], [8.32, 'hidden in the walls'],
  [9.60, 'In the coils inside'], [10.96, 'it boils into'], [11.92, 'a gas'], [12.96, 'even below freezing'], [14.48, 'and that soaks'], [15.20, 'up heat from'], [15.76, 'your food'],
  [16.48, 'Then the compressor'], [17.28, 'squeezes the gas'], [18.72, 'And squeezed gas'], [19.84, 'gets hot'],
  [20.56, 'That hot gas'], [21.52, 'runs through the coils'], [22.72, 'on the back'], [23.60, 'and dumps the heat'], [24.64, 'into your kitchen'],
  [25.60, "That's why the back"], [26.40, 'of your fridge'], [27.12, 'feels warm'],
  [28.08, 'Finally'], [28.72, 'a tiny valve'], [29.68, 'drops the pressure'], [30.96, 'so the refrigerant'], [32.00, 'turns ice cold'], [33.12, 'again'],
  [33.60, 'Boil'], [34.08, 'Squeeze'], [34.56, 'Cool'], [35.04, 'Release'], [35.76, 'Round and round'],
  [36.88, "It's the same"], [37.52, 'trick you feel'], [38.32, 'stepping out of a'], [39.12, 'pool'], [39.92, 'Evaporating water steals'], [41.52, 'heat from your'], [42.16, 'skin'],
  [42.80, 'Follow'], [43.28, "and tomorrow I'll"], [44.48, 'show you how'], [45.04, 'a microwave heats'], [46.40, 'food', 47.28],
];
export const FADES = [];
const lab = (lt, t0, t, sub, p) => ({ t, s: sub, p, a: range(lt, t0, t0 + 0.6) });
const HD = (a, b) => `<b>${a}</b> / ${b}`;

// S1: the closed fridge; heat glows out of the back
function shotHook({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 5] });
  const f = fridge(); f.rotation.y = 0.5; scene.add(f);
  const cold = glowSprite(0x9fd0ff, 1.4); scene.add(cold);
  const heat = glowSprite(0xff5a20, 2.2); scene.add(heat);
  const c = cam(34);
  return {
    scene, camera: c,
    update(t) {
      f.door.rotation.y = -1.0 * easeOut(range(t, 0.2, 1.0));
      scene.updateMatrixWorld(true);
      cold.position.copy(f.localToWorld(V(0, 1.0, 0.8))); cold.material.opacity = 0.6 * easeOut(range(t, 0.3, 1.0));
      heat.position.copy(f.localToWorld(V(0, 1.1, -0.9))); heat.material.opacity = 0.9 * easeOut(range(t, 1.8, 2.5)) * (0.85 + 0.15 * Math.sin(t * 6));
      const k = easeInOut(range(t, 0, 3.12));
      place(c, [lerp(3.4, 2.6, k), lerp(2.4, 2.2, k), lerp(6.6, 6.0, k)], [0, 1.1, 0]);
      return { dof: { focus: 6, aperture: 0, maxblur: 0 }, bloom: 0.5, header: HD('FRIDGE', 'HOW IT WORKS'),
        labels: [lab(t, 0.5, 'Cold inside', 'about 4 °C', cold.position.clone()), lab(t, 1.9, 'Heat', 'goes out the back', heat.position.clone())] };
    },
  };
}

// the cut-away fridge, one camera + labels per section
const CAMS = { // [from, to, lookFrom, lookTo]
  reveal: [[2.6, 2.3, 5.8], [-1.4, 2.2, 4.6], [0, 1.1, 0], [-0.1, 1.1, 0]],
  loop: [[-1.6, 2.4, 4.6], [-2.6, 2.2, 3.8], [-0.1, 1.1, 0], [-0.3, 1.15, 0]],
  evap: [[0.6, 2.1, 2.2], [0.1, 1.9, 1.7], [-0.1, 1.6, -0.3], [-0.1, 1.65, -0.4]],
  comp: [[-1.6, 0.9, 1.9], [-1.9, 0.7, 1.4], [-0.7, 0.35, 0], [-0.74, 0.3, 0]],
  cond: [[-2.6, 1.6, 2.2], [-2.9, 1.5, 1.2], [-0.62, 1.2, 0], [-0.62, 1.2, 0]],
  back: [[-3.0, 1.3, 0.6], [-3.2, 1.2, 0.2], [-0.6, 1.1, 0], [-0.6, 1.1, 0]],
  valve: [[-1.6, 2.6, 1.6], [-1.1, 2.4, 1.6], [-0.6, 2.0, 0], [-0.4, 1.9, -0.2]],
  beats: [[-1.9, 2.4, 4.6], [-2.1, 2.4, 4.4], [-0.2, 1.1, 0], [-0.2, 1.1, 0]],
};
function cutShot(sec, dur) {
  return ({ makeStage }) => {
    const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 6] });
    const f = fridgeCut(); scene.add(f);
    const inLight = new THREE.PointLight(0xcfe8ff, 1.2, 2.5); inLight.position.set(0.1, 1.8, -0.1); scene.add(inLight);
    const flash = new THREE.PointLight(0xffffff, 0, 2); scene.add(flash);
    const c = cam(38);
    return {
      scene, camera: c,
      update(t) {
        const flowOn = sec === 'reveal' ? 0 : sec === 'loop' ? easeOut(range(t, 0.3, 1.2)) : 1;
        f.flow(t + 3, sec === 'beats' && t > 2.1 ? 0.14 : 0.06, flowOn);
        f.heat(t, sec === 'evap' ? easeOut(range(t, 3.4, 4.2)) : 0, ['cond', 'back'].includes(sec) ? easeOut(range(t, 0.6, 1.4)) : 0);
        f.mats.compM.emissiveIntensity = sec === 'comp' ? 1.4 * easeOut(range(t, 0.8, 2.4)) : 0;
        f.mats.valveM.emissiveIntensity = sec === 'valve' ? 1.5 * easeOut(range(t, 1.0, 2.0)) : 0;
        scene.updateMatrixWorld(true);
        const [a, b, l0, l1] = CAMS[sec], k = easeInOut(range(t, 0, dur)), s = shake(t, 0.5);
        place(c, [lerp(a[0], b[0], k) + s[0], lerp(a[1], b[1], k) + s[1], lerp(a[2], b[2], k)], [lerp(l0[0], l1[0], k), lerp(l0[1], l1[1], k), lerp(l0[2], l1[2], k)]);
        const R = { dof: { focus: 3, aperture: 0, maxblur: 0 }, bloom: 0.55 };
        const P = u => f.localToWorld(f.path.getPointAt(u));
        if (sec === 'reveal') return { ...R, header: HD('FRIDGE', 'CUTAWAY') };
        if (sec === 'loop') return { ...R, header: HD('01', 'REFRIGERANT'), labels: [lab(t, 1.0, 'Refrigerant', 'flows in a closed loop', P(0.62)), lab(t, 3.6, 'Pipes', 'hidden in the walls', P(0.33))] };
        if (sec === 'evap') return { ...R, header: HD('02', 'EVAPORATOR'), labels: [lab(t, 0.5, 'Evaporator coils', 'liquid boils to gas', P(0.05)), lab(t, 3.4, 'Heat from food', 'soaked up', V(0.05, 1.05, -0.2))] };
        if (sec === 'comp') return { ...R, header: HD('03', 'COMPRESSOR'), labels: [lab(t, 0.5, 'Compressor', 'squeezes the gas', V(-0.76, 0.42, 0.05)), lab(t, 2.4, 'Hot gas', 'out to the coils', P((f.U.comp + f.U.cond0) / 2))] };
        if (sec === 'cond') return { ...R, header: HD('04', 'CONDENSER'), labels: [lab(t, 0.5, 'Condenser coils', 'on the back', P((f.U.cond0 + f.U.cond1) / 2)), lab(t, 3.0, 'Heat out', 'into your kitchen', V(-1.2, 1.6, 0))] };
        if (sec === 'back') return { ...R, header: HD('04', 'CONDENSER'), labels: [lab(t, 0.3, 'Warm back', 'touch it, you’ll feel it', V(-0.62, 1.3, 0.2))] };
        if (sec === 'valve') return { ...R, header: HD('05', 'EXPANSION VALVE'), labels: [lab(t, 0.8, 'Expansion valve', 'pressure drops', V(-0.62, 2.08, 0.06)), lab(t, 3.9, 'Ice cold again', 'back to the coils', P(0.03))] };
        const beats = [[0, 'BOIL', P(0.06)], [0.48, 'SQUEEZE', V(-0.76, 0.3, 0.1)], [0.96, 'COOL', P((f.U.cond0 + f.U.cond1) / 2)], [1.44, 'RELEASE', V(-0.62, 2.08, 0.06)]];
        const cur = beats.filter(x => t >= x[0]).pop();
        flash.position.copy(cur[2]).add(V(0, 0, 0.4)); flash.intensity = 5 * Math.max(0, 1 - (t - cur[0]) / 0.35);
        if (t > 2.1) return { ...R, header: HD('IN SHORT', 'ROUND AND ROUND') };
        return { ...R, header: HD('IN SHORT', cur[1]), labels: [{ t: cur[1], s: '', p: cur[2], a: 1 }] };
      },
    };
  };
}

// S10: water evaporating off an arm
function shotPool({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 5] });
  const a = arm(); scene.add(a);
  const c = cam(34);
  return {
    scene, camera: c,
    update(t) {
      a.update(t);
      scene.updateMatrixWorld(true);
      const k = easeInOut(range(t, 0, 5.92));
      place(c, [lerp(2.4, 1.4, k), lerp(2.8, 2.5, k), lerp(6.4, 5.4, k)], [0, 0.95, 0]);
      return { dof: { focus: 4, aperture: 0, maxblur: 0 }, bloom: 0.5, header: HD('SAME TRICK', 'EVAPORATION'),
        labels: [lab(t, 0.4, 'Water drops', 'after a swim', a.localToWorld(V(0.3, 1.18, 0))), lab(t, 3.0, 'Evaporation', 'steals heat = you feel cold', a.localToWorld(V(-0.3, 1.6, 0)))] };
    },
  };
}

// S11: next time, a microwave + follow
function shotTeaser({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 5] });
  const mw = microwave(); mw.position.y = 0.6; scene.add(mw);
  const glow = glowSprite(0xffb040, 1.0); scene.add(glow);
  const c = cam(34);
  return {
    scene, camera: c,
    update(t) {
      mw.rotation.y = -0.5 + t * 0.06;
      scene.updateMatrixWorld(true);
      glow.position.copy(mw.localToWorld(V(-0.15, 0.36, 0.5))); glow.material.opacity = 0.5 + 0.1 * Math.sin(t * 5);
      const k = easeOut(range(t, 0, 1.2));
      place(c, [lerp(1.8, 1.4, k), lerp(2.2, 2.0, k), lerp(5.4, 4.6, k)], [0, 0.95, 0]);
      return { dof: { focus: 4.5, aperture: 0, maxblur: 0 }, bloom: 0.5, header: HD('NEXT', 'MICROWAVE'),
        labels: [lab(t, 1.0, 'Microwave', 'tomorrow', mw.localToWorld(V(0.3, 0.7, 0.2)))], cta: range(t, 0, 0.4), off: 60 };
    },
  };
}

export const SHOTS = [
  { start: 0.0, end: 3.12, build: shotHook },
  { start: 3.12, end: 4.72, build: cutShot('reveal', 1.6) },
  { start: 4.72, end: 9.6, build: cutShot('loop', 4.88) },
  { start: 9.6, end: 16.48, build: cutShot('evap', 6.88) },
  { start: 16.48, end: 20.56, build: cutShot('comp', 4.08) },
  { start: 20.56, end: 25.6, build: cutShot('cond', 5.04) },
  { start: 25.6, end: 28.08, build: cutShot('back', 2.48) },
  { start: 28.08, end: 33.6, build: cutShot('valve', 5.52) },
  { start: 33.6, end: 36.88, build: cutShot('beats', 3.28) },
  { start: 36.88, end: 42.8, build: shotPool },
  { start: 42.8, end: DURATION + 1, build: shotTeaser },
];

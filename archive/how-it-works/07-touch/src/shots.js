import * as THREE from 'three';
import { glowSprite } from './props.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { finger } from './gps.js';
import { touchStack, toilet, cellX, cellZ, ROWS, COLS } from './touch.js';

export const DURATION = 44.16;
export const CAPTIONS = [
  [0.00, 'Your phone screen'], [1.04, 'can feel your'], [1.68, 'finger'], [2.40, 'but not your'], [3.04, 'fingernail'],
  [3.92, "Here's how a touchscreen"], [5.12, 'works'],
  [5.68, 'Under the glass'], [6.32, 'is a grid'], [6.88, 'of see-through wires'], [8.40, 'in rows and columns'],
  [10.08, 'The phone keeps'], [10.88, 'a tiny electric'], [12.00, 'charge on that grid'],
  [13.28, 'Your finger conducts'], [14.48, 'electricity'], [15.60, 'So when it touches'], [16.48, 'the glass'], [17.36, 'it pulls a little'], [18.24, 'of that charge'], [19.04, 'away'],
  [19.68, 'The phone scans'], [20.72, 'every row and column'], [22.72, 'hundreds of times'], [23.68, 'a second'], [24.56, 'looking for the spot'], [25.52, 'where the charge'], [26.24, 'dropped'],
  [26.96, 'Where that row'], [27.68, 'and that column'], [28.56, 'cross'], [29.20, "that's your finger"],
  [30.24, 'It can track'], [30.88, 'many spots at once'], [32.40, "That's how pinch"], [33.28, 'to zoom works'],
  [34.32, "And it's why"], [34.88, 'gloves and fingernails'], [36.24, "don't work"], [37.20, "They don't conduct"], [38.32, 'so the charge'], [39.12, 'never moves'],
  [40.16, 'Follow'], [40.64, "and tomorrow I'll"], [41.84, 'show you how'], [42.32, 'a toilet flushes', 43.96],
];
export const FADES = [];
const lab = (lt, t0, t, sub, p) => ({ t, s: sub, p, a: range(lt, t0, t0 + 0.6) });
const HD = (a, b) => `<b>${a}</b> / ${b}`;
const TR = 9, TC = 4; // where the finger touches (row, column)

function screenShot(sec, dur) {
  return ({ makeStage }) => {
    const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 5] });
    const st = touchStack(); st.position.y = 0.9; scene.add(st);
    const { rowM, colM, dots, grid } = st.parts;
    const f1 = finger(), f2 = finger(); [f1, f2].forEach(f => { f.scale.setScalar(0.9); scene.add(f); });
    const glove = new THREE.Mesh(new THREE.CapsuleGeometry(0.15, 0.9, 12, 32), new THREE.MeshPhysicalMaterial({ color: 0x2f63c9, roughness: 0.8, sheen: 1 })); glove.castShadow = true; scene.add(glove);
    const ring = glowSprite(0xff4a5a, 0.4); scene.add(ring);
    const sparks = [0, 1, 2, 3, 4, 5].map(() => { const s = glowSprite(0xbfe0ff, 0.07); scene.add(s); return s; });
    const c = cam(36);
    return {
      scene, camera: c,
      update(t) {
        const ex = sec === 'hook' ? 0 : sec === 'explode' ? easeInOut(range(t, 0.1, 1.5)) : 1;
        st.explode(ex);
        st.rotation.y = sec === 'hook' ? 0.3 : 0.25;
        scene.updateMatrixWorld(true);
        const gy = grid.position.y + st.position.y, glassY = st.parts.glass.position.y + st.position.y + 0.02;
        const P = (r, cc, y = glassY) => st.localToWorld(V(cellX(cc), y - st.position.y, cellZ(r)));
        // which fingers are down, where
        const touches = [];
        let fDown = 0, f2Down = 0, gDown = 0, nail = 0;
        if (sec === 'hook') { fDown = t < 2.3 ? Math.abs(Math.sin(t * Math.PI * 1.1)) : 0; nail = t > 2.4 ? Math.abs(Math.sin((t - 2.4) * Math.PI * 1.2)) : 0; }
        if (sec === 'finger') fDown = easeInOut(range(t, 1.0, 3.2));
        if (sec === 'scan' || sec === 'cross') fDown = 1;
        if (sec === 'pinch') { fDown = 1; f2Down = 1; }
        if (sec === 'glove') gDown = easeInOut(range(t, 0.6, 2.2));
        // finger 1 (or the nail in the hook)
        const spread = sec === 'pinch' ? easeInOut(range(t, 0.8, 3.6)) * 3 : 0;
        const r1 = Math.round(TR + spread), r2 = Math.round(TR - 2 - spread);
        const tip1 = P(sec === 'pinch' ? r1 : TR, TC), tip2 = P(r2, TC - 1);
        const down = Math.max(fDown, nail);
        f1.visible = down > 0 || sec === 'finger' || sec === 'hook'; f1.position.copy(tip1).add(V(0, (1 - down) * 0.7, 0)); f1.rotation.set(nail > 0 ? 0.5 : -0.25, 0.3, 0);
        f2.visible = f2Down > 0; f2.position.copy(tip2).add(V(0, (1 - f2Down) * 0.7, 0)); f2.rotation.set(-0.25, -0.3, 0);
        glove.visible = sec === 'glove'; glove.position.copy(P(TR, TC)).add(V(0, 0.6 + (1 - gDown) * 0.7, 0));
        if (fDown > 0.95 && sec !== 'hook') touches.push([sec === 'pinch' ? r1 : TR, TC]);
        if (f2Down > 0.95) touches.push([r2, TC - 1]);
        if (sec === 'hook' && fDown > 0.9) touches.push([TR, TC]);
        // charge dots: dim under touches
        const chargeOn = ['charge', 'finger', 'scan', 'cross', 'pinch', 'glove'].includes(sec) ? 1 : 0;
        dots.forEach((d, i) => {
          const r = Math.floor(i / COLS), cc = i % COLS;
          let k = chargeOn * (sec === 'charge' ? easeOut(range(t, 0.4 + r * 0.05, 1.0 + r * 0.05)) : 1);
          touches.forEach(([tr, tc]) => { const dd = Math.hypot(r - tr, (cc - tc) * 1.6); k *= clamp(dd / 2.2, 0.08, 1); });
          d.material.opacity = 0.9 * k; d.scale.setScalar(0.06 * (0.6 + 0.6 * k));
        });
        // sparks of charge flowing up into the finger
        sparks.forEach((s, i) => { const k = (t * 1.6 + i / 6) % 1; s.visible = sec === 'finger' && t > 4.0; s.position.copy(P(TR, TC, gy)).add(V(Math.sin(i * 2) * 0.06 * (1 - k), k * (glassY - gy + 0.15), Math.cos(i * 2) * 0.06 * (1 - k))); });
        // scanning highlights
        let hr = -1, hc = -1;
        if (sec === 'scan') { const u = (t * 2.2) % 2; if (u < 1) hr = Math.floor(u * ROWS); else hc = Math.floor((u - 1) * COLS); }
        if (sec === 'cross') { hr = TR; hc = TC; }
        rowM.forEach((m, r) => { m.opacity = r === hr ? 1 : 0.3 + 0.25 * (sec === 'grid' ? easeOut(range(t, 2.5, 3.2)) : 1); m.color.set(r === hr ? 0xffffff : 0x58a6ff); });
        colM.forEach((m, cc) => { m.opacity = cc === hc ? 1 : 0.3 + 0.25 * (sec === 'grid' ? easeOut(range(t, 3.0, 3.7)) : 1); m.color.set(cc === hc ? 0xffffff : 0xF08A5D); });
        ring.visible = (sec === 'scan' && t > 6.0) || sec === 'cross'; ring.position.copy(P(TR, TC, gy + 0.03)); ring.scale.setScalar(0.35 + 0.08 * Math.sin(t * 8));
        // camera
        const cams = { hook: [[1.4, 3.4, 3.6], [1.0, 3.2, 3.2]], explode: [[1.0, 3.2, 3.2], [2.6, 2.6, 4.0]], grid: [[2.6, 2.6, 4.0], [2.2, 2.4, 3.6]], charge: [[2.2, 2.4, 3.6], [1.8, 2.5, 3.2]],
          finger: [[2.2, 2.3, 3.4], [1.6, 2.2, 2.4]], scan: [[2.6, 3.4, 3.8], [2.2, 3.2, 3.4]], cross: [[1.4, 2.6, 2.6], [1.2, 2.4, 2.2]], pinch: [[2.4, 3.2, 3.8], [2.2, 3.1, 3.6]], glove: [[2.0, 2.3, 3.2], [1.6, 2.2, 2.6]] }[sec];
        const look = ['finger', 'cross', 'glove'].includes(sec) ? P(TR, TC, gy) : V(0, 1.2, 0.2);
        const k = easeInOut(range(t, 0, dur)), s = shake(t, 0.4);
        place(c, [lerp(cams[0][0], cams[1][0], k) + s[0], lerp(cams[0][1], cams[1][1], k) + s[1], lerp(cams[0][2], cams[1][2], k)], [look.x, look.y, look.z]);
        const R = { dof: { focus: 3, aperture: 0, maxblur: 0 }, bloom: 0.6 };
        const glassL = st.localToWorld(V(0.7, st.parts.glass.position.y, -1.3)), gridL = st.localToWorld(V(0.7, grid.position.y, -0.9)), dispL = st.localToWorld(V(0.7, 0.13, -0.5));
        if (sec === 'hook') return { ...R, header: HD('TOUCHSCREEN', 'HOW IT WORKS'), labels: [lab(t, 0.9, 'Finger', 'works ✓', tip1.clone().add(V(0, 0.3, 0))), lab(t, 2.6, 'Fingernail', 'nothing ✗', tip1.clone().add(V(0, 0.5, 0)))] };
        if (sec === 'explode') return { ...R, header: HD('TOUCHSCREEN', 'EXPLODED') };
        if (sec === 'grid') return { ...R, header: HD('01', 'SENSOR GRID'), labels: [lab(t, 0.3, 'Cover glass', '', glassL), lab(t, 1.0, 'Sensor grid', 'see-through wires', gridL), lab(t, 1.6, 'Display', 'the picture', dispL)] };
        if (sec === 'charge') return { ...R, header: HD('02', 'CHARGE'), labels: [lab(t, 0.6, 'Tiny charge', 'on every crossing', P(3, 6, gy))] };
        if (sec === 'finger') return { ...R, header: HD('03', 'YOUR FINGER'), labels: [lab(t, 0.6, 'Finger', 'conducts electricity', tip1.clone().add(V(0, 0.4, 0))), lab(t, 4.2, 'Charge', 'pulled away', P(TR, TC, gy))] };
        if (sec === 'scan') return { ...R, header: HD('04', 'SCANNING'), labels: [lab(t, 0.6, 'Every row + column', '100s of times a second', P(2, 7, gy)), lab(t, 6.0, 'Charge dropped', 'here', P(TR, TC, gy))] };
        if (sec === 'cross') return { ...R, header: HD('05', `ROW ${TR + 1} × COLUMN ${TC + 1}`), labels: [lab(t, 1.6, "That's you", '', P(TR, TC, gy))] };
        if (sec === 'pinch') return { ...R, header: HD('06', 'MULTI-TOUCH'), labels: [lab(t, 0.6, 'Two fingers', 'two dips at once', tip2.clone().add(V(0, 0.4, 0))), lab(t, 2.0, 'Pinch to zoom', '', tip1.clone().add(V(0, 0.4, 0)))] };
        return { ...R, header: HD('07', "WHY GLOVES DON'T WORK"), labels: [lab(t, 1.2, 'Glove', "doesn't conduct", glove.position.clone().add(V(0, 0.3, 0))), lab(t, 3.4, 'Charge', 'stays put', P(TR, TC, gy))] };
      },
    };
  };
}

function shotTeaser({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 5] });
  const tl = toilet(); tl.scale.setScalar(1.8); scene.add(tl);
  const c = cam(34);
  return {
    scene, camera: c,
    update(t) {
      tl.rotation.y = 0.5 + t * 0.06;
      scene.updateMatrixWorld(true);
      const k = easeOut(range(t, 0, 1.2));
      place(c, [lerp(2.0, 1.6, k), lerp(2.6, 2.4, k), lerp(5.4, 4.6, k)], [0, 0.9, 0]);
      return { dof: { focus: 4.5, aperture: 0, maxblur: 0 }, bloom: 0.4, header: HD('NEXT', 'TOILET'), labels: [lab(t, 1.0, 'Toilet flush', 'tomorrow', tl.localToWorld(V(0, 0.95, -0.38)))], cta: range(t, 0, 0.4), off: 60 };
    },
  };
}

export const SHOTS = [
  { start: 0.0, end: 3.92, build: screenShot('hook', 3.92) },
  { start: 3.92, end: 5.68, build: screenShot('explode', 1.76) },
  { start: 5.68, end: 10.08, build: screenShot('grid', 4.4) },
  { start: 10.08, end: 13.28, build: screenShot('charge', 3.2) },
  { start: 13.28, end: 19.68, build: screenShot('finger', 6.4) },
  { start: 19.68, end: 26.96, build: screenShot('scan', 7.28) },
  { start: 26.96, end: 30.24, build: screenShot('cross', 3.28) },
  { start: 30.24, end: 34.32, build: screenShot('pinch', 4.08) },
  { start: 34.32, end: 40.16, build: screenShot('glove', 5.84) },
  { start: 40.16, end: DURATION + 1, build: shotTeaser },
];

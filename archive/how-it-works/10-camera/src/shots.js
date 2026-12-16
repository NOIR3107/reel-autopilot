import * as THREE from 'three';
import { glowSprite } from './props.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { camera3d } from './lock.js';
import { camCut, pixelGrid, picture } from './cam.js';

export const DURATION = 50.22;
export const CAPTIONS = [
  [0.00, 'Every photo you'], [1.04, 'take is just'], [1.84, 'millions of tiny'], [3.12, 'buckets catching light'],
  [4.64, "Here's how a camera"], [5.60, 'takes a photo'],
  [6.80, 'First'], [7.12, 'the lens bends'], [8.00, 'the light'], [8.56, 'so the scene'], [9.28, 'lands sharp on a'], [10.16, 'chip at the back'], [11.36, 'Upside down'],
  [12.48, 'The shutter opens'], [13.52, 'for a split second'], [14.96, 'often less than'], [15.84, 'a hundredth of a'], [16.72, 'second'],
  [17.20, 'That chip is the'], [18.00, 'sensor'], [18.88, "It's covered in millions"], [20.16, 'of tiny light'], [21.12, 'buckets called pixels'],
  [22.72, 'Light hitting a pixel'], [23.84, 'knocks electrons loose'], [25.60, 'More light'], [26.48, 'more electrons'],
  [27.68, "But pixels can't"], [28.64, 'see color'], [29.52, 'So each one'], [30.16, 'wears a tiny'], [30.96, 'filter'], [31.84, 'red'], [32.40, 'green'], [32.88, 'or blue'],
  [33.60, 'There are twice'], [34.32, 'as many green'], [35.20, 'ones'], [35.92, 'because our eyes'], [36.88, 'care most about'], [37.68, 'green'],
  [38.32, 'The camera counts'], [39.28, 'the electrons in every'], [40.64, 'pixel'], [41.44, 'blends the colors'], [42.64, 'and saves it all'], [43.60, 'as numbers'], [44.72, "That's your photo"],
  [45.92, 'Comment what I'], [46.80, 'should explain next'], [48.08, 'and follow so you'], [48.96, "don't miss it", 50.02],
];
export const FADES = [];
const lab = (lt, t0, t, sub, p) => ({ t, s: sub, p, a: range(lt, t0, t0 + 0.6) });
const HD = (a, b) => `<b>${a}</b> / ${b}`;

function shotHook({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 5] });
  const cm = camera3d(); cm.position.y = 1.3; scene.add(cm);
  const flash = new THREE.PointLight(0xffffff, 0, 6); scene.add(flash);
  const c = cam(34);
  return {
    scene, camera: c,
    update(t) {
      cm.rotation.y = 0.6 - t * 0.08;
      scene.updateMatrixWorld(true);
      flash.position.copy(cm.localToWorld(V(0.4, 0.4, 0.6))); flash.intensity = 40 * Math.max(0, 1 - (t - 0.9) / 0.25) * (t > 0.9 ? 1 : 0);
      const k = easeInOut(range(t, 0, 4.64));
      place(c, [lerp(1.8, 1.2, k), lerp(2.0, 1.8, k), lerp(4.8, 4.0, k)], [0, 1.3, 0]);
      return { dof: { focus: 4, aperture: 0, maxblur: 0 }, bloom: 0.5, header: HD('CAMERA', 'HOW IT WORKS'), labels: [lab(t, 1.6, 'Millions of', 'tiny light buckets inside', cm.localToWorld(V(-0.3, 0.1, 0)))] };
    },
  };
}

// cut-away camera: lens, rays, upside-down image, shutter
function cutShot(sec, dur) {
  return ({ makeStage }) => {
    const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 6] });
    const cc = camCut(); cc.position.set(-0.8, 1.3, 0); scene.add(cc);
    const subj = picture(0.9, 0.56); subj.position.set(2.6, 1.3, 0); subj.rotation.y = -Math.PI / 2; scene.add(subj);
    // rays: from the top and bottom of the subject, through the lens, crossing onto the sensor
    const rays = []; const rm = new THREE.LineBasicMaterial({ color: 0xffd28a, transparent: true, toneMapped: false });
    for (const [sy, tgt] of [[0.26, -0.17], [-0.26, 0.17], [0.0, 0.0]]) for (const dy of [-0.2, 0, 0.2]) {
      const pts = [V(2.6, 1.3 + sy), V(0.4, 1.3 + dy), V(-1.63, 1.3 + tgt)];
      const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), rm); scene.add(l); rays.push(l);
    }
    const c = cam(36);
    return {
      scene, camera: c,
      update(t) {
        const rayK = sec === 'reveal' ? 0 : sec === 'lens' ? easeOut(range(t, 0.3, 1.6)) : 0.5;
        rm.opacity = rayK; rays.forEach(r => { r.visible = rayK > 0; });
        cc.parts.img.material.opacity = sec === 'lens' ? easeOut(range(t, 3.0, 4.4)) : sec === 'reveal' ? 0 : 1;
        if (sec === 'shutter') { const o = easeOut(range(t, 0.4, 0.55)) * (1 - easeIn(range(t, 2.4, 2.55))); cc.shutter(o); cc.parts.img.material.opacity = 0.2 + 0.8 * o; rm.opacity = 0.5 * o; }
        else cc.shutter(1);
        scene.updateMatrixWorld(true);
        const cams = { reveal: [[2.4, 2.6, 5.2], [1.2, 2.0, 4.4], V(0.2, 1.3, 0)], lens: [[1.0, 2.0, 4.4], [0.2, 1.8, 3.6], V(0.0, 1.3, 0)], shutter: [[-0.6, 1.6, 1.6], [-0.9, 1.5, 1.3], V(-1.6, 1.3, 0)] }[sec];
        const k = easeInOut(range(t, 0, dur)), s = shake(t, 0.4);
        place(c, [lerp(cams[0][0], cams[1][0], k) + s[0], lerp(cams[0][1], cams[1][1], k) + s[1], lerp(cams[0][2], cams[1][2], k)], cams[2]);
        const W = (x, y, z = 0) => cc.localToWorld(V(x, y, z));
        const R = { dof: { focus: 4, aperture: 0, maxblur: 0 }, bloom: 0.55 };
        if (sec === 'reveal') return { ...R, header: HD('CAMERA', 'X-RAY') };
        if (sec === 'lens') return { ...R, header: HD('01', 'LENS'), labels: [lab(t, 0.4, 'Lens', 'bends the light', W(1.2, 0.36)), lab(t, 3.2, 'Sensor', 'the chip at the back', W(-0.85, 0.27)), lab(t, 4.5, 'Upside down', '(the camera flips it back)', W(-0.83, -0.12))] };
        return { ...R, header: HD('02', 'SHUTTER'), labels: [lab(t, 0.4, 'Shutter', 'opens + closes', W(-0.78, 0.3)), lab(t, 2.5, '~1/100 s', 'often even faster', W(-0.83, -0.1))] };
      },
    };
  };
}

// close-up pixels
function pixShot(sec, dur) {
  return ({ makeStage }) => {
    const scene = makeStage({ shadowSize: 3, sunDir: [-2, 7, 6] });
    const pg = pixelGrid(8); pg.position.y = 0.6; scene.add(pg);
    const photons = [...Array(24)].map(() => { const s = glowSprite(0xffe08a, 0.14); scene.add(s); return s; });
    const final = picture(2.4, 1.5); final.position.set(0, 1.9, 0); scene.add(final);
    const c = cam(36);
    return {
      scene, camera: c,
      update(t) {
        const bright = c2 => 0.25 + 0.75 * Math.max(0, Math.sin(c2.i * 0.7 + 1) * Math.cos(c2.j * 0.5));
        let level = () => 0, capsK = 0, gg = 0;
        if (sec === 'sensor') level = c2 => 0;
        if (sec === 'light') level = c2 => bright(c2) * easeOut(range(t, 0.5 + c2.i * 0.05, 3.5 + c2.i * 0.05));
        if (sec === 'color') { level = c2 => bright(c2); capsK = easeOut(range(t, 1.2, 2.2)); }
        if (sec === 'green') { level = c2 => bright(c2); capsK = 1; gg = 0.8 + 0.4 * Math.sin(t * 5); }
        if (sec === 'numbers' || sec === 'end') { level = c2 => bright(c2); capsK = 1; }
        pg.set({ level, capsK, greenGlow: gg });
        photons.forEach((p, i) => { const k = (t * 0.9 + i / 24) % 1; p.visible = sec === 'light' || sec === 'color'; const cl = pg.cells[(i * 7) % 64]; p.position.set(cl.x, 0.6 + 2.2 * (1 - k), cl.z); p.material.opacity = 1 - k * 0.3; });
        const showPic = sec === 'numbers' ? easeOut(range(t, 3.4, 5.2)) : sec === 'end' ? 1 : 0;
        final.visible = showPic > 0; final.material.opacity = showPic; final.draw(sec === 'numbers' ? 1 - easeInOut(range(t, 4.4, 6.6)) : 0);
        scene.updateMatrixWorld(true);
        const cams = { sensor: [[2.6, 3.4, 4.4], [1.8, 2.6, 3.4]], light: [[1.6, 2.2, 2.8], [1.3, 1.9, 2.4]], color: [[1.8, 2.8, 3.2], [1.6, 2.6, 3.0]], green: [[0.4, 3.6, 2.6], [0.2, 3.5, 2.3]], numbers: [[1.2, 2.6, 4.2], [0.0, 2.2, 4.6]], end: [[0.0, 2.2, 4.6], [0.0, 2.1, 4.2]] }[sec];
        const look = ['numbers', 'end'].includes(sec) ? V(0, 1.55, 0) : V(0, 0.7, 0);
        const k = easeInOut(range(t, 0, dur)), s = shake(t, 0.3);
        place(c, [lerp(cams[0][0], cams[1][0], k) + s[0], lerp(cams[0][1], cams[1][1], k) + s[1], lerp(cams[0][2], cams[1][2], k)], look);
        const P = (i, j, y = 1.05) => V(pg.cells[i * 8 + j].x, y, pg.cells[i * 8 + j].z);
        const R = { dof: { focus: 3, aperture: 0, maxblur: 0 }, bloom: 0.6 };
        if (sec === 'sensor') return { ...R, header: HD('03', 'SENSOR'), labels: [lab(t, 0.6, 'Pixels', 'millions of them', P(6, 1, 1.0)), lab(t, 2.2, 'One pixel', 'a tiny light bucket', P(4, 4, 1.0))] };
        if (sec === 'light') return { ...R, header: HD('04', 'LIGHT → ELECTRONS'), labels: [lab(t, 0.3, 'Light', '', P(3, 5, 2.0)), lab(t, 1.2, 'Electrons', 'knocked loose', P(4, 2, 0.75)), lab(t, 2.9, 'More light', '= more electrons', P(1, 1, 0.9))] };
        if (sec === 'color') return { ...R, header: HD('05', 'COLOR FILTERS'), labels: [lab(t, 4.2, 'Red', '', P(0, 0)), lab(t, 4.7, 'Green', '', P(0, 1)), lab(t, 5.2, 'Blue', '', P(1, 1))] };
        if (sec === 'green') return { ...R, header: HD('06', '2× GREEN'), labels: [lab(t, 0.6, 'Half are green', 'our eyes love green', P(2, 3))] };
        if (sec === 'numbers') return { ...R, header: HD('07', 'NUMBERS'), labels: [lab(t, 0.8, 'Counted', 'every pixel, every color', P(5, 5)), lab(t, 6.4, 'Your photo', '', V(0.6, 2.4, 0))] };
        return { ...R, header: HD('YOUR TURN', 'WHAT NEXT?'), labels: [lab(t, 0.6, 'Next topic?', 'you choose', V(0.6, 2.4, 0))], cta: range(t, 0, 0.4), ctaText: 'COMMENT', off: 60 };
      },
    };
  };
}

export const SHOTS = [
  { start: 0.0, end: 4.64, build: shotHook },
  { start: 4.64, end: 6.8, build: cutShot('reveal', 2.16) },
  { start: 6.8, end: 12.48, build: cutShot('lens', 5.68) },
  { start: 12.48, end: 17.2, build: cutShot('shutter', 4.72) },
  { start: 17.2, end: 22.72, build: pixShot('sensor', 5.52) },
  { start: 22.72, end: 27.68, build: pixShot('light', 4.96) },
  { start: 27.68, end: 33.6, build: pixShot('color', 5.92) },
  { start: 33.6, end: 38.32, build: pixShot('green', 4.72) },
  { start: 38.32, end: 45.92, build: pixShot('numbers', 7.6) },
  { start: 45.92, end: DURATION + 1, build: pixShot('end', 4.3) },
];

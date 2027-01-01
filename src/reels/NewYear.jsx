// Happy New Year reel: mom (letter race 3) eats 2026, the letter cars and the batteries spell the greeting, and one little face per follower makes a heart.
// Props: {T: [6 line starts], W, dur, caps, audio, before, now}. `before` and `now` are real follower counts.
import React, {useLayoutEffect, useRef, useState} from 'react';
import {AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame} from 'remotion';
import {FPS, sm, mix, seg, cl, rng} from './birthdaySim.mjs';
import {INK, HI, TAU, rr, put, sprites, label, captions} from './Birthday.jsx';
import {bubble} from './Birthday2.jsx';
import {art} from './Letters2.jsx';
import {mom} from './Letters3.jsx';
import {bat} from './Battery.jsx';

export const newYearFrames = (p) => Math.round(p.dur * FPS);
const EAT = .3, RED = '#ff4d5e', BURST = ['#ffd23f', '#ff4d5e', '#4fd1ff', '#7dff9b', '#ff7bd5', '#ffffff'], R = (() => { const r = rng(77); return [...Array(4000)].map(() => r()); })();
const ROWS = [['HAPPY', 560, 168], ['NEW', 790, 184], ['YEAR', 1020, 176]], CARS = ROWS.flatMap(([w, y, dx]) => [...w].map((l, i) => ({l, x: 540 + (i - (w.length - 1) / 2) * dx, y}))), YEAR = [2, 0, 2, 7];
const spiral = (i, c) => { const a = i * 2.399963, d = c * Math.sqrt(i + .5); return [540 + Math.cos(a) * d, 1010 + Math.sin(a) * d]; };
const cacheH = new Map();
function heartAt(n) { // n places inside a heart, each face keeps roughly its side
  if (cacheH.has(n)) return cacheH.get(n); const pts = []; for (let k = 1; pts.length < n; k++) { const x = ((k * .754877666) % 1) * 2.6 - 1.3, y = ((k * .569840291) % 1) * 2.6 - 1.25; if ((x * x + y * y - 1) ** 3 - x * x * y ** 3 <= 0) pts.push([540 + x * 405, 1010 - y * 405]); }
  const order = (q) => q.map((v, i) => [Math.atan2(v[1] - 1010, v[0] - 540), i]).sort((a, b) => a[0] - b[0]).map((v) => v[1]), A = order([...Array(n)].map((_, i) => spiral(i, 18))), B = order(pts), out = []; A.forEach((i, k) => { out[i] = pts[B[k]]; }); cacheH.set(n, out); return out; }
function firework(g, t, t0, x, y, c, S) { const e = t - t0; if (e < -.5 || e > 1.5) return; if (e < 0) { const u = 1 + e / .5; g.strokeStyle = c; g.lineWidth = 7; g.lineCap = 'round'; const Y = mix(1950, y, sm(u)); g.globalAlpha = .9; g.beginPath(); g.moveTo(x, Y); g.lineTo(x, Y + 70 * (1 - u) + 20); g.stroke(); g.globalAlpha = 1; return; }
  const u = 1 - Math.exp(-3.4 * e), al = 1 - cl((e - .6) / .9); g.globalAlpha = al; g.lineCap = 'round'; for (let ring = 0; ring < 2; ring++) for (let i = 0; i < 18; i++) { const a = i / 18 * TAU + ring * .17, d = S * u * (ring ? .58 : 1), dy = 130 * e * e; g.strokeStyle = ring ? '#fff' : c; g.lineWidth = ring ? 6 : 9; g.beginPath(); g.moveTo(x + Math.cos(a) * d * .78, y + Math.sin(a) * d * .78 + dy * .8); g.lineTo(x + Math.cos(a) * d, y + Math.sin(a) * d + dy); g.stroke(); } if (e < .12) { g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y, 90 * (1 - e / .12), 0, TAU); g.fill(); } g.globalAlpha = 1; }
const hat = (g, x, y, a, k) => { g.save(); g.translate(x, y); g.rotate(a); g.scale(k, k); g.lineJoin = 'round'; g.strokeStyle = INK; g.lineWidth = 10; const cone = new Path2D('M-74 0L0 -190L74 0Q0 30 -74 0Z'); g.fillStyle = '#2f7bff'; g.fill(cone); g.save(); g.clip(cone); g.strokeStyle = HI; g.lineWidth = 22; for (const d of [-30, -90, -150]) { g.beginPath(); g.moveTo(-90, d + 26); g.lineTo(90, d - 20); g.stroke(); } g.restore(); g.stroke(cone); g.beginPath(); g.arc(0, -196, 24, 0, TAU); g.fillStyle = RED; g.fill(); g.stroke(); g.restore(); };
function draw(g, f, p) {
  const s = sprites(), x2 = art(), {T, W, dur, before, now} = p, t = f / FPS;
  const shake = [[EAT, 70, .7], [T[1], 26, .5], [W.now + .2, 30, .5]].reduce((v, [q, k, d]) => v + (t > q && t < q + d ? k * (1 - (t - q) / d) ** 2 : 0), 0);
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; const sky = g.createLinearGradient(0, 0, 0, 1920); sky.addColorStop(0, '#171033'); sky.addColorStop(.65, '#3a2470'); sky.addColorStop(1, '#6a2f86'); g.fillStyle = sky; g.fillRect(0, 0, 1080, 1920);
  g.save(); g.translate(Math.sin(f * 2.9) * shake, Math.cos(f * 3.7) * shake); g.fillStyle = '#fff'; for (let i = 0; i < 70; i++) { g.globalAlpha = .35 + .4 * Math.sin(t * 3 + i * 2); g.beginPath(); g.arc(R[i] * 1080, R[i + 90] * 1500, 2 + 3 * R[i + 180], 0, TAU); g.fill(); } g.globalAlpha = 1;
  const show = T[1] + .05; for (let i = 0; i < 40; i++) { const q = show + i * .42 + .12 * R[i + 300]; if (q > T[2] - .3 && q < T[4] + .1) continue; firework(g, t, q, 110 + 860 * R[i + 340], 260 + 560 * R[i + 380], BURST[i % 6], 190 + 130 * R[i + 420]); }
  // the hill everybody stands on
  g.fillStyle = INK; g.beginPath(); g.ellipse(540, 2330, 1150, 720, 0, 0, TAU); g.fill(); g.fillStyle = '#1f6f5a'; g.beginPath(); g.ellipse(540, 2344, 1150, 720, 0, 0, TAU); g.fill();
  const crowd = sm(seg(t, T[2] - .3, T[2] + .05)) * (1 - sm(seg(t, T[5] - .25, T[5] + .1))), party = t > T[1] - .1;
  // mom
  const mk = mix(1.5, .8, sm(seg(t, T[1] - .1, T[1] + .35))), my = mix(1130, 1690, sm(seg(t, T[1] - .1, T[1] + .35))) + 700 * crowd - (party ? 22 * Math.abs(Math.sin(t * 6)) : 0), open = t < EAT ? 1 : t < EAT + .08 ? .02 : t < T[1] - .1 ? .42 * Math.abs(Math.sin((t - EAT) * 9)) : 0, chew = t > EAT && t < T[1] - .1;
  if (my < 2350) { g.save(); g.translate(540, my); if (party) g.rotate(.05 * Math.sin(t * 6)); if (chew) { const q = Math.sin((t - EAT) * 18); g.rotate(.045 * Math.sin((t - EAT) * 9)); g.scale(1 + .035 * q, 1 - .035 * q); } mom(g, t, {open, love: party ? 1 : 0, rage: 0, k: mk}, t < EAT ? [0, -700] : [300 * Math.sin(t * 2), -700]); hat(g, 120 * mk, -330 * mk, .3, mk * 1.1); g.restore(); }
  // 2026 falls into her mouth
  [...'2026'].forEach((d, i) => { if (t > EAT + .02) return; const u = seg(t, -.35 + i * .02, EAT), y = mix(470, 1130, u * u), k = 1 - .25 * u; g.save(); g.translate(540 + (i - 1.5) * 205 * (1 - .35 * u), y); g.rotate((i - 1.5) * .12 + .2 * Math.sin(t * 9 + i)); g.scale(k, k); g.lineJoin = 'round'; g.font = '900 330px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.strokeStyle = INK; g.lineWidth = 54; g.strokeText(d, 0, 0); g.fillStyle = [RED, HI, '#4fd1ff', '#7dff9b'][i]; g.fillText(d, 0, 0); g.restore(); });
  if (t > EAT + .25 && t < T[1]) for (let i = 0; i < 22; i++) { const e = t - EAT - .25 - i * .11, a = -Math.PI * (.12 + .76 * R[i + 700]), v = 620 + 420 * R[i + 730]; if (e < 0 || e > 1.3) continue; g.save(); g.translate(540 + Math.cos(a) * v * e, 1170 + Math.sin(a) * v * e + 950 * e * e); g.rotate(e * 9 * (i % 2 ? 1 : -1)); g.lineJoin = 'round'; g.font = `900 ${74 + 50 * R[i + 760]}px Montserrat`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.strokeStyle = INK; g.lineWidth = 18; const d = '2026'[i % 4]; g.strokeText(d, 0, 0); g.fillStyle = [RED, HI, '#4fd1ff', '#7dff9b'][i % 4]; g.fillText(d, 0, 0); g.restore(); } // crumbs of 2026
  { const e = t - EAT; if (e > 0 && e < 1) { for (let i = 0; i < 16; i++) { const a = i / 16 * TAU + R[i], d = (120 + 420 * R[i + 20]) * (1 - Math.exp(-6 * e)), u = cl(e / (.5 + .45 * R[i + 40])); if (u < 1) { g.globalAlpha = 1 - u ** 3; put(g, s.dust, 540 + Math.cos(a) * d, 1130 + Math.sin(a) * d * .8, a, .6 + 1.8 * Math.sin(u * 2.4)); } } g.globalAlpha = 1; const k = 1.25 * (e < .1 ? 1.3 * sm(e / .1) : 1.3 - .3 * sm((e - .1) / .12)) * (e > .75 ? 1 - sm((e - .75) / .2) : 1); g.save(); g.translate(540, 760); g.rotate(-.08); g.scale(k, k); for (const [R1, R2, q] of [[235, 160, INK], [218, 148, RED], [175, 122, HI]]) { g.fillStyle = q; g.beginPath(); for (let i = 0; i < 24; i++) { const a = i / 24 * TAU, r = i % 2 ? R2 : R1; g.lineTo(Math.cos(a) * r * 1.2, Math.sin(a) * r * .74); } g.closePath(); g.fill(); } label(g, 'CHOMP!', 0, 4, 76); g.restore(); } }
  // the letter cars spell it
  if (t > T[1] - .1) CARS.forEach((c, i) => { const u = seg(t, T[1] - .05 + i * .055, T[1] + .33 + i * .055), b = u < 1 ? 1 - (1 - u) ** 3 * Math.cos(u * 9) : 1, x = c.x + (i % 2 ? 1 : -1) * 900 * (1 - b) + (i % 2 ? 1 : -1) * 1300 * crowd, y = c.y - 20 * Math.abs(Math.sin(t * 7 + i * .5)); if (u <= 0) return; g.fillStyle = '#0d082055'; g.beginPath(); g.ellipse(x, c.y + 92, 62, 14, 0, 0, TAU); g.fill(); put(g, x2.car[c.l.charCodeAt(0) - 65], x, y, .07 * Math.sin(t * 7 + i), 1.16); });
  if (t > T[1]) YEAR.forEach((d, i) => { const u = sm(seg(t, T[1] + .6 + i * .09, T[1] + .85 + i * .09)) * (1 - crowd); if (u <= 0) return; const x = 540 + (i - 1.5) * 168, y = 1330 + (1 - u) * 900 - 34 * Math.abs(Math.sin(t * 8 + i)); g.save(); g.translate(x, y); g.scale(1.35, 1.35); bat(g, d, t + i, {lvl: 1, run: .35, face: 'joy', arms: 1, rate: 12, glow: .3}); g.restore(); });
  // one face per follower
  if (t > T[2] - .1 && t < T[5] + .1) { const H = heartAt(now), h = sm(seg(t, T[4] - .25, T[4] + .35)), grow = seg(t, W.now - .15, W.now + .75), c = mix(23, 18, sm(grow)), bye = sm(seg(t, T[5] - .2, T[5] + .1)), beat = 1 + .05 * h * Math.max(0, Math.sin(t * 9)); let shown = 0;
    for (let i = 0; i < now; i++) { const q = i < before ? T[2] + .02 + i / before * .7 : W.now - .1 + (i - before) / (now - before) * .8, k = sm((t - q) / .16); if (k <= 0) continue; shown++; const [ax, ay] = spiral(i, c), [hx, hy] = H[i], x = 540 + (mix(ax, hx, h) - 540) * beat, y = 1010 + (mix(ay, hy, h) - 1010) * beat + 900 * bye * bye + 5 * Math.sin(t * 11 + i); put(g, s.fans[h > .5 ? 0 : i % 6], x, y, .12 * Math.sin(t * 8 + i), k * mix(1.02, .86, sm(grow))); }
    if (t < T[4] + .2) label(g, String(shown), 540, 1660, 190, {box: t > W.now ? HI : '#fff', a: -.03, k: sm(seg(t, T[2], T[2] + .15)) * (1 + .03 * Math.sin(f * .8)) * (1 - sm(seg(t, T[4], T[4] + .2)))});
    if (h > .6) label(g, `ALL ${now} OF YOU`, 540, 1660, 84, {box: RED, ink: '#fff', a: -.03, k: sm(seg(h, .6, 1)) * (1 - bye)}); }
  ['M!!', 'A', 'save S 😭', 'K 🙏', 'J!'].forEach((w, i) => { const u = t - W.bump - i * .17; if (u > -.08) bubble(g, w, 190 + (i % 3) * 290 + (i > 2 ? 150 : 0), i > 2 ? 1560 : 1430, sm((u + .08) / .14) * 1.4, i % 2 ? 1 : -1); });
  for (let k = 0; k < 90; k++) if (t > T[1]) { const e = t - T[1] - R[k + 900] * 1.5; if (e < 0) continue; const y = ((e * (260 + 260 * R[k + 1000])) % 2100) - 80, x = R[k + 1100] * 1080 + 36 * Math.sin(t * 3 + k); g.save(); g.translate(x, y); g.rotate(t * 5 + k); g.fillStyle = BURST[k % 6]; g.fillRect(-9, -6, 18 * Math.abs(Math.sin(t * 7 + k)) + 3, 12); g.restore(); }
  g.restore();
  for (const [q, v] of [[EAT, .55], [T[1], .7], [W.now, .45]]) { const e = t - q; if (e >= 0 && e < .1) { g.fillStyle = `rgba(255,250,225,${v * (1 - e / .1)})`; g.fillRect(0, 0, 1080, 1920); } }
  captions(g, p.caps, t);
}
export const NewYear = (p) => {
  const f = useCurrentFrame(), ref = useRef(null), [handle] = useState(() => delayRender('fonts')), [ready, setReady] = useState(false);
  useLayoutEffect(() => { Promise.all([document.fonts.load('italic 900 64px Montserrat'), document.fonts.load('900 64px Montserrat'), document.fonts.load('40px "Noto Color Emoji"', '🙏😭')]).then(() => { setReady(true); continueRender(handle); }); }, []);
  useLayoutEffect(() => { if (ready) draw(ref.current.getContext('2d'), f, p); }, [f, ready]);
  return <AbsoluteFill><canvas ref={ref} width={1080} height={1920} />{p.audio && <Audio src={staticFile(p.audio)} />}</AbsoluteFill>;
};

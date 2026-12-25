// Letter race: every car is the first letter of a name; the monster eats whoever is last. Props: {T: [10 line starts], W: {eat, burp, bump, who, ask}, dur, caps, audio, prey: 'MKQ', tags: [[letter, text]]}.
import React, {useLayoutEffect, useRef, useState} from 'react';
import {AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame} from 'remotion';
import {FPS, HALF, SEG, BLOW, sm, mix, seg, cl} from './birthdaySim.mjs';
import {simulate, LAST} from './letterSim.mjs';
import {INK, HI, TAU, rr, sprite, put, col, car, sprites, label, road, captions} from './Birthday.jsx';
import {bubble} from './Birthday2.jsx';

export const lettersFrames = (p) => Math.round(p.dur * FPS);
const AZ = [...'ABCDEFGHIJKLMNOPQRSTUVWXYZ'], SKIN = '#7a3fe0', DARK = '#5a27b5', LIGHT = '#a676ff';
let C = null;
const cars = (p) => C ??= {car: AZ.map((l, i) => car(i + 1, 0, l)), hurt: AZ.map((l, i) => car(i + 1, 2, l)),
  body: sprite(640, 760, (g) => { g.strokeStyle = INK; g.lineWidth = 12; // back, tail and spikes; the mouth and arms are drawn live
    g.fillStyle = DARK; g.beginPath(); g.moveTo(-90, 200); g.quadraticCurveTo(-30, 330, 60, 372); g.quadraticCurveTo(60, 300, 96, 190); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = SKIN; g.beginPath(); g.moveTo(-232, -210); g.bezierCurveTo(-285, -40, -250, 190, -90, 250); g.quadraticCurveTo(0, 276, 90, 250); g.bezierCurveTo(250, 190, 285, -40, 232, -210); g.bezierCurveTo(180, -330, -180, -330, -232, -210); g.closePath(); g.fill(); g.stroke();
    g.save(); g.clip(); g.fillStyle = '#ffffff24'; g.fillRect(-300, -330, 90, 700); g.fillStyle = '#00000026'; g.fillRect(196, -330, 120, 700); g.fillStyle = LIGHT; for (const [x, y, R] of [[-150, 60, 34], [160, 20, 26], [-110, 160, 20], [130, 130, 32], [-190, -40, 18]]) { g.beginPath(); g.arc(x, y, R, 0, TAU); g.fill(); } g.restore();
    g.lineWidth = 9; g.fillStyle = HI; for (let i = 0; i < 5; i++) { const y = 30 + i * 52, w = 36 - i * 4; g.beginPath(); g.moveTo(-w, y); g.lineTo(0, y - 52); g.lineTo(w, y); g.closePath(); g.fill(); g.stroke(); } }),
  paw: sprite(150, 210, (g) => { g.strokeStyle = INK; g.lineWidth = 11; g.fillStyle = SKIN; rr(g, -36, -40, 72, 130, 34); g.fill(); g.stroke(); g.beginPath(); g.arc(0, -42, 50, 0, TAU); g.fill(); g.stroke(); g.fillStyle = '#fff'; g.lineWidth = 7; for (const d of [-34, 0, 34]) { g.beginPath(); g.moveTo(d - 13, -72 + Math.abs(d) * .3); g.lineTo(d * 1.15, -108 + Math.abs(d) * .3); g.lineTo(d + 13, -72 + Math.abs(d) * .3); g.closePath(); g.fill(); g.stroke(); } })};
// the monster, mouth centre at 0,0 and facing up. open 0..1, chew 0..1, look = where the eyes point
function monster(g, x2, t, {open, chew}, look, mad) {
  const run = t * 13, squash = 1 + .05 * chew; g.save(); g.scale(squash, 2 - squash);
  for (const d of [-1, 1]) put(g, x2.paw, d * 268, 30 + 66 * Math.sin(run + (d > 0 ? Math.PI : 0)), d * .16);
  g.save(); g.rotate(.035 * Math.sin(run)); put(g, x2.body, 0, 190); g.restore();
  const h = 18 + 112 * open, w = 172 + 14 * (1 - open), jaw = 12 * chew;
  g.strokeStyle = INK; g.lineWidth = 13; g.fillStyle = '#3a0f2c'; g.beginPath(); g.ellipse(0, 0, w, h + jaw, 0, 0, TAU); g.fill();
  if (open > .25) { g.save(); g.clip(); g.fillStyle = '#ff5f86'; g.beginPath(); g.ellipse(0, h * .72, w * .56, h * .62, 0, 0, TAU); g.fill(); g.fillStyle = '#d93f6b'; g.fillRect(-4, h * .3, 8, h * .6); g.restore(); }
  g.fillStyle = '#fff'; g.lineWidth = 6; const n = 9; for (const d of [-1, 1]) for (let i = 0; i < n; i++) { const a = Math.PI * (i + .5) / n, X = -Math.cos(a) * w * .97, Y = d * Math.sin(a) * (h + jaw) * .97, l = 20 + 26 * open; g.beginPath(); g.moveTo(X - 17, Y); g.lineTo(X * .93, Y - d * l); g.lineTo(X + 17, Y); g.closePath(); g.fill(); g.stroke(); }
  g.lineWidth = 13; g.beginPath(); g.ellipse(0, 0, w, h + jaw, 0, 0, TAU); g.stroke();
  for (const d of [-1, 1]) { const X = d * 176, Y = -96 - 16 * open + 5 * Math.sin(run * 1.3 + d), a = Math.atan2(look[1] - Y, look[0] - X); g.lineWidth = 11; g.fillStyle = SKIN; g.beginPath(); g.arc(X, Y, 66, 0, TAU); g.fill(); g.stroke(); g.fillStyle = '#fff'; g.beginPath(); g.arc(X, Y, 48, 0, TAU); g.fill(); g.stroke(); g.fillStyle = INK; g.beginPath(); g.arc(X + Math.cos(a) * 20, Y + Math.sin(a) * 20, 21, 0, TAU); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(X + Math.cos(a) * 20 - 7, Y + Math.sin(a) * 20 - 8, 7, 0, TAU); g.fill();
    if (mad) { g.save(); g.translate(X, Y); g.rotate(-d * .36); g.fillStyle = DARK; rr(g, -66, -66, 132, 40, 14); g.fill(); g.stroke(); g.restore(); } }
  g.restore();
}
function draw(g, f, p) {
  const s = sprites(), x2 = cars(p), sim = simulate(p), {T, W} = p, {L, e0, run, e1} = sim, t = f / FPS, fr = sim.frames[f], D = sim.dist[f], m = sim.monster(t), r = s.rand;
  const cx = (Y) => 200 * Math.sin(Y / L * TAU * 4) + 95 * Math.sin(Y / L * TAU * 9 + 1), at = (i) => fr[i], A = 1.3, home = LAST + 30, FY = 960;
  let cp = home, z = A; const go = (t0, len, P, Z) => { const k = sm(seg(t, t0, t0 + len)); cp = mix(cp, P, k); z = mix(z, Z, k); };
  go(BLOW, .1, LAST - 10, 1.75); go(BLOW + .3, .7, LAST - 90, 1.42); go(T[1] + .8, T[2] - T[1] - 1.3, LAST - 230, 1.72); go(T[2] - .35, .6, -40, .86); go(T[3] - .25, .6, LAST - 270, 1.12); go(T[4] - .2, .4, LAST - 195, 1.42); go(T[5] - .05, .5, at(run).p - 60, 1.12); go(T[6] - .3, .5, LAST - 185, 1.2);
  go(T[7] - .1, .5, LAST - 170, 1.5); go(W.eat, .1, LAST - 10, 1.8); go(W.eat + .3, .45, LAST - 260, 1.3); go(T[8] + 1.2, .6, -80, .9); go(W.burp - .35, .5, LAST - 90, 1.05); go(p.dur - .8, .8, home, A);
  const cy = D + cp, shake = [[BLOW, 44, .7], [W.eat, 50, .8], [W.burp, 18, .5], [T[3] + .3, 20, .9], ...sim.snaps.map((q) => [q, 16, .25])].reduce((a, [q, k, d]) => a + (t > q && t < q + d ? k * (1 - (t - q) / d) ** 2 : 0), 0);
  const camX = cx(cy) * .92 + (cx(D + m.p) - cx(cy) * .92) * .5 * (z > 1.15 ? 1 : 0) * sm((z - 1.15) / .2);
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.fillStyle = '#2f8f68'; g.fillRect(0, 0, 1080, 1920);
  g.save(); g.translate(540 + Math.sin(f * 2.9) * shake, FY + Math.cos(f * 3.7) * shake); g.scale(z, z); g.translate(-camX, 0);
  const {sy, i0, i1} = road(g, s, sim, {cx, cy, z, camX, FY, t}), pos = (i) => { const c = at(i), Y = D + c.p; return [cx(Y) + c.q, sy(Y), c]; };
  const MY = D + m.p, mx = cx(MY) + m.q, my = sy(MY);
  // dust kicked up by the monster and claw marks
  for (let k = Math.max(0, f - 20); k <= f; k += 2) { const u = (f - k) / 21, q = sim.monster(k / FPS), Y = sim.dist[k] + q.p - 190, side = k % 4 ? 1 : -1; g.globalAlpha = .8 * (1 - u * u); put(g, s.dust, cx(Y) + q.q + side * (230 + 40 * r[k]), sy(Y) - 60 * u, r[k] * 6, .5 + 1.1 * u); } g.globalAlpha = 1;
  const look = (() => { const i = t < T[2] || t > W.burp ? e0 : t < T[6] ? run : e1, c = at(i); return c.gone ? [Math.sin(t * 3) * 300, -500] : [pos(i)[0] - mx, pos(i)[1] - my]; })();
  const beast = () => { g.fillStyle = '#12101c55'; g.beginPath(); g.ellipse(mx + 22, my + 210, 262, 300, 0, 0, TAU); g.fill(); g.save(); g.translate(mx, my); g.rotate(Math.atan2(cx(MY + 60) - cx(MY - 60), 120)); monster(g, x2, t, m, look, t > T[3] - .1 && t < W.eat); g.restore(); };
  // whoever was eaten kicks about inside and calls for help
  const belly = (i, t0, t1, txt) => { if (t < t0 || t > t1) return; const k = sm((t - t0) / .25) * (1 - sm((t - t1 + .2) / .2)), kick = Math.abs(Math.sin((t - t0) * 7)), x = mx + 62 * Math.sin((t - t0) * 5.2), y = my + 172 - 30 * kick; g.fillStyle = '#c79bff'; g.strokeStyle = INK; g.lineWidth = 8; g.beginPath(); g.ellipse(x, y, (112 + 12 * kick) * k, (128 - 10 * kick) * k, .5 * Math.sin(t * 9), 0, TAU); g.fill(); g.stroke(); g.globalAlpha = .92; put(g, x2.car[i], x, y, 1.1 * Math.sin((t - t0) * 6.3), .92 * k); g.globalAlpha = 1; const u = sm((t - t0 - .3) / .15) * (1 - sm((t - t1 + .2) / .2)); bubble(g, txt, mx - 70, my - 240 + 8 * Math.sin(t * 9), u * (1.2 + .06 * Math.sin(t * 14)), -1, 54); };
  const star = t < BLOW ? [e0] : t > T[4] - .2 && t < T[6] - .2 ? [run] : t > T[7] - .3 && t < W.eat ? [e1] : [], wave = (i) => { const d = (t - T[2] - .2) * 12 - i; return t > T[2] && t < T[3] ? 1 + .24 * Math.max(0, 1 - Math.abs(d) / 2.4) : 1; };
  beast();
  for (const c of fr.map((c, i) => ({...c, i})).sort((a, b) => star.includes(a.i) - star.includes(b.i) || b.p - a.p)) { const Y = D + c.p; if (c.gone || Y < i0 * SEG || Y > i1 * SEG) continue; const x = cx(Y) + c.q, y = sy(Y), ang = Math.atan2(cx(Y + 60) - cx(Y - 60), 120) + c.a, i = c.i, k = wave(i);
    const doom = (i === e0 && t > BLOW - .04 && t < BLOW + .1) ? 1 - seg(t, BLOW - .04, BLOW + .06) * .7 : (i === e1 && t > W.eat - .04 && t < W.eat + .1) ? 1 - seg(t, W.eat - .04, W.eat + .06) * .7 : 1, flame = (i === run && t > sim.boost && t < sim.boost + 1.9) || p.W.bump.some((q, b) => W.who[b] === i && t > q && t < q + 1), slime = (i === e0 && t > W.burp) || (i === e1 && t > W.burp + .3);
    g.fillStyle = '#12101c55'; g.save(); g.translate(x + 12, y + 14); g.rotate(ang); rr(g, -52, -88, 104, 180, 26); g.fill(); g.restore();
    if (flame) { g.save(); g.translate(x, y); g.rotate(ang); const h = (120 + 34 * Math.sin(f * 2.3)) * (i === run ? 1.6 : 1); for (const [q, w, H] of [['#ff7a1a', 30, h], [HI, 18, h * .66], ['#fff', 8, h * .36]]) { g.fillStyle = q; g.beginPath(); g.moveTo(-w, 86); g.quadraticCurveTo(-w * .9, 86 + H * .6, 0, 86 + H); g.quadraticCurveTo(w * .9, 86 + H * .6, w, 86); g.fill(); } g.restore(); }
    if (star.includes(i)) { g.strokeStyle = HI; g.lineWidth = 9; g.globalAlpha = .75 + .25 * Math.sin(f * .6); g.beginPath(); g.arc(x, y + 6, 106 + 5 * Math.sin(f * .4), 0, TAU); g.stroke(); g.globalAlpha = 1; }
    put(g, slime ? x2.hurt[i] : x2.car[i], x, y + Math.sin(f * 1.7 + i) * 1.6, ang, k * doom);
    if (slime) { g.save(); g.translate(x, y); g.rotate(ang); g.fillStyle = '#8ff04ddd'; g.strokeStyle = INK; g.lineWidth = 4; for (const [a, b, R] of [[-22, -52, 17], [25, -8, 14], [-16, 66, 15], [22, 74, 10]]) { g.beginPath(); g.ellipse(a, b, R * 1.2, R, .4, 0, TAU); g.fill(); g.stroke(); } g.restore(); }
    if (k > 1.04) { g.strokeStyle = HI; g.lineWidth = 9; g.beginPath(); g.arc(x - Math.sin(ang) * 30, y + 30, 38 * k, 0, TAU); g.stroke(); }
    if ((i === e0 && t < BLOW) || (i === e1 && t > T[7] - .2 && t < W.eat) || (i === run && t > T[4] && t < sim.boost)) { g.fillStyle = '#9be7ff'; g.strokeStyle = INK; g.lineWidth = 4; for (let b = 0; b < 6; b++) { const u = (t * 2.4 + r[b]) % 1, d = b % 2 ? 1 : -1; g.globalAlpha = 1 - u; g.beginPath(); g.ellipse(x + d * (62 + 46 * u), y - 50 + r[b + 9] * 60 - 34 * u, 8, 12, d * .7, 0, TAU); g.fill(); g.stroke(); } g.globalAlpha = 1; } }
  belly(e0, BLOW + .95, T[2] - .15, 'HELP!! 😭'); belly(e1, W.eat + .75, T[8] + 1.5, 'not again');
  // the bite: crumbs, a comic burst
  for (const [q0, word, k0] of [[BLOW, 'CHOMP!', 1], [W.eat, 'CHOMP!', 1.15], [W.burp, 'BUUURP!', .85]]) { const e = t - q0; if (e < 0 || e > 1.2) continue; const M = sim.monster(q0), Y = D + m.p, bx = cx(Y) + M.q, by = sy(Y); g.save(); g.translate(bx, by); g.scale(k0, k0); const n = word[0] === 'B' ? s.dust : s.smoke;
    for (let i = 0; i < 14; i++) { const a = i / 14 * TAU + r[i], d = (90 + 200 * r[i + 20]) * (1 - Math.exp(-6 * e)), u = cl(e / (.4 + .4 * r[i + 40])); if (u >= 1) continue; g.globalAlpha = 1 - u ** 3; put(g, n, Math.cos(a) * d, Math.sin(a) * d, a, .5 + 1.1 * Math.sin(u * 2.4)); } g.globalAlpha = 1;
    if (word[0] === 'C') for (let i = 0; i < 12; i++) { const a = r[i + 60] * TAU, sp = 380 + 560 * r[i + 80], k = 1 + 1.3 * Math.sin(Math.min(1, e / .9) * Math.PI), N = q0 === BLOW ? e0 : e1; if (i < 4) put(g, s.tyre, Math.cos(a) * sp * e, Math.sin(a) * sp * e, e * 12, k); else if (e < 1) { g.save(); g.translate(Math.cos(a) * sp * e, Math.sin(a) * sp * e); g.rotate(e * 14 + i); g.fillStyle = [col(N + 1)[0], col(N + 1)[1], '#6b6472'][i % 3]; g.strokeStyle = INK; g.lineWidth = 4; g.fillRect(-13 * k, -8 * k, 26 * k, 16 * k); g.strokeRect(-13 * k, -8 * k, 26 * k, 16 * k); g.restore(); } }
    if (e < .85) { const k = (e < .12 ? 1.3 * sm(e / .12) : 1.3 - .25 * sm((e - .12) / .12)) * (e > .65 ? 1 - sm((e - .65) / .2) : 1); g.translate(0, -215); g.rotate(-.09); g.scale(k, k); for (const [R1, R2, c] of [[225, 158, INK], [208, 146, word[0] === 'B' ? '#26c485' : '#ff4d5e'], [168, 120, HI]]) { g.fillStyle = c; g.beginPath(); for (let i = 0; i < 24; i++) { const a = i / 24 * TAU, R0 = i % 2 ? R2 : R1; g.lineTo(Math.cos(a) * R0 * 1.15, Math.sin(a) * R0 * .62); } g.closePath(); g.fill(); } label(g, word, 0, 4, 70); } g.restore(); }
  // labels over the cars
  const tag = (i, txt, dy, size, o) => { const [x, y] = pos(i); label(g, txt, x, y + dy, size, o); };
  if (t > T[3] + 1 && t < sim.boost) tag(run, 'LAST!', -148, 58, {box: '#ff4d5e', ink: '#fff', a: -.06, k: sm((t - T[3] - 1) / .14) * (1 + .07 * Math.sin(f * .9))});
  if (t > T[5] + .35 && t < T[6] - .2) tag(run, 'SAFE!', -148, 58, {box: '#26c485', ink: '#fff', a: .05, k: sm((t - T[5] - .35) / .14) * (1 + .05 * Math.sin(f * .8))});
  if (t > T[6] + .1 && t < T[7] - .02) { const back = fr.map((c, i) => [c.p, i]).filter(([, i]) => !fr[i].gone && i !== e1).sort((a, b) => a[0] - b[0]).slice(0, 4).map((q) => q[1]), n = Math.floor((t - T[6] - .1) / .24), i = t > T[7] - .45 ? e1 : [...back, e1][n % 5]; tag(i, 'LAST?', -146, 52, {box: '#fff', a: n % 2 ? .06 : -.06}); }
  if (t >= T[7] - .02 && t < W.eat) tag(e1, 'LAST!', -150, 60, {box: '#ff4d5e', ink: '#fff', a: .05, k: 1 + .08 * Math.sin(f * .9)});
  if (t > T[8] + 1.3 && t < T[9] - .05) p.tags.forEach(([l, txt], b) => { const i = AZ.indexOf(l), k = sm((t - T[8] - 1.35 - b * .13) / .14) * (1 - sm(seg(t, T[9] - .25, T[9] - .05))); if (k > 0) tag(i, txt, -108, 70, {box: '#fff', a: (b % 3 - 1) * .05, k}); });
  W.bump.forEach((q, b) => { const u = t - q; if (u < -.08 || u > 1.05) return; const [x, y, c] = pos(W.who[b]), side = c.q > 0 ? -1 : 1, k = sm((u + .08) / .14) * (u > .85 ? 1 - sm((u - .85) / .2) : 1); bubble(g, p.said[b], x + side * 96, y - 96, k * 1.15, side); });
  g.restore();
  const fast = sim.slow(t); g.strokeStyle = '#ffffff'; g.lineWidth = 5; for (let i = 0; i < 18; i++) { const x = i % 2 ? 30 + r[i] * 150 : 1050 - r[i] * 150, y = ((r[i + 30] * 2300 + f * 95) % 2500) - 300; g.globalAlpha = .26 * fast; g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 210); g.stroke(); } g.globalAlpha = 1;
  for (const q of [BLOW, W.eat]) { const e = t - q; if (e >= 0 && e < .09) { g.fillStyle = `rgba(255,250,225,${.9 * (1 - e / .09)})`; g.fillRect(0, 0, 1080, 1920); } }
  captions(g, p.caps, t);
}
export const Letters = (p) => {
  const f = useCurrentFrame(), ref = useRef(null), [handle] = useState(() => delayRender('fonts')), [ready, setReady] = useState(false);
  useLayoutEffect(() => { Promise.all([document.fonts.load('italic 900 64px Montserrat'), document.fonts.load('900 64px Montserrat'), document.fonts.load('40px "Noto Color Emoji"', '🙏😭')]).then(() => { setReady(true); continueRender(handle); }); }, []);
  useLayoutEffect(() => { if (ready) draw(ref.current.getContext('2d'), f, p); }, [f, ready]);
  return <AbsoluteFill><canvas ref={ref} width={1080} height={1920} />{p.audio && <Audio src={staticFile(p.audio)} />}</AbsoluteFill>;
};

// "Every car is a birthday" race on a 2D canvas. Props: {T: [10 line starts], dur, caps: [{t, e, w: [{w, t, hi}]}], audio}.
import React, {useLayoutEffect, useRef, useState} from 'react';
import {AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame} from 'remotion';
import '@fontsource/montserrat/900-italic.css';
import '@fontsource/montserrat/900.css';
import {simulate, rng, cl, sm, mix, seg, FPS, N, HALF, SEG, BLOW, BUMPS} from './birthdaySim.mjs';

export const birthdayFrames = (p) => Math.round(p.dur * FPS);
export const INK = '#1b1426', HI = '#ffd23f', TAU = Math.PI * 2, K = 2; // sprites are drawn at twice their size
export const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
export const sprite = (w, h, fn) => { const c = document.createElement('canvas'); c.width = w * K; c.height = h * K; const g = c.getContext('2d'); g.scale(K, K); g.translate(w / 2, h / 2); g.lineJoin = g.lineCap = 'round'; fn(g); c.w = w; c.h = h; return c; };
export const put = (g, s, x, y, a = 0, k = 1) => { g.save(); g.translate(x, y); if (a) g.rotate(a); g.drawImage(s, -s.w * k / 2, -s.h * k / 2, s.w * k, s.h * k); g.restore(); };
const PAIRS = ['#ff4d5e #ffe9d6', '#2f9bff #ffe14d', '#ff9f1c #2a2f6b', '#26c485 #fff4c2', '#a45cff #ffd23f', '#ff6fb5 #3b2a6b', '#18c7d9 #ff5a3c', '#f4d35e #d7263d', '#f2f2f2 #e63946', '#3a5bdc #ff9fd6', '#8bd346 #1f4e5f', '#ff7043 #fff176'].map((s) => s.split(' '));
export const col = (n) => { const [a, b] = PAIRS[(n * 5) % 12]; return n % 2 ? [a, b] : [b === '#fff4c2' ? '#ffe08a' : a, b]; };

export function car(n, state, txt = String(n)) { // chunky toy racer from above, nose up. state: 0 fine, 1 burnt, 2 patched up
  const [a, b] = state === 1 ? ['#4a4450', '#6b6472'] : col(n);
  return sprite(150, 210, (g) => {
    const wheel = (x, y, h) => { g.fillStyle = '#2b2433'; g.strokeStyle = INK; g.lineWidth = 5; rr(g, x - 13, y - h / 2, 26, h, 8); g.fill(); g.stroke(); g.strokeStyle = '#5b5266'; g.lineWidth = 3; for (let i = -1; i < 2; i++) { g.beginPath(); g.moveTo(x - 7, y + i * h / 4); g.lineTo(x + 7, y + i * h / 4); g.stroke(); } };
    if (state !== 1) { wheel(-45, -46, 40); wheel(47, 48, 46); } wheel(45, -46, 40); if (state !== 1) wheel(-47, 48, 46);
    g.strokeStyle = INK; g.lineWidth = 6; g.fillStyle = b; rr(g, -44, 70, 88, 20, 7); g.fill(); g.stroke(); // rear wing
    g.fillStyle = b; rr(g, -40, -92, 80, 17, 8); g.fill(); g.stroke(); // front wing
    g.fillStyle = a; g.beginPath(); g.moveTo(-15, -86); g.quadraticCurveTo(0, -102, 15, -86); g.bezierCurveTo(24, -50, 38, -26, 37, 14); g.lineTo(33, 72); g.quadraticCurveTo(0, 84, -33, 72); g.lineTo(-37, 14); g.bezierCurveTo(-38, -26, -24, -50, -15, -86); g.closePath(); g.fill(); g.stroke();
    g.save(); g.clip(); g.fillStyle = b; g.fillRect(-6, -100, 12, 60); g.fillStyle = '#ffffff40'; g.fillRect(-37, -100, 12, 190); g.fillStyle = '#00000022'; g.fillRect(24, -100, 14, 190); g.restore();
    g.lineWidth = 5; g.fillStyle = '#2b2433'; g.beginPath(); g.ellipse(0, -30, 18, 22, 0, 0, TAU); g.fill(); g.stroke(); // cockpit and helmet
    g.fillStyle = state === 1 ? '#8a8292' : b; g.beginPath(); g.arc(0, -27, 14, 0, TAU); g.fill(); g.stroke(); g.fillStyle = '#9be7ff'; rr(g, -10, -39, 20, 8, 4); g.fill();
    g.lineWidth = 5; g.fillStyle = state === 1 ? '#d8d0c4' : '#fff'; g.beginPath(); g.arc(0, 30, 32, 0, TAU); g.fill(); g.stroke();
    g.fillStyle = INK; g.font = `900 ${txt.length > 1 ? 38 : 44}px Montserrat`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, 0, 32);
    if (state === 1) { g.strokeStyle = INK; g.lineWidth = 4; for (const [x, y] of [[-20, -8], [18, 4], [-4, 62]]) { g.beginPath(); g.moveTo(x - 9, y - 6); g.lineTo(x, y); g.lineTo(x - 4, y + 7); g.lineTo(x + 9, y + 12); g.stroke(); } }
    if (state === 2) for (const [x, y, q] of [[-22, -4, .6], [20, 62, -.5], [8, -66, .3]]) { g.save(); g.translate(x, y); g.rotate(q); g.fillStyle = '#f3c79a'; g.lineWidth = 3; rr(g, -15, -6, 30, 12, 6); g.fill(); g.stroke(); g.fillStyle = '#d9a06f'; g.fillRect(-5, -4, 10, 8); g.restore(); }
  });
}
export const blob = (r, a, b) => sprite(r * 2.6, r * 2.6, (g) => { g.lineWidth = 5; g.strokeStyle = INK; const c = (f) => { for (let i = 0; i < 7; i++) { const q = i / 7 * TAU; g.beginPath(); g.arc(Math.cos(q) * r * .52, Math.sin(q) * r * .52, r * .46, 0, TAU); f(); } }; c(() => g.stroke()); g.fillStyle = a; c(() => g.fill()); g.beginPath(); g.arc(0, 0, r * .7, 0, TAU); g.fill(); g.fillStyle = b; g.beginPath(); g.arc(-r * .2, -r * .24, r * .4, 0, TAU); g.fill(); });
let S = null;
export function sprites() {
  if (S) return S;
  const r = rng(9);
  S = {car: [...Array(N)].map((_, i) => car(i + 1, 0)), burnt: car(18, 1), patched: car(18, 2), smoke: blob(40, '#8d8696', '#aaa3b3'), dark: blob(40, '#4b4454', '#6a6275'), fire: blob(40, '#ff7a1a', '#ffd23f'), dust: blob(40, '#efe7da', '#ffffff'),
    tree: [0, 1, 2].map((v) => sprite(190, 190, (g) => { g.strokeStyle = INK; g.lineWidth = 6; const base = ['#1f9d6b', '#2bb673', '#178a63'][v]; g.fillStyle = base; const pts = 9; g.beginPath(); for (let i = 0; i <= pts * 8; i++) { const q = i / pts / 8 * TAU, R = 70 + 9 * Math.abs(Math.sin(q * pts / 2)) - (v === 1 ? 14 : 0); g.lineTo(Math.cos(q) * R, Math.sin(q) * R); } g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#ffffff2e'; for (const [x, y, R] of [[-22, -24, 22], [16, -30, 13], [-34, 10, 10]]) { g.beginPath(); g.arc(x, y, R, 0, TAU); g.fill(); } })),
    bush: sprite(110, 90, (g) => { g.strokeStyle = INK; g.lineWidth = 5; g.fillStyle = '#5fcf80'; for (const d of [1, 0]) for (const [x, y, R] of [[-24, 6, 22], [22, 8, 20], [0, -8, 26]]) { g.beginPath(); g.arc(x, y, R, 0, TAU); d ? g.stroke() : g.fill(); } }),
    tyre: sprite(60, 60, (g) => { g.strokeStyle = INK; g.lineWidth = 5; g.fillStyle = '#2b2433'; g.beginPath(); g.arc(0, 0, 23, 0, TAU); g.fill(); g.stroke(); g.fillStyle = '#d8d0c4'; g.beginPath(); g.arc(0, 0, 10, 0, TAU); g.fill(); g.stroke(); }),
    gift: ['#ff4d5e', '#2f9bff', '#a45cff'].map((c) => sprite(110, 110, (g) => { g.strokeStyle = INK; g.lineWidth = 6; g.fillStyle = c; rr(g, -36, -36, 72, 72, 8); g.fill(); g.stroke(); g.fillStyle = HI; g.fillRect(-8, -34, 16, 68); g.fillRect(-34, -8, 68, 16); g.beginPath(); g.ellipse(-13, 0, 14, 9, .5, 0, TAU); g.ellipse(13, 0, 14, 9, -.5, 0, TAU); g.fill(); g.lineWidth = 4; g.stroke(); })),
    stand: sprite(230, SEG * 14, (g) => { const h = SEG * 14; g.fillStyle = '#3b3350'; g.strokeStyle = INK; g.lineWidth = 8; rr(g, -108, -h / 2 + 8, 216, h - 16, 14); g.fill(); g.stroke(); for (let c = 0; c < 4; c++) { g.fillStyle = c % 2 ? '#564a73' : '#4a4066'; g.fillRect(-98 + c * 50, -h / 2 + 18, 46, h - 36); } }),
    fans: [...Array(6)].map((_, i) => sprite(44, 44, (g) => { g.strokeStyle = INK; g.lineWidth = 4; g.fillStyle = ['#ff4d5e', '#2f9bff', '#ffd23f', '#26c485', '#ff6fb5', '#f2f2f2'][i]; rr(g, -15, -4, 30, 20, 9); g.fill(); g.stroke(); g.fillStyle = ['#f3c79a', '#8a5a3b', '#d9a06f'][i % 3]; g.beginPath(); g.arc(0, -5, 10, 0, TAU); g.fill(); g.stroke(); }))};
  S.rand = [...Array(4096)].map(() => r());
  return S;
}
export function label(g, txt, x, y, size, o = {}) { // outlined text, optional box
  g.save(); g.translate(x, y); if (o.a) g.rotate(o.a); if (o.k !== undefined) g.scale(o.k, o.k);
  g.font = `italic 900 ${size}px Montserrat`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; const w = g.measureText(txt).width;
  if (o.box) { g.fillStyle = o.box; g.strokeStyle = INK; g.lineWidth = 9; rr(g, -w / 2 - size * .32, -size * .64, w + size * .64, size * 1.24, size * .26); g.stroke(); g.fill(); g.fillStyle = o.ink ?? INK; g.fillText(txt, 0, size * .03); }
  else { g.strokeStyle = INK; g.lineWidth = size * .3; g.strokeText(txt, 0, 0); g.fillStyle = o.ink ?? '#fff'; g.fillText(txt, 0, 0); }
  g.restore();
}

// grass, kerbs, road, trees, tyres and fans; the canvas is already moved to the camera
export function road(g, s, {segs}, {cx, cy, z, camX, FY, t}) {
  const sy = (Y) => cy - Y, i0 = Math.floor((cy - (1920 - FY) / z) / SEG) - 3, i1 = Math.ceil((cy + FY / z) / SEG) + 3, R = (i, k) => s.rand[(((i % segs) + segs) % segs * 7 + k) % 4096];
  // grass stripes, sand, road, kerbs
  for (let i = i0; i <= i1; i++) if (Math.floor((((i % segs) + segs) % segs) / 8) % 2) { g.fillStyle = '#35996f'; g.fillRect(camX - 1100, sy((i + 1) * SEG) - 1, 2200, SEG + 2); }
  const strip = (l, r, color, test) => { g.fillStyle = color; for (let i = i0; i <= i1; i++) { if (test && !test(((i % segs) + segs) % segs)) continue; const a = cx(i * SEG), b = cx((i + 1) * SEG), y = sy(i * SEG), y2 = sy((i + 1) * SEG) - 1.5; g.beginPath(); g.moveTo(a + l, y); g.lineTo(a + r, y); g.lineTo(b + r, y2); g.lineTo(b + l, y2); g.closePath(); g.fill(); } };
  strip(-HALF - 190, HALF + 190, '#e9c98b', (i) => Math.floor(i / 32) % 4 === 1); strip(-HALF - 44, HALF + 44, INK); strip(-HALF - 38, HALF + 38, '#fff'); strip(-HALF - 38, HALF + 38, '#ff4d5e', (i) => Math.floor(i / 2) % 2);
  strip(-HALF - 6, HALF + 6, INK); strip(-HALF, HALF, '#4c4a63'); strip(-150, 150, '#55536e'); strip(-HALF + 14, -HALF + 22, '#ffffffcc'); strip(HALF - 22, HALF - 14, '#ffffffcc');
  strip(-4, 4, '#ffffff55', (i) => i % 8 < 4);
  // things beside the road
  for (let i = i0 - 14; i <= i1 + 8; i++) { const m = ((i % segs) + segs) % segs, Y = i * SEG, x = cx(Y), y = sy(Y);
    const zone = Math.floor(m / 32) % 4;
    if (zone === 3 && m % 16 === 8) for (const d of [-1, 1]) { const X = x + d * (HALF + 175); put(g, s.stand, X, y); for (let a = 0; a < 13; a++) for (let c = 0; c < 4; c++) { const q = R(m * 5 + a * 4 + c, d + 2); if (q > .12) put(g, s.fans[Math.floor(q * 97) % 6], X - 75 + c * 50, y - 240 + a * 40 - Math.abs(Math.sin(t * 9 + q * 20)) * 8); } }
    else if (zone !== 3 && m % 5 === 0) for (const d of [-1, 1]) { const q = R(m, d + 1), X = x + d * (HALF + (zone === 1 ? 270 : 120) + q * 190), o = R(m, d + 4);
      if (o < .62) put(g, s.tree[Math.floor(o * 40) % 3], X, y, o * 6, .8 + q * .5); else if (o < .85) put(g, s.bush, X, y); else if (zone !== 1) put(g, s.gift[Math.floor(o * 60) % 3], X, y, o * 3, 1.1); }
    if (zone === 1 && m % 2 === 0) for (const d of [-1, 1]) put(g, s.tyre, x + d * (HALF + 178), y, 0, .85);
  }
  return {sy, i0, i1};
}
export function captions(g, caps, t) {
  const cap = caps.find((c) => t >= c.t && t < c.e); if (cap) { const size = cap.size ?? 84, y0 = cap.y ?? 1450; g.font = `italic 900 ${size}px Montserrat`; const lines = [[]]; let w = 0; const sp = size * .3;
    for (const q of cap.w) { const m = g.measureText(q.w).width; if (w + m > 900 && lines.at(-1).length) { lines.push([]); w = 0; } lines.at(-1).push({...q, m}); w += m + sp; }
    const k = mix(.82, 1, sm((t - cap.t + (cap.t < .1 ? 1 : 0)) / .1)); g.save(); g.translate(540, y0); g.scale(k, k);
    lines.forEach((ln, i) => { const W = ln.reduce((a, q) => a + q.m + sp, -sp); let x = -W / 2; const y = (i - (lines.length - 1) / 2) * size * 1.28; for (const q of ln) { const on = q.hi && t >= q.t; label(g, q.w, x + q.m / 2, y, size, on ? {box: HI, a: -.02, k: 1 + .14 * (1 - sm((t - q.t) / .14))} : {}); x += q.m + sp; } }); g.restore(); }
}
function draw(g, f, p) {
  const s = sprites(), sim = simulate(p.T, p.dur), T = p.T, t = f / FPS, fr = sim.frames[f], D = sim.dist[f], {segs, L} = sim;
  const cx = (Y) => 200 * Math.sin(Y / L * TAU * 4) + 95 * Math.sin(Y / L * TAU * 9 + 1), at = (n) => fr[n - 1];
  // camera: [progress it looks at, zoom], blended from cue to cue
  const c18 = at(18), home = sim.frames[0][17].p, A = 1.42, wide = .9;
  let cp = home - 60, z = A;
  const go = (t0, len, P, Z) => { const k = sm(seg(t, t0, t0 + len)); cp = mix(cp, P, k); z = mix(z, Z, k); };
  if (t > BLOW && t < T[8]) { cp = mix(cp, c18.p - 40, sm(seg(t, BLOW, BLOW + .35))); z = mix(z, 2.15, sm(seg(t, BLOW + .3, T[2] - .3))); }
  go(T[2] - .32, .55, -175, wide); go(T[3] - .3, .7, 640, 1.42); go(T[4] - .2, .5, at(27).p + 90, 1.38); go(T[5] - .2, .45, at(4).p + 150, 1.35); go(T[6] - .1, .8, 330, 1.12); go(T[7] + .5, .8, -110, .92);
  go(T[8] - .15, .35, at(18).p + 170, 1.3); go(T[9] - .1, .7, -150, .94); go(p.dur - .75, .75, home - 60, A);
  const cy = D + cp, shake = [[BLOW, 40, .7], [sim.oilAt + .1, 16, .5], [T[5] + .3, 12, .8], [T[8], 14, .8], [T[2] - 1.25, 20, .5]].reduce((a, [q, k, d]) => a + (t > q && t < q + d ? k * (1 - (t - q) / d) ** 2 : 0), 0);
  const camX = cx(cy) * .9 + (t > BLOW && t < T[2] ? (c18.q) * .5 * sm(seg(t, BLOW, BLOW + .6)) : 0), FY = 880;
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.fillStyle = '#2f8f68'; g.fillRect(0, 0, 1080, 1920);
  g.save(); g.translate(540 + Math.sin(f * 2.9) * shake, FY + Math.cos(f * 3.7) * shake); g.scale(z, z); g.translate(-camX, 0);
  const {sy, i0, i1} = road(g, s, sim, {cx, cy, z, camX, FY, t});
  const X = (c, Y) => cx(Y) + c.q, world = (n, ff) => { const c = sim.frames[ff][n - 1], Y = sim.dist[ff] + c.p; return [cx(Y) + c.q, Y, c]; };
  // the oil
  const oilF = Math.round(sim.oilAt * FPS), [ox, oY] = world(27, Math.min(sim.F - 1, oilF));
  g.save(); g.translate(ox, sy(oY + 70)); g.fillStyle = '#17121f'; g.beginPath(); g.ellipse(0, 0, 92, 58, .2, 0, TAU); g.ellipse(74, 40, 26, 17, 0, 0, TAU); g.ellipse(-80, -34, 20, 14, 0, 0, TAU); g.fill(); g.strokeStyle = '#a45cff'; g.lineWidth = 6; g.beginPath(); g.ellipse(-10, -8, 58, 30, .2, 3.4, 5.4); g.stroke(); g.strokeStyle = '#18c7d9'; g.beginPath(); g.ellipse(6, 8, 50, 26, .2, .4, 2); g.stroke(); g.restore();
  // skid marks of the spinning cars
  const skid = (n, a, b) => { g.strokeStyle = '#211b2ccc'; g.lineWidth = 15; for (const d of [-34, 34]) { g.beginPath(); for (let k = Math.round(a * FPS); k <= Math.min(f, Math.round(b * FPS)); k++) { const [x, Y, c] = world(n, k); g.lineTo(x + Math.cos(c.a) * d, sy(Y) + Math.sin(c.a) * d); } g.stroke(); } };
  if (t > BLOW && t < T[3]) skid(18, BLOW, BLOW + 1.9); if (t > sim.oilAt && t < T[6]) skid(27, sim.oilAt, sim.oilAt + 1.5);
  // puffs left behind: [from, to, car, sprite, every n frames, life, start size, growth]
  const puffs = [[p.dur - .5, p.dur, 18, 'smoke', 2, .6, .3, .9], [0, BLOW, 18, 'smoke', 1, .6, .3, .9], [BLOW, T[2] + .4, 18, 'dark', 3, 1.7, .5, 1.5], [sim.oilAt, sim.oilAt + 1.7, 27, 'dust', 2, .8, .4, 1.2], [T[5] + .3, T[5] + 2.6, 4, 'dust', 2, .55, .3, .9], [T[8], T[8] + 1.7, 18, 'smoke', 2, .8, .35, 1.1]];
  for (const [a, b, n, sp, ev, life, k0, gr] of puffs) for (let k = Math.round(a * FPS); k <= Math.min(f, b * FPS, sim.F - 1); k += ev) { const u = (f - k) / FPS / life; if (u >= 1 || u < 0) continue; const [x, Y] = world(n, k), q = s.rand[k * 3 + n], up = sp === 'dark' ? 170 * u : 0; g.globalAlpha = 1 - u * u; put(g, s[sp], x + (q - .5) * 60 + (sp === 'dark' ? u * 70 : 0), sy(Y) + 60 * (sp !== 'dark') - up, q * 6, k0 + gr * u); }
  g.globalAlpha = 1;
  // cars, back to front
  const boosted = (n) => { const b = BUMPS.indexOf(n), q = T[7] + 1 + b * .36; return (n === 4 && t > T[5] + .25 && t < T[5] + 2.7) || (n === 18 && t > T[8] && t < T[8] + 1.7) || (b >= 0 && t > q && t < q + 1.1); };
  const pop = (n) => { const d = (t - T[2] - .15) * 13 - n; return t > T[2] && t < T[3] ? 1 + .2 * Math.max(0, 1 - Math.abs(d) / 2.4) : 1; }; // the "find yours" wave runs through 1 to 31
  const star = t > T[3] - .1 && t < T[4] - .2 ? [9, 22] : t >= T[4] - .2 && t < T[5] - .2 ? [27] : t >= T[5] - .2 && t < T[6] - .1 ? [4] : (t >= T[8] - .1 && t < T[9]) || t < BLOW ? [18] : [];
  const order = fr.map((c, i) => ({...c, n: i + 1})).sort((a, b) => star.includes(a.n) - star.includes(b.n) || b.p - a.p);
  for (const c of order) { const Y = D + c.p; if (Y < i0 * SEG || Y > i1 * SEG) continue;
    const x = X(c, Y), y = sy(Y), dir = Math.atan2(cx(Y + 60) - cx(Y - 60), 120), wreck = c.n === 18 && t > BLOW && t < T[8], img = wreck ? s.burnt : c.n === 18 && t >= T[8] && t < T[9] + .15 ? s.patched : s.car[c.n - 1], k = pop(c.n) * .98, ang = dir + c.a, bob = wreck ? 0 : Math.sin(f * 1.7 + c.n) * 1.6;
    g.fillStyle = '#12101c55'; g.save(); g.translate(x + 12, y + 14); g.rotate(ang); rr(g, -52, -88, 104, 180, 26); g.fill(); g.restore();
    if (boosted(c.n)) { g.save(); g.translate(x, y); g.rotate(ang); const h = 110 + 34 * Math.sin(f * 2.3); for (const [q, w, H] of [['#ff7a1a', 30, h], [HI, 18, h * .66], ['#fff', 8, h * .36]]) { g.fillStyle = q; g.beginPath(); g.moveTo(-w, 88); g.quadraticCurveTo(-w * .9, 88 + H * .6, 0, 88 + H); g.quadraticCurveTo(w * .9, 88 + H * .6, w, 88); g.fill(); } g.restore(); }
    if (c.n === 18 && t < BLOW) for (let i = 0; i < 7; i++) put(g, s.fire, x + (s.rand[i + f] - .5) * 60, y - 60 + i * 16 + Math.sin(f * 2 + i) * 9, i + f, .35 + .5 * seg(t, -.3, BLOW) * s.rand[i * 3 + f]);
    if (star.includes(c.n)) { g.strokeStyle = HI; g.lineWidth = 9; g.globalAlpha = .75 + .25 * Math.sin(f * .6); g.beginPath(); g.arc(x, y + 6, 104 + 5 * Math.sin(f * .4), 0, TAU); g.stroke(); g.globalAlpha = 1; }
    put(g, img, x, y + bob, ang, k);
    if (pop(c.n) > 1.04) { g.strokeStyle = HI; g.lineWidth = 9; g.beginPath(); g.arc(x + Math.sin(-ang) * 30, y + 30, 38 * k, 0, TAU); g.stroke(); }
    if (wreck && t > BLOW + .9) { for (let i = 0; i < 4; i++) put(g, s.fire, x + Math.cos(ang) * (i - 1.5) * 15 + Math.sin(ang) * 40, y - 46 + Math.sin(f * .9 + i * 2) * 7, i + f * .2, .3 + .13 * Math.sin(f * .7 + i * 1.7)); }
    if (wreck && t > T[1] + .2) { const k = sm(seg(t, T[1] + .2, T[1] + .5)), q = Math.sin(t * 9) * .22; g.save(); g.translate(x + 8, y - 30); g.scale(k, k); g.rotate(q); g.strokeStyle = INK; g.lineWidth = 11; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -150); g.stroke(); g.strokeStyle = '#d9a06f'; g.lineWidth = 5; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -148); g.stroke(); g.fillStyle = '#fff'; g.strokeStyle = INK; g.lineWidth = 6; g.beginPath(); g.moveTo(3, -148); g.quadraticCurveTo(50, -168 + 14 * Math.sin(t * 14), 100, -146); g.lineTo(98, -82); g.quadraticCurveTo(50, -100 + 14 * Math.sin(t * 14), 3, -84); g.closePath(); g.fill(); g.stroke(); g.restore(); }
  }
  if (t > T[1] && t < T[2]) { const u = (t - T[1]) / (T[2] - T[1]), [wx] = world(18, f), Y = D + c18.p; put(g, s.tyre, wx - 330 + u * 620, sy(Y) + 190 - Math.abs(Math.sin(u * 13)) * 60 * (1 - u), t * 9, 1.15); }
  // the blast: fireballs, wheels and bits fly out, then a comic burst
  const e = t - BLOW, again = T[2] - 1.25; // it blows up a second, smaller time on "sorry"
  for (const [t0, size, word] of [[BLOW, 1, 'BOOM!'], [again, .62, 'pop!']]) { const e = t - t0; if (e < -.02 || e > 1.5) continue; const [bx, bY] = world(18, Math.min(f, Math.round(t0 * FPS) + (size < 1 ? 99 : 0))), y0 = sy(bY + (size < 1 ? 0 : V0(e))), r = s.rand; g.save(); g.translate(bx, y0); g.scale(size, size); g.translate(-bx, -y0);
    for (let i = 0; i < 16; i++) { const q = i / 16 * TAU + r[i], d = (60 + 190 * r[i + 20]) * (1 - Math.exp(-6 * e)), u = cl(e / (.45 + .5 * r[i + 40])); if (u >= 1) continue; g.globalAlpha = 1 - u ** 3; put(g, u > .55 ? s.dark : s.fire, bx + Math.cos(q) * d, y0 + Math.sin(q) * d, q, .5 + 1.5 * Math.sin(u * 2.4)); } g.globalAlpha = 1;
    for (let i = 0; i < 14; i++) { const q = r[i + 60] * TAU, sp = 420 + 620 * r[i + 80], x = bx + Math.cos(q) * sp * e, y = y0 + Math.sin(q) * sp * e, k = 1 + 1.5 * Math.sin(Math.min(1, e / .9) * Math.PI); if (i < 3) put(g, s.tyre, x, y, e * 12, k); else if (e < 1) { g.save(); g.translate(x, y); g.rotate(e * 14 + i); g.fillStyle = [col(18)[0], col(18)[1], '#6b6472'][i % 3]; g.strokeStyle = INK; g.lineWidth = 4; g.fillRect(-13 * k, -8 * k, 26 * k, 16 * k); g.strokeRect(-13 * k, -8 * k, 26 * k, 16 * k); g.restore(); } }
    if (e < .85) { const k = (e < .12 ? 1.35 * sm(e / .12) : 1.35 - .25 * sm((e - .12) / .12)) * (e > .65 ? 1 - sm((e - .65) / .2) : 1); g.save(); g.translate(bx, y0 - 60); g.rotate(-.1); g.scale(k, k); for (const [R1, R2, c] of [[205, 142, INK], [190, 132, '#ff4d5e'], [150, 106, HI]]) { g.fillStyle = c; g.beginPath(); for (let i = 0; i < 24; i++) { const a = i / 24 * TAU, R0 = i % 2 ? R2 : R1; g.lineTo(Math.cos(a) * R0 * 1.15, Math.sin(a) * R0 * .85); } g.closePath(); g.fill(); } label(g, word, 0, 4, 84); g.restore(); } g.restore(); }
  // comments come in: a bubble with the date, and that car jumps
  BUMPS.forEach((n, i) => { const q = T[7] + 1 + i * .36, u = t - q; if (u < -.1 || u > 1.1) return; const c = at(n), Y = D + c.p, x = X(c, Y), y = sy(Y), side = c.q > 0 ? -1 : 1, k = sm((u + .1) / .16) * (u > .9 ? 1 - sm((u - .9) / .2) : 1), txt = ['7', '14th!!', "I'm 25", '3', '30 🎂', '11', '1st!', '16'][i];
    g.save(); g.translate(x + side * 96, y - 96); g.scale(k * 1.12, k * 1.12); g.font = '900 46px Montserrat, "Noto Color Emoji"'; g.textAlign = 'center'; g.textBaseline = 'middle'; const w = g.measureText(txt).width + 50; g.fillStyle = '#fff'; g.strokeStyle = INK; g.lineWidth = 7; g.beginPath(); g.moveTo(-side * 14 - 14, 26); g.lineTo(-side * 46, 66); g.lineTo(-side * 14 + 16, 26); g.closePath(); g.stroke(); rr(g, -w / 2, -38, w, 74, 30); g.stroke(); g.fill(); g.beginPath(); g.moveTo(-side * 14 - 14, 24); g.lineTo(-side * 46, 66); g.lineTo(-side * 14 + 16, 24); g.fill(); g.fillStyle = INK; g.fillText(txt, 0, 1); g.restore(); });
  // car 4's place, counting up from last
  if (t > T[5] - .1 && t < T[6]) { const c = at(4), Y = D + c.p, rank = 1 + fr.filter((o, i) => i !== 3 && o.p > c.p).length, ord = (n) => n + (n % 100 > 10 && n % 100 < 14 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] ?? 'th'); label(g, rank > 29 ? 'LAST' : ord(rank).toUpperCase(), X(c, Y), sy(Y) - 158, 62, {box: rank < 4 ? HI : '#ff4d5e', ink: rank < 4 ? INK : '#fff', a: -.06, k: 1 + .08 * Math.sin(f * .8)}); }
  if (t > T[3] + .1 && t < T[4] - .1) for (const [n, w] of [[9, '1ST'], [22, '2ND']]) if (n === 9 || t > T[3] + 1.1) { const c = at(n), Y = D + c.p; label(g, w, X(c, Y) + (n === 9 ? -128 : 128), sy(Y) - 60, 50, {box: n === 9 ? HI : '#fff', a: n === 9 ? -.08 : .08}); }
  if (t > T[8] + .1 && t < T[9]) { const c = at(18), Y = D + c.p; label(g, "I'M BACK!", X(c, Y), sy(Y) - 160, 58, {box: HI, a: -.05, k: 1 + .06 * Math.sin(f * .9)}); }
  g.restore();
  // speed lines, slow-motion mood, blast flash
  const fast = sim.slow(t) * (t > BLOW + .4 && t < T[2] - .3 ? 0 : 1); g.strokeStyle = '#ffffff'; g.lineWidth = 5; for (let i = 0; i < 16; i++) { const x = i % 2 ? 30 + s.rand[i] * 170 : 1050 - s.rand[i] * 170, y = ((s.rand[i + 30] * 2300 + f * 95) % 2500) - 300; g.globalAlpha = .28 * fast; g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 210); g.stroke(); } g.globalAlpha = 1;
  const dim = .5 * sm(seg(t, T[6] - .05, T[6] + .3)) * (1 - sm(seg(t, T[7] - .1, T[7] + .2))); if (dim) { g.fillStyle = `rgba(20,12,40,${dim})`; g.fillRect(0, 0, 1080, 1920); }
  if (e >= 0 && e < .12) { g.fillStyle = `rgba(255,250,225,${.85 * (1 - e / .12)})`; g.fillRect(0, 0, 1080, 1920); }
  captions(g, p.caps, t);
  function V0() { return sim.dist[f] - sim.dist[Math.round(BLOW * FPS)] > 0 ? Math.min(sim.dist[f] - sim.dist[Math.round(BLOW * FPS)], 300 * (1 - Math.exp(-3 * e))) : 0; }
}

export const Birthday = (p) => {
  const f = useCurrentFrame(), ref = useRef(null), [handle] = useState(() => delayRender('fonts')), [ready, setReady] = useState(false);
  useLayoutEffect(() => { Promise.all([document.fonts.load('italic 900 64px Montserrat'), document.fonts.load('900 64px Montserrat'), document.fonts.load('40px "Noto Color Emoji"', '🎂')]).then(() => { setReady(true); continueRender(handle); }); }, []);
  useLayoutEffect(() => { if (ready) draw(ref.current.getContext('2d'), f, p); }, [f, ready]);
  return <AbsoluteFill><canvas ref={ref} width={1080} height={1920} />{p.audio && <Audio src={staticFile(p.audio)} />}</AbsoluteFill>;
};

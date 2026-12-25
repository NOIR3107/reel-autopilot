// Birthday race driven by real votes: cars line up by the number of comments their date got. T = the ten line starts, W = moments inside lines.
import {FPS, N, HALF, V, SEG, BLOW, rng, cl, sm, mix, seg} from './birthdaySim.mjs';
export const BUMP = [14, 20, 2, 26, 5, 6, 30, 17];
const cache = new Map();
export function simulate({T, W, dur, votes, top, zero, back, seed = 8}) {
  const key = JSON.stringify([T, W, dur, votes, seed]); if (cache.has(key)) return cache.get(key);
  const r = rng(seed), slot = (s) => { const row = Math.floor(s / 5), c = s % 5; return {p: (2.6 - row) * 186 - (c % 2 ? 78 : 0), q: (c - 2) * 134}; };
  const rank = [...Array(N)].map((_, i) => i + 1).filter((n) => ![top, zero, back].includes(n)).sort((a, b) => votes[b] - votes[a] || a - b), three = rank.slice(0, 3), rest = rank.slice(3);
  const fin = {[top]: {p: 800, q: 0}, [zero]: {p: -960, q: 0}, [back]: slot(12)}; three.forEach((n, i) => fin[n] = {p: 530 - (i === 1 ? 0 : 46), q: (i - 1) * 205}); rest.forEach((n, i) => fin[n] = slot(i + 5 + (i + 5 >= 12)));
  const free = [...Array(31).keys()].filter((s) => s !== 7 && s !== 30); for (let i = free.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [free[i], free[j]] = [free[j], free[i]]; }
  const cars = [...Array(N)].map((_, i) => { const n = i + 1, s = n === top ? 7 : n === back ? 30 : free.pop(), h0 = s === 30 ? {p: -2600, q: 0} : slot(s);
    return {n, s, h0, h1: fin[n], p: h0.p, q: h0.q, vp: 0, vq: 0, a: 0, f: [1 + Math.floor(r() * 4), 5 + Math.floor(r() * 6)].map((k) => k * 2 * Math.PI / dur * 3), h: [r() * 7, r() * 7]}; });
  const by = (n) => cars[n - 1], near = cars.filter((c) => [2, 6, 8, 12, 1, 3].includes(c.s)), scorched = cars.find((c) => c.s === 12).n, boom = T[7] - .42;
  const line = (t) => sm(seg(t, T[2] - .3, T[2] + 1.3)) * (1 - sm(seg(t, T[9] + .8, dur - .5))), F = Math.round(dur * FPS), frames = [], dist = [0];
  const slow = (t) => 1 - .72 * sm(seg(t, T[7] - .15, T[7] + .2)) * (1 - sm(seg(t, T[8] - .25, T[8])));
  for (let f = 0; f < F; f++) dist.push(dist[f] + V * slow(f / FPS) / FPS);
  const special = (c, t) => { const n = c.n, u = t - BLOW;
    if (n === top && t >= BLOW && t < T[2] - .1) return [c.h0.p + 700 * (1 - Math.exp(-2.6 * u)), c.h0.q + 26 * Math.sin(u * 7) * Math.exp(-u), .1 * Math.sin(u * 9) * Math.exp(-u * 1.4), 1];
    if (near.includes(c) && t >= BLOW && t < BLOW + 1.5) { const d = Math.sign(c.h0.q) || .3, k = 1 - (1 - cl(u / 1.5)) ** 3, back_ = c.s === 12 ? 230 : 130; return [c.h0.p - back_ * k, c.h0.q + d * 96 * k, d * Math.PI * (c.s === 12 ? 0 : 4) * k + (c.s === 12 ? Math.sin(u * 16) * .3 * Math.exp(-u * 2) : 0), 1]; }
    if (n === back) { const at = c.h1;
      if (t < T[6] - .05) return [-2600, 0, 0, 1];
      if (t < boom) { const k = seg(t, T[6] - .05, T[6] + .95); return [mix(-1300, at.p, 1 - (1 - k) ** 2.4), at.q + 50 * Math.sin(k * 8) * (1 - k), 0, 1]; }
      const e = t - boom; if (t < T[9] + .3) return [at.p - (V * .3) * (e - (1 - Math.exp(-1.5 * e)) / 1.5), at.q + 50 * sm(e), 5.2 * (1 - Math.exp(-2 * e)), 1]; return [-2600, 0, 0, 1]; }
    if (n === zero && t > T[4] && t < W.square) return [c.h1.p - 60 + 40 * Math.sin(t * 2.2), 120 * Math.sin((t - T[4]) * 2.6), 0];
    const b = BUMP.indexOf(n); if (b >= 0) { const q = W.bump + b * .22; if (t > q && t < q + 1.3) return [c.p + 60, c.q, 0]; }
    return null; };
  const step = (t, dt) => { const go = cars.map((c) => special(c, t)), k = line(t);
    cars.forEach((c, i) => { const s = go[i];
      if (s?.[3]) { const p0 = c.p, q0 = c.q; c.p = s[0]; c.q = Math.max(-HALF + 52, Math.min(HALF - 52, s[1])); c.vp = Math.max(-900, Math.min(900, (c.p - p0) / dt)); c.vq = (c.q - q0) / dt; c.spin = s[2]; c.hard = 1; return; }
      c.hard = 0; c.spin = 0; const hp = mix(c.h0.p, c.h1.p, k), hq = mix(c.h0.q, c.h1.q, k), tp = (s?.[0] ?? hp) + 30 * Math.sin(c.f[0] * t + c.h[0]), tq = (s?.[1] ?? hq) + 15 * Math.sin(c.f[1] * t + c.h[1]);
      let fp = 24 * (tp - c.p) - 8 * c.vp, fq = 26 * (tq - c.q) - 8 * c.vq;
      cars.forEach((o, j) => { if (o === c) return; const dp = c.p - o.p, dq = c.q - o.q, L = o.hard ? 250 : 172, Q = o.hard ? 140 : 108;
        if (Math.abs(dp) < L && Math.abs(dq) < Q) { const e = (1 - Math.abs(dp) / L) * (1 - Math.abs(dq) / Q); fq += (dq || (i - j)) / Math.abs(dq || (i - j)) * e * (o.hard ? 7000 : 2600); if (!o.hard) fp += Math.sign(dp || i - j) * e * 900; } });
      c.vp += fp * dt; c.vq += fq * dt; c.p += c.vp * dt; c.q = Math.max(-HALF + 52, Math.min(HALF - 52, c.q + c.vq * dt)); }); };
  for (let k = -180; k < 0; k++) step(k / 60 + dur, 1 / 60); // settle, as at the end of the loop
  for (let f = 0; f < F; f++) { frames.push(cars.map((c) => ({p: c.p, q: c.q, a: c.spin + Math.max(-.3, Math.min(.3, c.vq / 1500)) * (c.spin ? 0 : 1)}))); step(f / FPS, 1 / 60); step(f / FPS + 1 / 60, 1 / 60); }
  const L = dist[F], segs = Math.round(L / SEG), k = segs * SEG / L, out = {frames, dist: dist.map((d) => d * k), L: segs * SEG, segs, F, slow, three, scorched, boom, order: [top, ...three, ...rest]};
  cache.set(key, out); return out;
}

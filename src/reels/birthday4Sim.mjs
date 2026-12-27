// Birthday race 4: a steamroller flattens the seven cars nobody voted for, the most-voted car gets the rocket and smashes the steamroller but flies off the road, another car sneaks through and wins.
// T = the ten line starts, W = {hits: [7], rocket, smash, off, wins, pop, bump}. p = distance ahead of the pack's centre, q = across the road. The last frame runs into the first.
import {FPS, N, HALF, V, SEG, rng, cl, sm, mix, seg} from './birthdaySim.mjs';
export const BUMP = [8, 26, 12, 24, 30, 13, 4, 21], ROW = (i) => (2.6 - i) * 186;
const cache = new Map();
export function simulate({T, W, dur, votes, top, win, zeros, tied, seed = 21}) {
  const key = JSON.stringify([T, W, dur, votes, seed]); if (cache.has(key)) return cache.get(key);
  const r = rng(seed), slot = (s) => { const row = Math.floor(s / 5), c = s % 5; return {p: (2.6 - row) * 186 - (c % 2 ? 78 : 0), q: (c - 2) * 144}; };
  const rest = [...Array(N)].map((_, i) => i + 1).filter((n) => n !== top && !zeros.includes(n) && !tied.includes(n)).sort((a, b) => (b === win) - (a === win) || votes[b] - votes[a] || a - b);
  const fin = {[top]: {p: 850, q: 0}}; tied.forEach((n, i) => fin[n] = {p: 640 - (i % 2 ? 50 : 0), q: (i - 2) * 140}); rest.forEach((n, i) => fin[n] = i ? slot(i + 4 + (i > 2) + (i > 5)) : {p: ROW(1), q: 0}); zeros.forEach((n, i) => fin[n] = {p: i < 4 ? -800 : -950, q: i < 4 ? (i - 1.5) * 175 : (i - 5) * 200});
  const free = [...Array(30).keys()].filter((s) => s % 5 !== 2); for (let i = free.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [free[i], free[j]] = [free[j], free[i]]; }
  const cars = [...Array(N)].map((_, i) => { const n = i + 1, z = zeros.indexOf(n), h0 = z >= 0 ? {p: ROW(z), q: 0} : slot(n === top ? free.splice(free.findIndex((s) => s === 11), 1)[0] : free.find((s) => s !== 11 && !free['u' + s] && (free['u' + s] = 1))); return {n, z, h0, h1: fin[n], p: h0.p, q: h0.q, vp: 0, vq: 0, f: [1 + Math.floor(r() * 4), 5 + Math.floor(r() * 6)].map((k) => k * 2 * Math.PI / dur * 3), h: [r() * 7, r() * 7]}; });
  const F = Math.round(dur * FPS), frames = [], dist = [0], slow = (t) => 1 - .7 * sm(seg(t, W.smash - .06, W.smash + .06)) * (1 - sm(seg(t, W.smash + .5, W.smash + .85))) - .5 * sm(seg(t, W.wins - .25, W.wins - .05)) * (1 - sm(seg(t, W.wins + .5, W.wins + 1)));
  for (let f = 0; f < F; f++) dist.push(dist[f] + V * slow(f / FPS) / FPS);
  const H = W.hits, rate = 186 / (H[1] - H[0]), line = (t) => sm(seg(t, T[2] - .3, T[2] + 1.1)) * (1 - sm(seg(t, T[9] + .7, dur - .6)));
  const roller = (t) => t < T[1] + 1 ? ROW(0) - (t - H[0]) * rate : t < W.smash + .05 && t > T[5] - .1 ? mix(2250, 1010, sm(seg(t, T[5] - .1, W.smash - .35)) * .72 + .28 * seg(t, W.smash - .35, W.smash)) : t > dur - .9 ? ROW(0) + H[0] * rate + (dur - t) * rate * 1.6 : null; // comes at the pack, down its middle
  const special = (c, t) => { const {n, h0, h1, z} = c;
    if (z >= 0) { const b = H[z]; if (t < b) return [h0.p, 16 * Math.sin(t * 24 + z) * seg(b - t, 0, .25), .12 * Math.sin(t * 34 + z), 1]; const u = t - b, back = mix(h1.p, h0.p, sm(seg(t, W.pop - 1.1, W.pop))); if (t < T[2] - .3) return [h0.p - 190 * (1 - Math.exp(-1.3 * u)), 70 * Math.sin(u * 2.2 + z) * Math.min(1, u * 2), .35 * Math.sin(u * 3 + z), 1]; const k = sm(seg(t, T[2] - .3, T[2] + .9)), w = 1 - sm(seg(t, W.pop - 1, W.pop)); return [mix(h0.p - 190, back, k), mix(70 * Math.sin(u * 2.2 + z), h1.q * w, k) + 26 * Math.sin(u * 2.7 + z) * w * k, .3 * Math.sin(u * 2.7 + z) * w, 1]; }
    if (n === top) { if (t < W.rocket) return [h0.p, h0.q, 0]; const u = t - W.rocket; if (t < W.off) return [mix(h0.p, h1.p, 1 - Math.exp(-2.8 * u)) + 240 * sm(seg(t, W.smash - .12, W.smash + .3)), mix(h0.q, 0, sm(seg(u, .4, 1.4))) + 30 * Math.sin(u * 8) * Math.exp(-u) + (t > W.smash ? 60 * Math.sin((t - W.smash) * 13) : 0), .1 * Math.sin(u * 9) * Math.exp(-u * 1.4) + (t > W.smash ? .5 * Math.sin((t - W.smash) * 13) : 0), 1];
      const e = t - W.off; if (e < 2.4) return [h1.p + 240 + 260 * e - 900 * e * e, 30 + 900 * e, 13 * e, 2]; if (t < T[9] + .5) return [-2600, h0.q, 0, 2]; return [mix(-1700, h0.p, sm(seg(t, T[9] + .5, dur - .9))), h0.q, 0, 1]; }
    if (n === win && t > W.off - .1 && t < T[9] + .6) { const k = sm(seg(t, W.off - .1, W.wins)); return [mix(h1.p, 900, k), h1.q + 110 * Math.sin(k * 9.4) * (1 - k), 0]; }
    const b = BUMP.indexOf(n); if (b >= 0) { const q = W.bump + b * .2; if (t > q && t < q + 1.1) return [c.p + 60, c.q, 0]; }
    return null; };
  const step = (t, dt) => { const go = cars.map((c) => special(c, t)), k = line(t), R = roller(t);
    cars.forEach((c, i) => { const s = go[i];
      if (s?.[3]) { const p0 = c.p, q0 = c.q; c.p = s[0]; c.q = s[3] === 2 ? s[1] : Math.max(-HALF + 52, Math.min(HALF - 52, s[1])); c.vp = Math.max(-900, Math.min(900, (c.p - p0) / dt)); c.vq = Math.max(-900, Math.min(900, (c.q - q0) / dt)); c.spin = s[2]; c.hard = 1; return; }
      c.hard = 0; c.spin = 0; const tp = (s?.[0] ?? mix(c.h0.p, c.h1.p, k)) + 26 * Math.sin(c.f[0] * t + c.h[0]), tq = (s?.[1] ?? mix(c.h0.q, c.h1.q, k)) + 13 * Math.sin(c.f[1] * t + c.h[1]); let fp = 24 * (tp - c.p) - 8 * c.vp, fq = 26 * (tq - c.q) - 8 * c.vq;
      if (R !== null && Math.abs(c.p - R) < 330 && Math.abs(c.q) < 200) fq += Math.sign(c.q || i - 15) * 2600 * (1 - Math.abs(c.p - R) / 330); // everyone dives out of its way
      cars.forEach((o, j) => { if (o === c || (o.z >= 0 && t > H[o.z] && t < W.pop) || Math.abs(o.q) > HALF) return; const dp = c.p - o.p, dq = c.q - o.q, L = o.hard ? 230 : 172, Q = o.hard ? 128 : 108; // pancakes push nobody
        if (Math.abs(dp) < L && Math.abs(dq) < Q) { const e = (1 - Math.abs(dp) / L) * (1 - Math.abs(dq) / Q); fq += Math.sign(dq || i - j) * e * (o.hard ? 6000 : 2600); if (!o.hard) fp += Math.sign(dp || i - j) * e * 900; } });
      c.vp += fp * dt; c.vq += fq * dt; c.p += c.vp * dt; c.q = Math.max(-HALF + 52, Math.min(HALF - 52, c.q + c.vq * dt)); }); };
  for (let k = -180; k < 0; k++) step(k / 60 + dur, 1 / 60); // settle, as at the end of the loop
  for (let f = 0; f < F; f++) { frames.push(cars.map((c) => ({p: c.p, q: c.q, a: c.hard ? c.spin : Math.max(-.3, Math.min(.3, c.vq / 1500))}))); step(f / FPS, 1 / 60); step(f / FPS + 1 / 60, 1 / 60); }
  const L = dist[F], segs = Math.round(L / SEG), k = segs * SEG / L, out = {frames, dist: dist.map((d) => d * k), L: segs * SEG, segs, F, slow, roller, order: [top, ...tied, ...rest]};
  cache.set(key, out); return out;
}

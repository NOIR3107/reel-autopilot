// Birthday race with real votes, third story: the car with no votes is flattened, last race's loser takes the rocket, a FOLLOWERS ONLY gate drops on the road.
// T = the ten line starts, W = {rocket, land, wins, pop, bump}. p = distance ahead of the pack's centre, q = across the road. The last frame runs into the first.
import {FPS, N, HALF, V, SEG, BLOW, rng, cl, sm, mix, seg} from './birthdaySim.mjs';
export const BUMP = [6, 26, 17, 25, 27, 13, 4, 22];
const cache = new Map();
export function simulate({T, W, dur, votes, top, zero, second, seed = 11}) {
  const key = JSON.stringify([T, W, dur, votes, seed]); if (cache.has(key)) return cache.get(key);
  const r = rng(seed), slot = (s) => { const row = Math.floor(s / 5), c = s % 5; return {p: (2.6 - row) * 186 - (c % 2 ? 78 : 0), q: (c - 2) * 134}; };
  const rank = [...Array(N)].map((_, i) => i + 1).filter((n) => ![top, zero, second].includes(n)).sort((a, b) => votes[b] - votes[a] || a - b), three = rank.slice(0, 3), rest = rank.slice(3);
  const fin = {[top]: {p: 830, q: -75}, [zero]: {p: -930, q: 0}, [second]: {p: 715, q: 110}}; three.forEach((n, i) => fin[n] = {p: 530 - (i === 1 ? 0 : 46), q: (i - 1) * 205}); rest.forEach((n, i) => fin[n] = {...slot(i + 5 + (i + 5 >= 12)), s: i + 5 + (i + 5 >= 12)});
  const free = [...Array(31).keys()].filter((s) => s !== 7 && s !== 12); for (let i = free.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [free[i], free[j]] = [free[j], free[i]]; }
  const cars = [...Array(N)].map((_, i) => { const n = i + 1, h0 = slot(n === zero ? 7 : n === top ? 12 : free.pop()); return {n, h0, h1: fin[n], s0: h0.p < slot(17).p + 1 && h0.p > slot(17).p - 1 && h0.q === 0, p: h0.p, q: h0.q, vp: 0, vq: 0, f: [1 + Math.floor(r() * 4), 5 + Math.floor(r() * 6)].map((k) => k * 2 * Math.PI / dur * 3), h: [r() * 7, r() * 7]}; });
  const F = Math.round(dur * FPS), frames = [], dist = [0], slow = (t) => 1 - .74 * sm(seg(t, T[6] - .15, T[6] + .3)) * (1 - sm(seg(t, T[8] - .75, T[8] - .25)));
  for (let f = 0; f < F; f++) dist.push(dist[f] + V * slow(f / FPS) / FPS);
  const at = (t) => { const f = Math.max(0, Math.min(F, t * FPS)), i = Math.floor(f); return mix(dist[i], dist[Math.min(F, i + 1)], f - i); }, gate = at(T[7] + .55) + 830, reach = (p) => { let t = T[6]; while (t < dur && at(t) + p < gate - 150) t += 1 / 60; return t; };
  // two cars without a follow meet the glove
  const no = rest.filter((n) => [6, 13].includes(fin[n].s)).map((n) => ({n, t: reach(fin[n].p)})), near = rest.filter((n) => [6, 7, 8].includes(fin[n].s)), line = (t) => sm(seg(t, T[2] - .3, T[2] + 1.1)) * (1 - sm(seg(t, T[9] + .7, dur - .6)));
  const over = cars.find((c) => c.s0).n, flatAt = (t) => { const u = t - BLOW; return [298 - 330 * (1 - Math.exp(-1.1 * u)), 60 * Math.sin(u * 2.6)]; }; // the car right behind drives over the pancake
  const special = (c, t) => { const {n, h0, h1} = c;
    if (n === over && t > W.over - .45 && t < W.over + .55) { const u = t - W.over, z = flatAt(t); return [z[0] + (u < 0 ? 520 : 760) * u, z[1], 0, 1]; }
    if (n === zero) { if (t < BLOW) return [h0.p, 18 * Math.sin(t * 24) * seg(BLOW - t, 0, .3), .12 * Math.sin(t * 34), 1]; const u = t - BLOW; if (t < T[2]) return [h0.p - 330 * (1 - Math.exp(-1.1 * u)), 60 * Math.sin(u * 2.6), .35 * Math.sin(u * 3.1), 1]; if (t < W.pop - 1) return [mix(h0.p - 300, h1.p, sm(seg(t, T[2], T[2] + 1.2))), 90 * Math.sin(u * 2.1), .3 * Math.sin(u * 2.7), 1]; return [mix(h1.p, h0.p, sm(seg(t, W.pop - 1, W.pop + .15))), 90 * Math.sin((t - BLOW) * 2.1) * (1 - seg(t, W.pop - 1, W.pop)), 0, 1]; }
    if (n === top) { if (t < W.rocket) return [h0.p + (t > T[3] ? 14 * Math.sin(t * 22) : 0), h0.q, 0]; const u = t - W.rocket; if (t < T[9] + .5) return [mix(h0.p, h1.p, 1 - Math.exp(-2.8 * u)), mix(h0.q, h1.q, sm(seg(u, .5, 1.5))) + 30 * Math.sin(u * 8) * Math.exp(-u), .1 * Math.sin(u * 9) * Math.exp(-u * 1.4), 1]; return null; }
    if (near.includes(n) && t >= W.rocket && t < W.rocket + 1.4) { const k = 1 - (1 - seg(t, W.rocket, W.rocket + 1.4)) ** 3, d = Math.sign(h1.q) || 1; return [h1.p - 110 * Math.sin(k * Math.PI), h1.q + d * 120 * Math.sin(k * Math.PI), d * Math.PI * 4 * k, 1]; }
    const x = no.find((q) => q.n === n); if (x && t >= x.t && t < T[8] + .6) { const u = t - x.t, k = 1 - Math.exp(-2.6 * u); return [h1.p - 640 * k, h1.q + Math.sign(h1.q) * 60 * k, Math.sign(h1.q) * Math.PI * 5 * k, 1]; }
    const b = BUMP.indexOf(n); if (b >= 0) { const q = W.bump + b * .2; if (t > q && t < q + 1.1) return [c.p + 60, c.q, 0]; }
    return null; };
  const step = (t, dt) => { const go = cars.map((c) => special(c, t)), k = line(t);
    cars.forEach((c, i) => { const s = go[i];
      if (s?.[3]) { const p0 = c.p, q0 = c.q; c.p = s[0]; c.q = Math.max(-HALF + 52, Math.min(HALF - 52, s[1])); c.vp = Math.max(-900, Math.min(900, (c.p - p0) / dt)); c.vq = Math.max(-900, Math.min(900, (c.q - q0) / dt)); c.spin = s[2]; c.hard = 1; return; }
      c.hard = 0; c.spin = 0; const tp = (s?.[0] ?? mix(c.h0.p, c.h1.p, k)) + 30 * Math.sin(c.f[0] * t + c.h[0]), tq = (s?.[1] ?? mix(c.h0.q, c.h1.q, k)) + 15 * Math.sin(c.f[1] * t + c.h[1]); let fp = 24 * (tp - c.p) - 8 * c.vp, fq = 26 * (tq - c.q) - 8 * c.vq;
      cars.forEach((o, j) => { if (o === c || (o.n === zero && (t > T[2] || (i === over - 1 && Math.abs(t - W.over) < .6)) && t > BLOW && t < W.pop)) return; const dp = c.p - o.p, dq = c.q - o.q, L = o.hard ? 250 : 172, Q = o.hard ? 140 : 108; // the pancake pushes nobody
        if (Math.abs(dp) < L && Math.abs(dq) < Q) { const e = (1 - Math.abs(dp) / L) * (1 - Math.abs(dq) / Q); fq += Math.sign(dq || i - j) * e * (o.hard ? 7000 : 2600); if (!o.hard) fp += Math.sign(dp || i - j) * e * 900; } });
      c.vp += fp * dt; c.vq += fq * dt; c.p += c.vp * dt; c.q = Math.max(-HALF + 52, Math.min(HALF - 52, c.q + c.vq * dt)); }); };
  for (let k = -180; k < 0; k++) step(k / 60 + dur, 1 / 60); // settle, as at the end of the loop
  for (let f = 0; f < F; f++) { frames.push(cars.map((c) => ({p: c.p, q: c.q, a: c.hard ? c.spin : Math.max(-.3, Math.min(.3, c.vq / 1500))}))); step(f / FPS, 1 / 60); step(f / FPS + 1 / 60, 1 / 60); }
  const L = dist[F], segs = Math.round(L / SEG), k = segs * SEG / L, out = {frames, dist: dist.map((d) => d * k), L: segs * SEG, segs, F, slow, three, no, over, gate: gate * k, order: [top, second, ...three, ...rest], pass: [top, second, ...three].map((n) => ({n, t: reach(fin[n].p - 150)}))};
  cache.set(key, out); return out;
}

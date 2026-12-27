// Letter race 2: the monster's tongue yanks in the four letters with the fewest votes, hunts the next three, then the most-voted letter grows giant, turns round and hits it in the teeth; it spits everyone out.
// T = the eleven line starts, W = {hits: [4], giant, hit, spat, follow, bump}. p = distance ahead of the pack's centre, q = across the road. The last frame runs into the first.
import {FPS, HALF, V, SEG, rng, cl, sm, mix, seg} from './birthdaySim.mjs';
export const BIG = 2.9, WHO = [...'KSEJRDL'];
const cache = new Map(), keys = (list, t) => { let i = 0; while (i < list.length - 1 && t >= list[i + 1][0]) i++; const a = list[i], b = list[i + 1]; return b ? mix(a[1], b[1], sm(seg(t, a[0], b[0]))) : a[1]; };
const L4 = [...'ABCDEFGHIJKLMNOPQRSTUVWXYZ'];
export function simulate({T, W, dur, votes, eaten, next, top, seed = 9}) {
  const key = JSON.stringify([T, W, dur, votes, seed]); if (cache.has(key)) return cache.get(key);
  const r = rng(seed), rank = L4.filter((l) => l !== top && !eaten.includes(l) && !next.includes(l)).sort((a, b) => votes[b] - votes[a] || (a < b ? -1 : 1)), H = W.hits;
  const h1 = {[top]: {p: 800, q: 0}}; rank.forEach((l, i) => h1[l] = {p: 560 - Math.floor(i / 4) * 186 - (i % 2 ? 60 : 0), q: (i % 4 - 1.5) * 172}); next.forEach((l, i) => h1[l] = {p: -420, q: (i - 1) * 200}); eaten.forEach((l, i) => h1[l] = {p: -640, q: (i - 1.5) * 178});
  const slot = (s) => { const c = s % 5; return {p: (2.6 - Math.floor(s / 5)) * 186 - (c % 2 ? 78 : 0), q: (c - 2) * 134}; }, fix = {[eaten[1]]: 21, [eaten[2]]: 23, [eaten[3]]: 22, [top]: 7}, free = [...Array(25).keys()].filter((s) => !Object.values(fix).includes(s)); for (let i = free.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [free[i], free[j]] = [free[j], free[i]]; }
  const cars = L4.map((l) => { const h0 = l === eaten[0] ? {p: -500, q: 0} : slot(fix[l] ?? free.pop()); return {l, e: eaten.indexOf(l), h0, h1: h1[l], p: h0.p, q: h0.q, vp: 0, vq: 0, k: 1, f: [1 + Math.floor(r() * 4), 5 + Math.floor(r() * 6)].map((k) => k * 2 * Math.PI / dur * 3), h: [r() * 7, r() * 7]}; });
  const F = Math.round(dur * FPS), frames = [], dist = [0], slow = (t) => 1 - .78 * sm(seg(t, W.hit - .05, W.hit + .05)) * (1 - sm(seg(t, W.hit + .55, W.hit + .95)));
  for (let f = 0; f < F; f++) dist.push(dist[f] + V * slow(f / FPS) / FPS);
  const snaps = []; for (let q = T[3] + .85; q < T[4] - .15; q += .52) snaps.push(q);
  const mp = [[0, -715], [H[3], -690], [T[1] + .4, -715], [T[2] - .3, -715], [T[2] + .5, -1330], [T[3] - .35, -1330], [T[3] + .35, -800], [T[4], -790], [T[5] - .2, -800], [W.hit - .5, -790], [W.hit, -700], [W.hit + .5, -1180], [T[7], -1130], [W.spat - .12, -1110], [W.spat, -1060], [T[8] - .1, -1080], [T[8] + 1.2, -1055], [T[9] - .3, -1045], [T[9] + .5, -1400], [dur - 1, -1400], [dur, -715]];
  const near = (t, q, w) => Math.max(0, 1 - Math.abs(t - q) / w), mq = (t) => 150 * Math.sin((t - T[3] - .4) * 3.02) * sm(seg(t, T[3] + .3, T[3] + .8)) * (1 - sm(seg(t, T[4], T[4] + .5)));
  const open = (t) => { let o = keys([[0, 1], [H[3] + .02, 1], [H[3] + .12, .05], [T[2], .05], [T[3] - .2, .2], [T[3] + .3, 1.1], [T[4], .9], [W.hit - .4, .8], [W.hit, 1.15], [W.hit + .08, .15], [W.spat - .35, .1], [W.spat, 1.2], [W.spat + .7, 1], [T[8], .3], [T[8] + .8, 1.15], [dur, 1]], t); for (const q of [...H, ...snaps]) o *= 1 - near(t, q + .02, .09); return o; };
  const monster = (t) => ({p: keys(mp, t) + [...H, ...snaps].reduce((a, q) => a + 60 * near(t, q, .13), 0), q: mq(t), open: open(t), chew: t > H[3] + .15 && t < T[2] ? Math.abs(Math.sin((t - H[3]) * 11)) : 0, k: 1 + .28 * sm(seg(t, T[8] + .2, T[8] + 1.1)) * (1 - sm(seg(t, T[9], T[9] + .8))),
    dizzy: t > W.hit && t < T[8] - .1, rage: Math.max(sm(seg(t, T[8], T[8] + .6)) * (1 - sm(seg(t, T[9] + .2, T[9] + .8))), .35), gaps: t > W.hit && t < T[9] + .7});
  const gone = (c, t) => c.e >= 0 && t >= H[c.e] && t < W.spat + c.e * .1;
  const size = (t) => { const u = t - W.giant; return u < 0 ? 1 : u < .9 ? 1 + (BIG - 1) * (1 - Math.exp(-9 * u) * Math.cos(u * 20)) : mix(BIG, 1, sm(seg(t, T[8] + .2, T[8] + .9))); };
  const back = (t) => sm(seg(t, T[10] + .5, dur - .7)), line = (t) => sm(seg(t, T[2] - .2, T[2] + 1.1)) * (1 - back(t));
  const special = (c, t) => { const {h0, l, e} = c, h = c.h1, m = monster(t);
    if (e >= 0) { const b = H[e]; if (t < b) { const u = cl((t - b + .16) / .16); return [mix(h0.p, m.p + 30, u * u), mix(h0.q, m.q, u * u) + 12 * Math.sin(t * 26 + e), .16 * Math.sin(t * 38 + e) + u * (e % 2 ? 1 : -1), 1]; } if (gone(c, t)) return [m.p, m.q, 0, 1];
      const q0 = W.spat + e * .1, u = seg(t, q0, q0 + .75), o = 1 - (1 - u) ** 2.2; if (u < 1) return [mix(monster(q0).p, h.p, o) + 60 * Math.sin(u * Math.PI), h.q * u, Math.PI * 4 * o * (e % 2 ? 1 : -1), 1]; }
    if (l === top) { const turn = T[5] - .05, run = W.hit - .62; if (t < W.giant || t > T[10] + .3) return null; if (t < turn) return [h.p, 0, .05 * Math.sin(t * 22), 1]; const a = Math.PI * sm(seg(t, turn, turn + .55)); if (t < W.hit) return [h.p + 130 * Math.sin(Math.PI * seg(t, turn, run)) + (-445 - h.p) * seg(t, run, W.hit) ** 1.5, 0, a + .1 * Math.sin((t - turn) * 9) * (t < run), 1];
      const u = t - W.hit; return [mix(-445 + 110 * (1 - Math.exp(-5 * u)), h.p, sm(seg(t, T[7] + .5, T[9]))), 0, Math.PI * (1 + sm(seg(t, T[7] + .1, T[7] + .8))), 1]; }
    const b = WHO.indexOf(l), q = W.bump + b * .2; return b >= 0 && t > q && t < q + 1 ? [c.p + 60, c.q, 0] : null; };
  const step = (t, dt) => { const go = cars.map((c) => special(c, t)), k = line(t), A = cars[L4.indexOf(top)], big = size(t);
    cars.forEach((c, i) => { const s = go[i]; c.k = c.l === top ? big : 1;
      if (s?.[3]) { const p0 = c.p, q0 = c.q; c.p = s[0]; c.q = Math.max(-HALF + 52, Math.min(HALF - 52, s[1])); c.vp = Math.max(-900, Math.min(900, (c.p - p0) / dt)); c.vq = Math.max(-900, Math.min(900, (c.q - q0) / dt)); c.spin = s[2]; c.hard = !gone(c, t); return; }
      c.hard = 0; c.spin = 0; const last = c.e === 0 && t > dur - 1.4, wide = big > 1.3 && Math.abs(c.p - A.p) < 460, scared = next.includes(c.l) && t > T[3] && t < W.hit, tq0 = mix(c.h0.q, c.h1.q, k); let tq = wide && c.l !== top ? Math.sign(tq0 || i - 12) * (Math.abs(tq0) > 170 ? 335 : 232) : tq0;
      const tp = (s?.[0] ?? mix(c.h0.p, c.h1.p, k)) + (last ? 6 : 26) * Math.sin(c.f[0] * t + c.h[0]); tq += (last ? 4 : 13) * Math.sin(c.f[1] * t + c.h[1]) + (scared ? 12 * Math.sin(t * 25 + i) : 0); let fp = 24 * (tp - c.p) - 8 * c.vp, fq = (wide ? 90 : 26) * (tq - c.q) - (wide ? 14 : 8) * c.vq;
      cars.forEach((o, j) => { if (o === c || gone(o, t) || o.k > 1.3) return; const dp = c.p - o.p, dq = c.q - o.q, P = 172, Q = 108; if (Math.abs(dp) < P && Math.abs(dq) < Q) { const e = (1 - Math.abs(dp) / P) * (1 - Math.abs(dq) / Q); fq += Math.sign(dq || i - j) * e * 2600; fp += Math.sign(dp || i - j) * e * (wide ? 2600 : 900); } });
      c.vp += fp * dt; c.vq += fq * dt; c.p += c.vp * dt; c.q = Math.max(-HALF + 52, Math.min(HALF - 52, c.q + c.vq * dt)); }); };
  for (let k = -180; k < 0; k++) step(k / 60 + dur, 1 / 60); // settle, as at the end of the loop
  for (let f = 0; f < F; f++) { const t = f / FPS; frames.push(cars.map((c) => ({l: c.l, p: c.p, q: c.q, k: c.k, gone: gone(c, t), a: c.hard ? c.spin : Math.max(-.3, Math.min(.3, c.vq / 1500))}))); step(t, 1 / 60); step(t + 1 / 60, 1 / 60); }
  const L = dist[F], segs = Math.round(L / SEG), k = segs * SEG / L, out = {frames, dist: dist.map((d) => d * k), L: segs * SEG, segs, F, slow, monster, snaps, order: [top, ...rank, ...next]};
  cache.set(key, out); return out;
}

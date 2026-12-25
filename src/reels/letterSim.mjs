// Letter race: 26 cars, one per first letter, and a monster that eats whoever is last. T = the ten line starts, W = moments inside lines.
// prey = [eaten at the start, gets away, eaten later]. p = distance ahead of the pack's centre, q = across the road. The last frame runs into the first.
import {FPS, HALF, V, SEG, BLOW, rng, cl, sm, mix, seg} from './birthdaySim.mjs';
export const LAST = -500, idx = (c) => c.charCodeAt(0) - 65;
const cache = new Map();
const keys = (list, t) => { let i = 0; while (i < list.length - 1 && t >= list[i + 1][0]) i++; const a = list[i], b = list[i + 1]; return b ? mix(a[1], b[1], sm(seg(t, a[0], b[0]))) : a[1]; };
export function simulate({T, W, dur, prey, seed = 4}) {
  const key = JSON.stringify([T, W, dur, prey, seed]); if (cache.has(key)) return cache.get(key);
  const [e0, run, e1] = [...prey].map(idx), r = rng(seed), free = [...Array(25).keys()]; for (let i = 24; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [free[i], free[j]] = [free[j], free[i]]; }
  const cars = [...Array(26)].map((_, i) => { const s = i === e0 ? -1 : free.pop(), row = Math.floor(s / 5), c = s % 5, home = i === e0 ? {p: LAST, q: 0} : {p: (2.6 - row) * 186 - (c % 2 ? 78 : 0), q: (c - 2) * 134};
    return {home, p: home.p, q: home.q, vp: 0, vq: 0, f: [1 + Math.floor(r() * 4), 5 + Math.floor(r() * 6)].map((k) => k * 2 * Math.PI / dur * 3), h: [r() * 7, r() * 7]}; });
  const F = Math.round(dur * FPS), frames = [], dist = [0], boost = T[5] + .02, slow = (t) => 1 - .7 * sm(seg(t, T[6] - .05, T[6] + .3)) * (1 - sm(seg(t, W.eat - .25, W.eat)));
  for (let f = 0; f < F; f++) dist.push(dist[f] + V * slow(f / FPS) / FPS);
  // the monster's mouth: place, side to side, how far open
  const snaps = []; for (let q = T[4] + .75; q < T[5] - .3; q += .62) snaps.push(q); snaps.push(boost + .16);
  const mp = [[0, LAST - 215], [BLOW, LAST + 10], [T[1], LAST - 130], [T[2] - .3, LAST - 110], [T[2] + .6, LAST - 620], [T[3] - .2, LAST - 560], [T[3] + .7, LAST - 330], [T[4], LAST - 330], [T[4] + .5, LAST - 270], [boost - .1, LAST - 235], [boost + .16, LAST + 30], [boost + 1, LAST - 380], [T[6], LAST - 420], [W.eat - .35, LAST - 330], [W.eat, LAST + 10], [T[8] + .4, LAST - 140], [T[8] + 1.5, LAST - 460], [W.burp - .75, LAST - 460], [W.burp - .1, LAST - 250], [W.burp, LAST - 240], [dur, LAST - 215]];
  const mq = (t) => 95 * Math.sin((t - T[4]) * 3.1) * sm(seg(t, T[4], T[4] + .4)) * (1 - sm(seg(t, boost, boost + .5))), shut = (t, q) => Math.max(0, 1 - Math.abs(t - q) / .13);
  const mouth = (t) => { let o = keys([[0, 1], [BLOW - .06, 1], [BLOW + .04, 0], [T[2], 0], [T[3] - .1, .1], [T[3] + .3, 1.05], [T[4], .8], [boost + .8, .7], [T[6], .3], [W.eat - .5, 1], [W.eat - .06, 1.1], [W.eat + .04, 0], [W.burp - .12, 0], [W.burp, 1], [W.burp + .5, .8], [dur, 1]], t); for (const q of snaps) o *= 1 - shut(t, q); return o; };
  const monster = (t) => ({p: keys(mp, t) + snaps.reduce((a, q) => a + 45 * shut(t, q), 0), q: mq(t - .12), open: mouth(t), chew: t > BLOW + .1 && t < T[2] ? Math.abs(Math.sin((t - BLOW) * 11)) : t > W.eat + .1 && t < T[8] ? Math.abs(Math.sin((t - W.eat) * 11)) : 0});
  const gone = (i, t) => (i === e0 && t >= BLOW + .06 && t < W.burp) || (i === e1 && t >= W.eat + .06 && t < W.burp + .3);
  const spit = (h, t, t0, len) => { const k = seg(t, t0, t0 + len), a = monster(t0).p; return [mix(a, h.p, 1 - (1 - k) ** 2.2), h.q * k, Math.PI * 4 * (1 - (1 - k) ** 2), 1]; };
  const special = (i, t) => { const h = cars[i].home;
    if (gone(i, t)) { const m = monster(t); return [m.p, m.q, 0, 1]; }
    if (i === e0) return t < BLOW + .06 ? [h.p, 26 * Math.sin(t * 26) * seg(BLOW - t, 0, BLOW), .16 * Math.sin(t * 40), 1] : t < W.burp + .7 ? spit(h, t, W.burp, .7) : [h.p, 14 * Math.sin((t - dur) * 26) * sm(seg(t, W.burp + .7, W.burp + 1)), 0];
    if (i === run) { if (t >= boost && t < boost + 1.5) { const k = seg(t, boost, boost + 1.5); return [mix(LAST, 640, k < .5 ? 2 * k * k : 1 - 2 * (1 - k) ** 2), 80 * Math.sin(k * Math.PI * 4) * (1 - k), 0, 1]; } if (t > T[2] + 1.2 && t < boost) return [LAST, mq(t), 0]; if (t >= boost && t < T[8]) return [640, 0, 0]; }
    if (i === e1) { if (t > T[5] + .7 && t < W.eat + .06) return [LAST, 0, t > W.eat - .5 ? .14 * Math.sin(t * 38) : 0]; if (t >= W.burp + .3 && t < W.burp + 1.3) return spit(h, t, W.burp + .3, 1); }
    const b = W.bump.findIndex((q, k) => W.who[k] === i && t > q && t < q + 1.1); return b >= 0 ? [h.p + 190, h.q, 0] : null; };
  const step = (t, dt) => { const go = cars.map((_, i) => special(i, t));
    cars.forEach((c, i) => { const s = go[i];
      if (s?.[3]) { const p0 = c.p, q0 = c.q; c.p = s[0]; c.q = Math.max(-HALF + 52, Math.min(HALF - 52, s[1])); c.vp = Math.max(-900, Math.min(900, (c.p - p0) / dt)); c.vq = Math.max(-900, Math.min(900, (c.q - q0) / dt)); c.spin = s[2]; c.hard = !gone(i, t); return; }
      c.hard = false; c.spin = s?.[2] ?? 0; const alone = s && s[0] <= LAST + 1, tp = (s?.[0] ?? c.home.p) + (alone ? 8 : 30) * Math.sin(c.f[0] * t + c.h[0]), tq = (s?.[1] ?? c.home.q) + (alone ? 4 : 15) * Math.sin(c.f[1] * t + c.h[1]); let fp = 24 * (tp - c.p) - 8 * c.vp, fq = 26 * (tq - c.q) - 8 * c.vq;
      cars.forEach((o, j) => { if (o === c || gone(j, t)) return; const dp = c.p - o.p, dq = c.q - o.q, L = o.hard ? 250 : 172, Q = o.hard ? 140 : 108;
        if (Math.abs(dp) < L && Math.abs(dq) < Q) { const e = (1 - Math.abs(dp) / L) * (1 - Math.abs(dq) / Q); fq += Math.sign(dq || i - j) * e * (o.hard ? 7000 : 2600); if (!o.hard) fp += Math.sign(dp || i - j) * e * 900; } });
      c.vp += fp * dt; c.vq += fq * dt; c.p += c.vp * dt; c.q = Math.max(-HALF + 52, Math.min(HALF - 52, c.q + c.vq * dt)); }); };
  for (let k = -180; k < 0; k++) step(k / 60 + dur, 1 / 60); // settle, as at the end of the loop
  for (let f = 0; f < F; f++) { const t = f / FPS; frames.push(cars.map((c, i) => ({p: c.p, q: c.q, gone: gone(i, t), a: c.spin + (c.hard ? 0 : Math.max(-.3, Math.min(.3, c.vq / 1500)))}))); step(t, 1 / 60); step(t + 1 / 60, 1 / 60); }
  const L = dist[F], segs = Math.round(L / SEG), k = segs * SEG / L, out = {frames, dist: dist.map((d) => d * k), L: segs * SEG, segs, F, slow, monster, snaps, boost, e0, run, e1};
  cache.set(key, out); return out;
}

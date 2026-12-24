// Birthday race: 31 cars, one per date of the month. Everything is timed from the narration's line starts (cues T[0..9]).
// p = distance ahead of the pack's centre, q = distance from the middle of the road. Pure and seeded; the last frame runs into the first.
export const FPS = 30, N = 31, HALF = 372, V = 1500, SEG = 40;
export const rng = (s) => () => ((s = (s * 1664525 + 1013904223) >>> 0) / 2 ** 32);
export const cl = (x) => Math.max(0, Math.min(1, x)), sm = (x) => { x = cl(x); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a + (b - a) * k;
export const seg = (t, a, b) => cl((t - a) / (b - a));
export const BLOW = 0.36, BUMPS = [7, 14, 25, 3, 30, 11, 1, 16];
const fixed = {18: 7, 9: 6, 22: 8, 27: 11, 4: 30}; // slot numbers: row * 5 + column, 30 = alone at the back
const cache = new Map();
export function simulate(T, dur, seed = 5) {
  const key = JSON.stringify([T, dur, seed]); if (cache.has(key)) return cache.get(key);
  const r = rng(seed), free = [...Array(31).keys()].filter((s) => !Object.values(fixed).includes(s));
  for (let i = free.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [free[i], free[j]] = [free[j], free[i]]; }
  const cars = [...Array(N)].map((_, i) => { const n = i + 1, s = fixed[n] ?? free.pop(), row = Math.floor(s / 5), c = s === 30 ? 2 : s % 5;
    const home = {p: (2.6 - row) * 186 - (c % 2 ? 78 : 0), q: (c - 2) * 134};
    return {n, home, p: home.p, q: home.q, vp: 0, vq: 0, a: 0, f: [1 + Math.floor(r() * 4), 5 + Math.floor(r() * 6)].map((k) => k * 2 * Math.PI / dur * 3), h: [r() * 7, r() * 7]}; });
  const F = Math.round(dur * FPS), frames = [], dist = [0], by = (n) => cars[n - 1];
  const slow = (t) => 1 - .78 * sm(seg(t, T[6] - .1, T[6] + .35)) * (1 - sm(seg(t, T[7] - .1, T[7] + .25)));
  for (let f = 0; f < F; f++) dist.push(dist[f] + V * slow(f / FPS) / FPS);
  const oilAt = T[4] + .15;
  const special = (n, t) => { // [p, q, spin, hard] or null
    const h = by(n).home;
    if (n === 18) {
      if (t >= BLOW && t < T[8]) { const u = t - BLOW, back = V * (u - (1 - Math.exp(-1.5 * u)) / 1.5); return [h.p - back, h.q + 60 * sm(u / 1.2), 6.9 * (1 - Math.exp(-2.2 * u)) , 1]; }
      if (t >= T[8] && t < T[8] + 1.7) { const k = seg(t, T[8], T[8] + 1.7); return [mix(-1500, h.p, 1 - (1 - k) ** 2.2), h.q + 40 * Math.sin(k * 9) * (1 - k), 0, 1]; }
    }
    if (n === 9 && t > T[3] - .5 && t < T[7]) return [830, -70, 0];
    if (n === 22 && t > T[3] - .5 && t < T[7]) return [640, 80 + 50 * Math.sin(t * 3), 0];
    if (n === 27 && t > oilAt && t < T[7] - .4) { const u = t - oilAt; return [h.p - 760 * sm(u / 1.9) + 500 * sm(seg(t, T[5] + 1, T[7] - .4)), h.q - 170 * sm(u / .9) * (1 - sm(seg(t, T[5], T[5] + 1.5))), Math.PI * 6 * (1 - (1 - cl(u / 1.9)) ** 2.4), 1]; }
    if (n === 4 && t > T[4] && t < T[5] + .25) return [-1080, 0, 0];
    if (n === 4 && t >= T[5] + .25 && t < T[7]) { const k = seg(t, T[5] + .25, T[5] + 2.7); return [mix(-1080, 560, k < .5 ? 2 * k * k : 1 - 2 * (1 - k) ** 2), 66 * Math.sin(k * Math.PI * 5) * (1 - k), 0, 1]; }
    const b = BUMPS.indexOf(n); if (b >= 0) { const at = T[7] + 1 + b * .36; if (t > at && t < at + 1.5) return [h.p + 210, h.q, 0]; }
    return null;
  };
  const step = (t, dt) => {
    const go = cars.map((c) => special(c.n, t));
    cars.forEach((c, i) => { const s = go[i];
      if (s?.[3]) { const p0 = c.p, q0 = c.q; c.p = s[0]; c.q = s[1]; c.vp = Math.max(-900, Math.min(900, (c.p - p0) / dt)); c.vq = (c.q - q0) / dt; c.spin = s[2]; c.hard = 1; return; }
      c.hard = 0; c.spin = 0;
      const tp = (s?.[0] ?? c.home.p) + 34 * Math.sin(c.f[0] * t + c.h[0]), tq = (s?.[1] ?? c.home.q) + 17 * Math.sin(c.f[1] * t + c.h[1]);
      let fp = 24 * (tp - c.p) - 8 * c.vp, fq = 26 * (tq - c.q) - 8 * c.vq;
      cars.forEach((o, j) => { if (o === c) return; const dp = c.p - o.p, dq = c.q - o.q, L = o.hard ? 300 : 172, Q = o.hard ? 150 : 108;
        if (Math.abs(dp) < L && Math.abs(dq) < Q) { const e = (1 - Math.abs(dp) / L) * (1 - Math.abs(dq) / Q); fq += (dq || (i - j)) / Math.abs(dq || (i - j)) * e * (o.hard ? 9000 : 2600); if (!o.hard) fp += Math.sign(dp || i - j) * e * 900; } });
      c.vp += fp * dt; c.vq += fq * dt; c.p += c.vp * dt; c.q = Math.max(-HALF + 52, Math.min(HALF - 52, c.q + c.vq * dt)); });
  };
  for (let k = -180; k < 0; k++) step(k / 60 + dur, 1 / 60); // settle, as at the end of the loop
  for (let f = 0; f < F; f++) { frames.push(cars.map((c) => ({p: c.p, q: c.q, a: c.spin + Math.max(-.3, Math.min(.3, c.vq / 1500)) * (c.spin ? 0 : 1)}))); step(f / FPS, 1 / 60); step(f / FPS + 1 / 60, 1 / 60); }
  const L = dist[F], segs = Math.round(L / SEG), k = segs * SEG / L; // stretch a hair so the scenery repeats exactly
  const out = {frames, dist: dist.map((d) => d * k), L: segs * SEG, segs, F, oilAt, slow}; cache.set(key, out); return out;
}

// Pure simulation for Factorial.jsx (importable from node for the sound tool).
// Two shafts with 6 floors each. Every ball does 1 damage per bounce. When a floor breaks, the balls fall through and
// MULTIPLY: left ×10 (2 → 20 → 200 ...), right CUBED (2 → 8 → 512 → 134,217,728 ...). Both start with 2 balls.
// Big ball counts are drawn with up to VIS balls, each standing for count/VIS real balls (its hits count that many).
export const DROP = 3.6, FLOORS = 6, TOP = 470, GAP = 240, SLAB = 56, R = 11, VIS = 110;
export const X0 = 50, X1 = 490; // chamber walls inside each half
const G = 3000, V0 = 1060, K = Number(globalThis.FACT_K ?? 3);
export const HP = Array.from({length: FLOORS}, (_, L) => Math.round(K * 10 ** (L + 1)));
export const SIDES = [
  {name: '×10', rule: '×10 BALLS EVERY FLOOR', color: '#27e1ff', next: (c) => c * 10},
  {name: 'x³', rule: 'BALLS CUBED EVERY FLOOR', color: '#ff3d9a', next: (c) => c ** 3},
];
export const floorY = (L) => TOP + L * GAP; // top surface of floor L

const rnd = (s) => () => ((s = (s * 1664525 + 1013904223) >>> 0) / 2 ** 32);

const simulate = (side, si, maxT) => {
  const r = rnd(7 + si * 101), hp = [...HP], frames = [], events = [];
  let level = 0, count = 2, done = -1;
  let balls = [{x: 220, y: TOP - 120, vx: 140, vy: 0}, {x: 320, y: TOP - 160, vx: -120, vy: 0}];
  const dt = 1 / 240;
  for (let i = 0; i * dt < maxT; i++) {
    const t = i * dt;
    if (t >= DROP) {
      const w = count / balls.length;
      for (const b of balls) {
        b.vy += G * dt; b.x += b.vx * dt; b.y += b.vy * dt;
        if (b.x < X0 + R) { b.x = X0 + R; b.vx = Math.abs(b.vx); }
        if (b.x > X1 - R) { b.x = X1 - R; b.vx = -Math.abs(b.vx); }
        const fy = floorY(level);
        if (level < FLOORS && b.y + R >= fy && b.vy > 0) {
          b.y = fy - R; b.vy = -V0 * (0.85 + r() * 0.3);
          if (hp[level] > 0) { hp[level] = Math.max(0, hp[level] - w); events.push({t, type: 'hit', side: si}); }
        }
      }
      if (level < FLOORS && hp[level] <= 0) {
        events.push({t, type: 'break', level, side: si});
        level++;
        if (level < FLOORS) { count = side.next(count); events.push({t: t + 0.25, type: 'multiply', count, side: si}); }
        // every ball splits; keep at most VIS drawn balls
        const want = Math.min(VIS, count), next = [];
        for (let k = 0; k < want; k++) {
          const p = balls[k % balls.length];
          next.push({x: Math.min(X1 - R, Math.max(X0 + R, p.x + (r() - 0.5) * 40)), y: p.y, vx: (r() - 0.5) * 520, vy: Math.max(p.vy, 0) + r() * 200});
        }
        balls = next;
        if (level === FLOORS && done < 0) { done = t; events.push({t, type: 'win', side: si}); }
      }
    }
    if (i % 8 === 0) frames.push({level, count, hp: hp.map((h) => Math.ceil(h)), balls: balls.map((b) => [Math.round(b.x), Math.round(b.y)])});
  }
  return {frames, events, done};
};

// run long enough for the faster side to finish, then show the end card
const probe = SIDES.map((s, i) => simulate(s, i, 120));
const firstDone = Math.min(...probe.map((p) => (p.done < 0 ? 1e9 : p.done)));
export const END = firstDone;
export const factorialSeconds = () => firstDone + 5.5;
export const SIM = probe.map((p) => ({...p, frames: p.frames.slice(0, Math.ceil(factorialSeconds() * 30) + 2), events: p.events.filter((e) => e.t < factorialSeconds())}));

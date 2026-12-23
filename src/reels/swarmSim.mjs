// "Who wins?" swarm battle: three teams in a rock-paper-scissors loop (team i beats team (i+1) % 3).
// Every unit chases the nearest unit it beats and runs from the nearest unit that beats it; a catch converts
// the caught unit to the catcher's team. Pure and deterministic per seed, so the reel re-runs it frame by frame.
export const FPS = 30, W = 900, H = 1060, PER = 60, CATCH = 20, LEAD = 22;
// the arena closes in from 8 s to 32 s (to 40% of its size), forcing contact so stalemates end
export const wall = (f) => { const k = Math.min(1, Math.max(0, (f / FPS - 8) / 24)); const m = k * k * (3 - 2 * k) * 0.3; return [W * m, H * m, W * (1 - m), H * (1 - m)]; };

export function simulate(seed, maxSec = 60) {
  let s = seed >>> 0; const rnd = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  const n = PER * 3, x = new Float32Array(n), y = new Float32Array(n), vx = new Float32Array(n), vy = new Float32Array(n), team = new Uint8Array(n);
  // close together: the first clash has to land inside the first second (hook test)
  const homes = [[W * 0.5, H * 0.3], [W * 0.27, H * 0.65], [W * 0.73, H * 0.65]];
  for (let i = 0; i < n; i++) {
    const tm = i % 3, a = rnd() * Math.PI * 2, r = Math.sqrt(rnd()) * 150;
    team[i] = tm; x[i] = homes[tm][0] + Math.cos(a) * r; y[i] = homes[tm][1] + Math.sin(a) * r * 0.8;
  }
  const speed = [2.6 + rnd() * 0.3, 2.6 + rnd() * 0.3, 2.6 + rnd() * 0.3]; // tiny per-team speed edge, so games don't stall
  const frames = [], events = [];
  let end = -1, f0 = -1; // the reel starts LEAD frames before the first catch (hook test: the clash must come at once)
  for (let f = 0; f < maxSec * FPS; f++) {
    frames.push({x: x.slice(), y: y.slice(), team: team.slice()});
    const counts = [0, 0, 0]; for (let i = 0; i < n; i++) counts[team[i]]++;
    if (counts.filter((c) => c > 0).length === 1) { end = f - f0; break; }
    for (let i = 0; i < n; i++) {
      const me = team[i], prey = (me + 1) % 3, hunter = (me + 2) % 3;
      let bp = -1, dp = 1e9, bh = -1, dh = 1e9, sx = 0, sy = 0;
      for (let j = 0; j < n; j++) {
        if (j === i) continue;
        const dx = x[j] - x[i], dy = y[j] - y[i], d = dx * dx + dy * dy;
        if (team[j] === prey && d < dp) { dp = d; bp = j; } else if (team[j] === hunter && d < dh) { dh = d; bh = j; }
        else if (team[j] === me && d < 1300) { sx -= dx / (d + 1); sy -= dy / (d + 1); } // keep a little space between teammates
      }
      let ax = sx * 22, ay = sy * 22;
      if (bp >= 0) { const d = Math.sqrt(dp) + 1e-3; ax += (x[bp] - x[i]) / d; ay += (y[bp] - y[i]) / d; }
      if (bh >= 0 && dh < 230 * 230) { const d = Math.sqrt(dh) + 1e-3, k = 1.25 * (1 - d / 230); ax -= (x[bh] - x[i]) / d * k * 1.6; ay -= (y[bh] - y[i]) / d * k * 1.6; }
      ax += (rnd() - 0.5) * 0.6; ay += (rnd() - 0.5) * 0.6;
      vx[i] = vx[i] * 0.86 + ax * 0.5; vy[i] = vy[i] * 0.86 + ay * 0.5;
      const v = Math.hypot(vx[i], vy[i]), mx = speed[me];
      if (v > mx) { vx[i] *= mx / v; vy[i] *= mx / v; }
    }
    const [x0, y0, x1, y1] = wall(f0 < 0 ? 0 : f - f0);
    for (let i = 0; i < n; i++) {
      x[i] = Math.min(x1 - 18, Math.max(x0 + 18, x[i] + vx[i])); y[i] = Math.min(y1 - 18, Math.max(y0 + 18, y[i] + vy[i]));
    }
    for (let i = 0; i < n; i++) {
      const prey = (team[i] + 1) % 3;
      for (let j = 0; j < n; j++) if (team[j] === prey && (x[j] - x[i]) ** 2 + (y[j] - y[i]) ** 2 < CATCH * CATCH) {
        if (f0 < 0) { f0 = Math.max(0, f - LEAD); frames.splice(0, f0); }
        team[j] = team[i]; events.push({f: f - f0, team: team[i], x: x[j], y: y[j]});
      }
    }
  }
  const last = frames[frames.length - 1].team;
  return {frames, events, end, winner: end >= 0 ? last[0] : -1};
}

// Pick a seed whose battle ends between minSec and maxSec, preferring a given winner when asked.
export function pickSwarm(seed0, minSec = 22, maxSec = 48, want = -1) {
  let fallback = null;
  for (let seed = seed0; seed < seed0 + 200; seed++) {
    const r = simulate(seed, maxSec);
    if (r.end < minSec * FPS) continue;
    const out = {seed, end: r.end, winner: r.winner, events: r.events.map((e) => [e.f, e.team])};
    if (want < 0 || r.winner === want) return out;
    fallback ??= out;
  }
  if (!fallback) throw new Error('no swarm seed ended in time');
  return fallback;
}

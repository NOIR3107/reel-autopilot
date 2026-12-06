// Color battle: a grid split between two teams; each team's balls bounce through the other team's cells
// and flip them. Stars give a team 2 extra balls for 7 seconds. Pure + deterministic per seed.
export const COLS = 24, ROWS = 36, CELL = 40, FPS = 30;
const W = COLS * CELL, H = ROWS * CELL, R = 16, SUB = 6;

export function simulate(seed, seconds = 45) {
  let s = seed >>> 0; const rnd = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  const grid = new Uint8Array(COLS * ROWS); // 0 = team A (left/top half), 1 = team B
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) grid[r * COLS + c] = r < ROWS / 2 ? 0 : 1;
  const speed = 1500;
  const mkBall = (team) => { const a = rnd() * Math.PI * 2; return {team, x: W / 2 + (rnd() - 0.5) * W * 0.6, y: team === 0 ? H * 0.25 : H * 0.75, vx: Math.cos(a) * speed, vy: Math.sin(a) * speed}; };
  const balls = [mkBall(0), mkBall(0), mkBall(0), mkBall(1), mkBall(1), mkBall(1)];
  // a ball must start inside its own colour, so it lives in its own area until it bounces into the other side
  const frames = [], events = [], total = seconds * FPS, dt = 1 / FPS / SUB;
  const cellAt = (x, y) => { const c = Math.floor(x / CELL), r = Math.floor(y / CELL); return c < 0 || r < 0 || c >= COLS || r >= ROWS ? -1 : r * COLS + c; };
  let star = null;
  for (let f = 0; f < total; f++) {
    let flips = 0; const flipT = [0, 0];
    for (let k = 0; k < SUB; k++) for (const b of balls) {
      // x step
      let nx = b.x + b.vx * dt, edgeX = nx + Math.sign(b.vx) * R;
      if (edgeX < 0 || edgeX > W) { b.vx = -b.vx; nx = b.x; } else { const i = cellAt(edgeX, b.y); if (i >= 0 && grid[i] !== b.team) { grid[i] = b.team; b.vx = -b.vx; nx = b.x; flips++; flipT[b.team]++; } }
      b.x = nx;
      let ny = b.y + b.vy * dt, edgeY = ny + Math.sign(b.vy) * R;
      if (edgeY < 0 || edgeY > H) { b.vy = -b.vy; ny = b.y; } else { const i = cellAt(b.x, edgeY); if (i >= 0 && grid[i] !== b.team) { grid[i] = b.team; b.vy = -b.vy; ny = b.y; flips++; flipT[b.team]++; } }
      b.y = ny;
    }
    let a = 0; for (let i = 0; i < grid.length; i++) if (grid[i] === 0) a++;
    const shareA = a / grid.length;
    // power-ups: a star appears every few seconds; the first ball to touch it gives its team
    // 2 extra balls for 7 seconds. That is what swings the lead back and forth.
    if (!star && f % 75 === 30) star = {x: CELL * 2 + rnd() * (W - CELL * 4), y: CELL * 2 + rnd() * (H - CELL * 4), born: f};
    if (star) for (const b of balls) if (!b.temp && Math.hypot(b.x - star.x, b.y - star.y) < R + 26) {
      for (let k = 0; k < 4; k++) { const ang = rnd() * Math.PI * 2; balls.push({team: b.team, x: b.x, y: b.y, vx: Math.cos(ang) * speed, vy: Math.sin(ang) * speed, temp: f + 7 * FPS}); }
      events.push({f, type: 'star', team: b.team, x: star.x, y: star.y}); star = null; break;
    }
    for (let i = balls.length - 1; i >= 0; i--) if (balls[i].temp && f >= balls[i].temp) { events.push({f, type: 'pop', team: balls[i].team, x: balls[i].x, y: balls[i].y}); balls.splice(i, 1); }
    if (flips) events.push({f, type: "flip", n: flips, team: flipT[0] >= flipT[1] ? 0 : 1});
    frames.push({grid: grid.slice(), balls: balls.map((b) => [b.team, b.x, b.y, b.temp ? 1 : 0]), shareA, star: star && [star.x, star.y]});
  }
  return {frames, events, W, H};
}

// how dramatic a run is: lead changes, closeness at the end, a late swing
export function drama(sim) {
  const sh = sim.frames.map((f) => f.shareA); let changes = 0, lastChange = 0;
  let lead = 0; for (let i = 30; i < sh.length; i++) { const l = sh[i] > 0.51 ? 1 : sh[i] < 0.49 ? -1 : 0; if (l && l !== lead) { if (lead) { changes++; lastChange = i; } lead = l; } }
  const margin = Math.abs(sh[sh.length - 1] - 0.5);
  return {changes, lastChange: lastChange / FPS, margin, winner: sh[sh.length - 1] > 0.5 ? 0 : 1};
}

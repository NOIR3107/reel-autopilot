// Brick breaker "will it find a way out?": one ball starts trapped in a narrow passage inside a wall of tiny bricks.
// It chips its way out, a paddle (auto-played) keeps it alive, and caught power-ups add balls until the wall is gone.
// Deterministic per seed so the reel can replay it frame by frame.
export const FPS = 30, CELL = 20, COLS = 50, ROWS = 44, FX = 40, FY = 150, BR = 7;
export const FIELD = {x0: FX, y0: FY, x1: FX + COLS * CELL, bottom: 1500}; // play area; bricks fill the top ROWS rows
export const PADDLE = {y: 1430, w: 170, h: 16};

export function simulate({seed = 7, maxSec = 75} = {}) {
  let s = seed >>> 0; const rnd = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  const gone = new Int32Array(COLS * ROWS).fill(-1), at = (c, r) => r * COLS + c;
  // the trap: a 1-cell-wide zigzag passage near the bottom-left of the wall, closed at the bottom
  const path = [[9, 30], [9, 31], [9, 32], [9, 33], [9, 34], [10, 34], [11, 34], [11, 35], [11, 36], [11, 37], [11, 38], [12, 38], [13, 38], [13, 39], [13, 40], [13, 41], [13, 42]];
  for (const [c, r] of path) gone[at(c, r)] = 0;
  const balls = [{x: FX + 9 * CELL + CELL / 2, y: FY + 30 * CELL + CELL / 2, vx: 2.2, vy: 9.0}];
  const drops = [], frames = [], events = []; // events: [f, kind] kind 0 brick, 1 paddle, 2 power-up
  let px = 540, left = COLS * ROWS - path.length, end = -1, power = 0;
  const SPEED = 11.5, DROP = 0.035;
  for (let f = 0; f < maxSec * FPS; f++) {
        // paddle: go for the nearest falling power-up, else the lowest falling ball
    const drop = drops.filter((d) => d.y > 900).sort((a, b) => b.y - a.y)[0];
    const falling = balls.filter((b) => b.vy > 0).sort((a, b) => b.y - a.y)[0] ?? balls[0];
    const target = drop ? drop.x : falling ? falling.x + Math.sin(f * 0.07) * 40 : px;
    px += Math.max(-30, Math.min(30, target - px));
    px = Math.max(FIELD.x0 + PADDLE.w / 2, Math.min(FIELD.x1 - PADDLE.w / 2, px));
    for (const b of balls) {
      for (let k = 0; k < 4; k++) {
        const nx = b.x + b.vx / 4, ny = b.y + b.vy / 4;
        if (nx < FIELD.x0 + BR || nx > FIELD.x1 - BR) { b.vx = -b.vx; continue; }
        if (ny < FIELD.y0 + BR || ny > FIELD.bottom - BR) { b.vy = -b.vy; continue; } // the floor bounces too, so balls are never lost
        const c = Math.floor((nx - FX) / CELL), r = Math.floor((ny - FY) / CELL);
        if (r >= 0 && r < ROWS && c >= 0 && c < COLS && gone[at(c, r)] < 0) {
          gone[at(c, r)] = f; left--; events.push([f, 0]);
          const oc = Math.floor((b.x - FX) / CELL), orow = Math.floor((b.y - FY) / CELL);
          if (oc !== c) b.vx = -b.vx; if (orow !== r || oc === c) b.vy = -b.vy;
          if (rnd() < DROP && power < 160 && balls.length < 260) { drops.push({x: FX + c * CELL + CELL / 2, y: FY + r * CELL + CELL / 2, kind: rnd() < 0.6 ? 3 : 2, born: f}); power++; }
          break;
        }
        if (b.vy > 0 && ny > PADDLE.y - BR && b.y <= PADDLE.y - BR && Math.abs(nx - px) < PADDLE.w / 2 + BR) {
          const hit = (nx - px) / (PADDLE.w / 2), a = hit * 1.05; // where it lands on the paddle sets the angle
          b.vx = Math.sin(a) * SPEED; b.vy = -Math.cos(a) * SPEED; events.push([f, 1]); break;
        }
        b.x = nx; b.y = ny;
      }
    }
    // power-ups fall; the paddle catches them: "+3" adds three balls, "x2" doubles every ball
    for (let i = drops.length - 1; i >= 0; i--) {
      const d = drops[i]; d.y += 6;
      if (d.y > PADDLE.y - 10 && d.y < PADDLE.y + 12 && Math.abs(d.x - px) < PADDLE.w / 2 + 14) {
        events.push([f, 2]); drops.splice(i, 1);
        const add = d.kind === 3 ? [0, 1, 2].map(() => ({x: px, y: PADDLE.y - 20})) : balls.slice(0, 60).map((b) => ({x: b.x, y: b.y}));
        for (const a of add) { const ang = (rnd() - 0.5) * 1.6; balls.push({...a, vx: Math.sin(ang) * SPEED, vy: -Math.cos(ang) * SPEED}); }
      } else if (d.y > FIELD.bottom) drops.splice(i, 1);
    }
    frames.push({px, balls: balls.map((b) => [Math.round(b.x), Math.round(b.y)]), drops: drops.map((d) => [Math.round(d.x), Math.round(d.y), d.kind]), left});
    if (left <= 0 && end < 0) end = f;
    if (end >= 0 && f > end + 2.5 * FPS) break;
  }
  return {gone, frames, events, end, total: COLS * ROWS - path.length};
}

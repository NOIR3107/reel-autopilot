// Brick breaker, Neel's rules (Dec 10 2026): an unbreakable blocker with ONE small opening sits between the paddle
// and the brick wall. The ball keeps just missing the opening (close calls), finally gets in, carves a little and
// comes straight back out; then power-ups arrive (+3, x2, fire, wide, and a smash that breaks the blocker) until
// the wall is gone. Deterministic per seed so the reel can replay it frame by frame.
export const FPS = 30, CELL = 20, COLS = 50, ROWS = 49, FX = 40, FY = 150, BR = 7; // bricks run right down to the blocker
export const FIELD = {x0: FX, y0: FY, x1: FX + COLS * CELL, bottom: 1500};
export const PADDLE = {y: 1430, w: 170, h: 16};
export const BLOCK = {y: 1150, h: 22, gx: 700, gw: 56}; // the opening runs gx - gw/2 .. gx + gw/2
// the close calls before it gets in: how far the ball lands from the opening's edge (px), side -1 left / 1 right
export const MISSES = [[60, -1], [34, 1], [22, -1], [14, 1], [9, -1], [5, 1], [3, -1], [1.5, 1]];

export function simulate({seed = 5, maxSec = 110} = {}) {
  let s = seed >>> 0; const rnd = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  const gone = new Int32Array(COLS * ROWS).fill(-1), at = (c, r) => r * COLS + c;
  const SPEED = 12, gL = BLOCK.gx - BLOCK.gw / 2, gR = BLOCK.gx + BLOCK.gw / 2, bTop = BLOCK.y - BLOCK.h / 2, bBot = BLOCK.y + BLOCK.h / 2;
  const balls = [{x: 560, y: PADDLE.y - 40, vx: 0, vy: -SPEED}];
  const drops = [], frames = [], events = []; // events: [f, kind]: 0 brick, 1 paddle, 2 power, 3 blocker clink, 4 in, 5 out, 6 smash
  let px = 560, left = COLS * ROWS, end = -1, phase = 0, attempt = 0, inAt = -1, outAt = -1, smashAt = -1, wideUntil = -1, fireUntil = -1;
  const script = []; // power-ups dropped from the opening after the escape: [frame, kind]
  const aim = (b, tx, ty) => { const dx = tx - b.x, dy = ty - b.y, d = Math.hypot(dx, dy); b.vx = dx / d * SPEED; b.vy = dy / d * SPEED; };
  for (let f = 0; f < maxSec * FPS; f++) {
    const blocked = smashAt < 0 || f < smashAt;
    const pw = f < wideUntil ? 280 : PADDLE.w;
    // paddle: first it meets the ball; later it goes for power-ups, else the lowest falling ball
    const drop = drops.filter((d) => d.y > 1000).sort((a, b) => b.y - a.y)[0];
    const falling = balls.filter((b) => b.vy > 0).sort((a, b) => b.y - a.y)[0] ?? balls[0];
    const target = phase === 0 ? (falling ? falling.x : px) : drop ? drop.x : falling ? falling.x + Math.sin(f * 0.07) * 40 : px;
    px += Math.max(-32, Math.min(32, target - px));
    px = Math.max(FIELD.x0 + pw / 2, Math.min(FIELD.x1 - pw / 2, px));
    for (const b of balls) {
      for (let k = 0; k < 4; k++) {
        const nx = b.x + b.vx / 4, ny = b.y + b.vy / 4;
        if (nx < FIELD.x0 + BR || nx > FIELD.x1 - BR) { b.vx = -b.vx; continue; }
        if (ny < FIELD.y0 + BR || ny > FIELD.bottom - BR) { b.vy = -b.vy; continue; }
        // the blocker: solid except the opening
        if (blocked && ny + BR > bTop && ny - BR < bBot && !(nx - BR > gL && nx + BR < gR)) {
          if (b.y + BR <= bTop || b.y - BR >= bBot) b.vy = -b.vy; else b.vx = -b.vx;
          events.push([f, 3]); continue;
        }
        const c = Math.floor((nx - FX) / CELL), r = Math.floor((ny - FY) / CELL);
        if (r >= 0 && r < ROWS && c >= 0 && c < COLS && gone[at(c, r)] < 0) {
          gone[at(c, r)] = f; left--; events.push([f, 0]);
          if (phase >= 2 && rnd() < 0.03 && balls.length < 360) { const k = rnd(); drops.push({x: FX + c * CELL + CELL / 2, y: FY + r * CELL + CELL / 2, kind: k < 0.45 ? '+3' : k < 0.75 ? 'x2' : k < 0.88 ? 'fire' : 'wide'}); }
          if (f >= fireUntil && phase !== 0 && !b.home && !(phase === 1 && f - inAt < 36)) { // just inside it drills straight through for a second
            const oc = Math.floor((b.x - FX) / CELL), orow = Math.floor((b.y - FY) / CELL);
            if (oc !== c) b.vx = -b.vx; if (orow !== r || oc === c) b.vy = -b.vy;
            if (phase === 1 && f - inAt <= 2.2 * FPS) { // inside: kick it sideways so it carves around instead of dropping straight back out
              b.vx += (rnd() < 0.5 ? -1 : 1) * (4 + rnd() * 3); const v = Math.hypot(b.vx, b.vy); b.vx *= SPEED / v; b.vy *= SPEED / v;
            }
            break;
          }
        }
        if (b.vy > 0 && ny > PADDLE.y - BR && b.y <= PADDLE.y - BR && Math.abs(nx - px) < pw / 2 + BR) {
          events.push([f, 1]);
          if (phase === 0) {
            if (attempt < MISSES.length) { const [miss, side] = MISSES[attempt]; aim(b, side < 0 ? gL - BR - miss : gR + BR + miss, bBot); }
            else aim(b, BLOCK.gx, bBot); // this one goes in
            attempt++;
          } else { const a = ((nx - px) / (pw / 2)) * 1.05; b.vx = Math.sin(a) * SPEED; b.vy = -Math.cos(a) * SPEED; }
          break;
        }
        b.x = nx; b.y = ny;
      }
      if (b.home) { if (b.y < bTop - 12) aim(b, BLOCK.gx, bTop - 8); else aim(b, BLOCK.gx, b.y + 100); b.aimed = true; } // drills straight back out through the opening
    }
    if (phase === 1 && f - inAt > 2.2 * FPS && !balls[0].aimed) balls[0].home = true; // inside for a moment, then straight back out
    if (phase === 0 && balls[0].y < bTop - BR) { phase = 1; inAt = f; events.push([f, 4]); const b = balls[0]; b.vx += 3.5; const v = Math.hypot(b.vx, b.vy); b.vx *= SPEED / v; b.vy *= SPEED / v; }
    if (phase === 1 && balls[0].y > bBot + BR) {
      phase = 2; outAt = f; events.push([f, 5]); balls[0].home = false;
      script.push([outAt + 20, '+3'], [outAt + 75, 'x2'], [outAt + 135, 'wide'], [outAt + 190, 'x2'], [outAt + 250, 'smash']);
    }
    for (const [sf, kind] of script) if (sf === f) drops.push({x: BLOCK.gx, y: BLOCK.y + 20, kind});
    for (let i = drops.length - 1; i >= 0; i--) {
      const d = drops[i]; d.y += 6;
      if (d.y > PADDLE.y - 12 && d.y < PADDLE.y + 14 && Math.abs(d.x - px) < pw / 2 + 16) {
        events.push([f, 2]); drops.splice(i, 1);
        if (d.kind === 'smash') { smashAt = f; events.push([f, 6]); }
        else if (d.kind === 'wide') wideUntil = f + 7 * FPS;
        else if (d.kind === 'fire') fireUntil = f + 4 * FPS;
        else {
          const add = balls.length > 420 ? [] : d.kind === '+3' ? [0, 1, 2].map(() => ({x: px, y: PADDLE.y - 20})) : balls.slice(0, 80).map((b) => ({x: b.x, y: b.y}));
          for (const a of add) { const ang = (rnd() - 0.5) * 1.6; balls.push({...a, vx: Math.sin(ang) * SPEED, vy: -Math.cos(ang) * SPEED}); }
        }
      } else if (d.y > FIELD.bottom) drops.splice(i, 1);
    }
    frames.push({px, pw, fire: f < fireUntil, balls: balls.map((b) => [Math.round(b.x), Math.round(b.y)]), drops: drops.map((d) => [Math.round(d.x), Math.round(d.y), d.kind]), left, attempt});
    if (left <= 0 && end < 0) end = f;
    if (end >= 0 && f > end + 2.5 * FPS) break;
  }
  return {gone, frames, events, end, total: COLS * ROWS, inAt, outAt, smashAt};
}

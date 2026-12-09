// "Will the ball merge into final form?": small balls pour from a chute into a round bowl; two balls of the same
// form that touch merge into the next form. Deterministic per seed (verlet physics), so the reel can replay it.
export const FPS = 30, CX = 540, CY = 960, R = 430, CHUTE = 58;
export const radius = (tier) => 24 * 1.3 ** tier;

export function simulate({seed = 1, tiers = 9, every = 3, maxSec = 70} = {}) {
  let s = seed >>> 0; const rnd = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  const balls = [], frames = [], events = [], spawns = [];
  let id = 0, final = -1;
  const top = tiers - 1, G = 0.16, SUB = 2;
  for (let f = 0; f < maxSec * FPS; f++) {
    if (final < 0 && f % every === 0) {
      balls.push({id: id++, tier: 0, x: CX + (rnd() - 0.5) * 30, y: CY - R + 30, px: CX, py: CY - R + 22, born: f});
      spawns.push(f);
    }
    for (let sub = 0; sub < SUB; sub++) {
      for (const b of balls) { const vx = (b.x - b.px) * 0.992, vy = (b.y - b.py) * 0.992; b.px = b.x; b.py = b.y; b.x += vx; b.y += vy + G; }
      // same forms drift toward each other a little, so merges keep happening
      for (let i = 0; i < balls.length; i++) for (let j = i + 1; j < balls.length; j++) {
        const a = balls[i], b = balls[j]; if (a.tier !== b.tier) continue;
        const dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy), reach = (radius(a.tier)) * 5;
        if (d > 1 && d < reach) { const k = 0.04 / d; a.x += dx * k; a.y += dy * k; b.x -= dx * k; b.y -= dy * k; }
      }
      for (let it = 0; it < 4; it++) {
        for (let i = 0; i < balls.length; i++) for (let j = i + 1; j < balls.length; j++) {
          const a = balls[i], b = balls[j]; if (a.dead || b.dead) continue;
          const ra = radius(a.tier), rb = radius(b.tier), dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 0.01, o = ra + rb - d;
          if (o <= 0) continue;
          if (a.tier === b.tier && a.tier < top && f - a.born > 2 && f - b.born > 2) {
            const n = {id: id++, tier: a.tier + 1, x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, born: f};
            n.px = n.x - ((a.x - a.px) + (b.x - b.px)) / 2; n.py = n.y - ((a.y - a.py) + (b.y - b.py)) / 2 + 1.5; // small hop up
            a.dead = b.dead = true; balls.push(n); events.push({f, tier: n.tier, x: n.x, y: n.y});
            if (n.tier === top && final < 0) final = f;
            continue;
          }
          const ma = ra * ra, mb = rb * rb, ux = dx / d, uy = dy / d;
          a.x -= ux * o * mb / (ma + mb); a.y -= uy * o * mb / (ma + mb); b.x += ux * o * ma / (ma + mb); b.y += uy * o * ma / (ma + mb);
        }
        for (let i = balls.length - 1; i >= 0; i--) if (balls[i].dead) balls.splice(i, 1);
        for (const b of balls) { // the bowl
          const r = radius(b.tier), dx = b.x - CX, dy = b.y - CY, d = Math.hypot(dx, dy), lim = R - r - 6;
          if (d > lim) { b.x = CX + dx / d * lim; b.y = CY + dy / d * lim; }
        }
      }
    }
    frames.push(balls.map((b) => [b.id, b.tier, Math.round(b.x * 10) / 10, Math.round(b.y * 10) / 10]));
    if (final >= 0 && f >= final + 3 * FPS) break;
  }
  return {frames, events, spawns, final};
}

// Pure simulation for Factorial.jsx (importable from node for the sound tool).
export const HP = [10, 1e3, 1e4, 1e5, 1e6, 1e7];
export const DROP = 3.6, BALL = 52, GAP = 620, TOP = 1000, G = 5200, V0 = 1580;
export const SIDES = [
  {name: '×10', color: '#27e1ff', grow: (v) => v * 10},
  {name: 'n!', color: '#ff3d9a', grow: (v, n) => v * (n + 1)},
];

const simulate = (side) => {
  const hp = [...HP], frames = [], events = [];
  let y = TOP - 380, vy = 0, value = 1, hits = 0, level = 0, cam = 0, done = -1;
  const dt = 1 / 240;
  for (let i = 0; i < 26 * 240; i++) {
    const t = i * dt;
    if (t >= DROP && done < 0 || (done >= 0 && t < done + 3)) {
      vy += G * dt; y += vy * dt;
      const floor = TOP + level * GAP;
      if (level < HP.length && y + BALL >= floor && vy > 0) {
        hits++;
        const dmg = value;
        hp[level] = Math.max(0, hp[level] - dmg);
        events.push({t, type: 'hit', dmg, level, value});
        value = side.grow(value, hits);
        if (hp[level] === 0) { events.push({t, type: 'break', level}); level++; if (level === HP.length) { done = t; events.push({t, type: 'win'}); } }
        else { y = floor - BALL; vy = -V0; }
      }
    }
    const target = Math.max(0, TOP + Math.min(level, HP.length - 1) * GAP - 1150);
    cam += (target - cam) * 0.03;
    if (i % 8 === 0) frames.push({y, value, hits, level, cam, hp: [...hp]});
  }
  return {frames, events, done};
};
export const SIM = SIDES.map(simulate);
export const factorialSeconds = () => Math.max(...SIM.map((s) => s.done)) + 4.2;

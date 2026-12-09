// "Will it find a way out?" brick breaker reel. Dark, quiet wall; only the balls (cyan) and the paddle (pink) glow.
import React, {useLayoutEffect, useRef, useState} from 'react';
import {AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame} from 'remotion';
import '@fontsource/montserrat/900.css';
import {simulate, CELL, COLS, ROWS, FX, FY, BR, FIELD, PADDLE} from './brickSim.mjs';

const BALL = '#00f5ff', PAD = '#ff2e88';
const cache = new Map();
const run = (p) => { if (!cache.has(p.seed)) cache.set(p.seed, simulate({seed: p.seed, maxSec: 100})); return cache.get(p.seed); };
export const brickFrames = (p) => run(p).frames.length;
let glow = null; // one pre-drawn glowing ball, stamped for every ball (hundreds of them late on)
const glowSprite = () => {
  if (glow) return glow;
  glow = document.createElement('canvas'); glow.width = glow.height = 48; const g = glow.getContext('2d');
  const gr = g.createRadialGradient(24, 24, 0, 24, 24, 24); gr.addColorStop(0, 'rgba(0,245,255,0.55)'); gr.addColorStop(1, 'rgba(0,245,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 48, 48); g.fillStyle = '#eaffff'; g.beginPath(); g.arc(24, 24, BR, 0, Math.PI * 2); g.fill();
  g.strokeStyle = BALL; g.lineWidth = 2.5; g.stroke(); return glow;
};

function draw(g, f, p) {
  const sim = run(p), fr = sim.frames[Math.min(f, sim.frames.length - 1)];
  g.fillStyle = '#0b0c0f'; g.fillRect(0, 0, 1080, 1920);
  g.fillStyle = '#111318'; g.fillRect(FIELD.x0, FIELD.y0, FIELD.x1 - FIELD.x0, FIELD.bottom - FIELD.y0);
  // the wall: plain dark bricks; a brick that just broke flashes pale grey for a moment
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) {
    const gf = sim.gone[r * COLS + c];
    if (gf >= 0 && gf <= f) { if (f - gf < 6 && gf > 0) { g.fillStyle = `rgba(200,205,215,${(1 - (f - gf) / 6) * 0.5})`; g.fillRect(FX + c * CELL + 1, FY + r * CELL + 1, CELL - 2, CELL - 2); } continue; }
    g.fillStyle = (r + c) % 2 ? '#2a2e36' : '#272a32'; g.fillRect(FX + c * CELL + 1, FY + r * CELL + 1, CELL - 2, CELL - 2);
  }
  g.strokeStyle = '#2c3038'; g.lineWidth = 2; g.strokeRect(FIELD.x0 - 1, FIELD.y0 - 1, FIELD.x1 - FIELD.x0 + 2, FIELD.bottom - FIELD.y0 + 2);
  // power-ups: muted capsules, they only matter when the paddle catches them
  g.font = '900 22px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle';
  for (const [x, y, kind] of fr.drops) { g.fillStyle = '#3a3f49'; g.beginPath(); g.arc(x, y, 20, 0, Math.PI * 2); g.fill(); g.fillStyle = '#d7dbe2'; g.fillText(kind === 3 ? '+3' : '×2', x, y + 1); }
  // paddle
  g.save(); g.shadowColor = PAD; g.shadowBlur = 28; g.fillStyle = PAD;
  const x0 = fr.px - PADDLE.w / 2; g.beginPath(); g.roundRect(x0, PADDLE.y, PADDLE.w, PADDLE.h, 8); g.fill(); g.restore();
  const hit = sim.events.find((e) => e[1] === 1 && f - e[0] >= 0 && f - e[0] < 5);
  if (hit) { g.save(); g.globalAlpha = 1 - (f - hit[0]) / 5; g.fillStyle = '#fff'; g.beginPath(); g.roundRect(x0, PADDLE.y, PADDLE.w, PADDLE.h, 8); g.fill(); g.restore(); }
  // balls
  const sp = glowSprite();
  for (const [x, y] of fr.balls) g.drawImage(sp, x - 24, y - 24);
  // text: hook on top, progress and ball count kept quiet
  const pct = 1 - fr.left / sim.total;
  g.textBaseline = 'alphabetic'; g.font = '900 54px Montserrat'; g.fillStyle = '#fff'; g.fillText('Will it find a way out?', 540, 92);
  g.fillStyle = '#23262d'; g.fillRect(FIELD.x0, 118, FIELD.x1 - FIELD.x0, 8); g.fillStyle = '#e8eaee'; g.fillRect(FIELD.x0, 118, (FIELD.x1 - FIELD.x0) * pct, 8);
  g.font = '900 34px Montserrat'; g.fillStyle = '#8b919c'; g.textAlign = 'left'; g.fillText(`${Math.round(pct * 100)}%`, FIELD.x0, 1555);
  g.textAlign = 'right'; g.fillText(`balls: ${fr.balls.length}`, FIELD.x1, 1555);
  if (sim.end >= 0 && f >= sim.end) {
    const o = f - sim.end; g.globalAlpha = Math.min(1, o / 10); g.textAlign = 'center'; g.font = '900 88px Montserrat'; g.fillStyle = '#fff';
    g.fillStyle = 'rgba(11,12,15,0.85)'; g.beginPath(); g.roundRect(120, 680, 840, 250, 28); g.fill(); g.fillStyle = '#fff';
    g.fillText('WALL CLEARED!', 540, 800); g.font = '900 44px Montserrat'; g.fillStyle = BALL; g.fillText('Follow for the next one 👀', 540, 880); g.globalAlpha = 1;
  }
}

export const Brick = (p) => {
  const f = useCurrentFrame(), ref = useRef(null);
  const [handle] = useState(() => delayRender('fonts'));
  const [ready, setReady] = useState(false);
  useLayoutEffect(() => { document.fonts.load('900 64px Montserrat').then(() => { setReady(true); continueRender(handle); }); }, []);
  useLayoutEffect(() => { if (ready) draw(ref.current.getContext('2d'), f, p); }, [f, ready]);
  return (
    <AbsoluteFill>
      <canvas ref={ref} width={1080} height={1920} />
      {p.audio && <Audio src={staticFile(p.audio)} />}
    </AbsoluteFill>
  );
};

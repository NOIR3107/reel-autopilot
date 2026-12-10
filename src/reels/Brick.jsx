// "Will it find a way out?" brick breaker reel. Dark, quiet wall; only the balls (cyan) and the paddle (pink) glow.
import React, {useLayoutEffect, useRef, useState} from 'react';
import {AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame} from 'remotion';
import '@fontsource/montserrat/900.css';
import {simulate, CELL, COLS, ROWS, FX, FY, BR, FIELD, PADDLE, BLOCK} from './brickSim.mjs';

const BALL = '#00f5ff', PAD = '#ff2e88';
const cache = new Map();
const run = (p) => { if (!cache.has(p.seed)) cache.set(p.seed, simulate({seed: p.seed, maxSec: 100})); return cache.get(p.seed); };
export const brickFrames = (p) => run(p).frames.length;
const sprites = {}; // one pre-drawn glowing ball per colour, stamped for every ball (hundreds of them late on)
const glowSprite = (rgb, core, ring) => {
  if (sprites[rgb]) return sprites[rgb];
  const c = document.createElement('canvas'); c.width = c.height = 48; const g = c.getContext('2d');
  const gr = g.createRadialGradient(24, 24, 0, 24, 24, 24); gr.addColorStop(0, `rgba(${rgb},0.55)`); gr.addColorStop(1, `rgba(${rgb},0)`);
  g.fillStyle = gr; g.fillRect(0, 0, 48, 48); g.fillStyle = core; g.beginPath(); g.arc(24, 24, BR, 0, Math.PI * 2); g.fill();
  g.strokeStyle = ring; g.lineWidth = 2.5; g.stroke(); return (sprites[rgb] = c);
};
const LABEL = {'+3': '+3', x2: '×2', fire: '🔥', wide: '↔', smash: '💥'};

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
  // the blocker: plain steel with one opening; after the smash its pieces fall away
  const gL = BLOCK.gx - BLOCK.gw / 2, gR = BLOCK.gx + BLOCK.gw / 2, top = BLOCK.y - BLOCK.h / 2;
  const sm = sim.smashAt >= 0 && f >= sim.smashAt ? f - sim.smashAt : -1;
  if (sm < 0) {
    g.fillStyle = '#4a505b'; g.fillRect(FIELD.x0, top, gL - FIELD.x0, BLOCK.h); g.fillRect(gR, top, FIELD.x1 - gR, BLOCK.h);
    g.fillStyle = '#5d6470'; g.fillRect(FIELD.x0, top, gL - FIELD.x0, 3); g.fillRect(gR, top, FIELD.x1 - gR, 3);
    const clink = sim.events.find((e) => e[1] === 3 && f - e[0] >= 0 && f - e[0] < 4);
    if (clink) { g.fillStyle = 'rgba(255,255,255,0.18)'; g.fillRect(FIELD.x0, top, FIELD.x1 - FIELD.x0, BLOCK.h); }
  } else if (sm < 45) {
    for (let k = 0; k < 40; k++) { const x = FIELD.x0 + k * 25, sx = ((k * 37) % 11 - 5) * sm * 0.6, sy = sm * sm * 0.5 + ((k * 13) % 7) * sm; if (x + 25 > gL && x < gR) continue;
      g.save(); g.globalAlpha = 1 - sm / 45; g.translate(x + 12 + sx, BLOCK.y + sy); g.rotate(((k % 5) - 2) * sm * 0.05); g.fillStyle = '#4a505b'; g.fillRect(-12, -BLOCK.h / 2, 24, BLOCK.h); g.restore(); }
  }
  // power-ups: muted capsules, they only matter when the paddle catches them
  g.font = '900 22px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle';
  for (const [x, y, kind] of fr.drops) { g.fillStyle = kind === 'smash' ? '#e8eaee' : '#3a3f49'; g.beginPath(); g.arc(x, y, 22, 0, Math.PI * 2); g.fill(); g.fillStyle = kind === 'smash' ? '#111' : '#d7dbe2'; g.fillText(LABEL[kind], x, y + 1); }
  // paddle
  g.save(); g.shadowColor = PAD; g.shadowBlur = 28; g.fillStyle = PAD;
  const x0 = fr.px - fr.pw / 2; g.beginPath(); g.roundRect(x0, PADDLE.y, fr.pw, PADDLE.h, 8); g.fill(); g.restore();
  const hit = sim.events.find((e) => e[1] === 1 && f - e[0] >= 0 && f - e[0] < 5);
  if (hit) { g.save(); g.globalAlpha = 1 - (f - hit[0]) / 5; g.fillStyle = '#fff'; g.beginPath(); g.roundRect(x0, PADDLE.y, fr.pw, PADDLE.h, 8); g.fill(); g.restore(); }
  // balls
  const sp = fr.fire ? glowSprite('255,138,42', '#fff3e0', '#ff8a2a') : glowSprite('0,245,255', '#eaffff', BALL);
  for (const [x, y] of fr.balls) g.drawImage(sp, x - 24, y - 24);
  // text: hook on top, progress and ball count kept quiet
  const pct = 1 - fr.left / sim.total;
  g.textBaseline = 'alphabetic'; g.font = '900 54px Montserrat'; g.fillStyle = '#fff'; g.fillText('Will it get through the gap?', 540, 92);
  g.fillStyle = '#23262d'; g.fillRect(FIELD.x0, 118, FIELD.x1 - FIELD.x0, 8); g.fillStyle = '#e8eaee'; g.fillRect(FIELD.x0, 118, (FIELD.x1 - FIELD.x0) * pct, 8);
  g.font = '900 34px Montserrat'; g.fillStyle = '#8b919c'; g.textAlign = 'left'; g.fillText(`${Math.round(pct * 100)}%`, FIELD.x0, 1555);
  g.textAlign = 'right'; g.fillText(`balls: ${fr.balls.length}`, FIELD.x1, 1555);
  const say = (txt, col, at, dur = 40) => { const o = f - at; if (at < 0 || o < 0 || o > dur) return; g.save(); g.globalAlpha = Math.min(1, (dur - o) / 10); g.textAlign = 'center'; g.font = `900 ${Math.round(96 * (1 + Math.max(0, 6 - o) * 0.05))}px Montserrat`; g.fillStyle = col; g.fillText(txt, 540, 1290); g.restore(); };
  if (sim.inAt < 0 || f < sim.inAt) { if (fr.attempt > 0) { g.textAlign = 'center'; g.font = '900 64px Montserrat'; g.fillStyle = '#e8eaee'; g.fillText(`TRY ${fr.attempt}`, 540, 1300); } }
  say("IT'S IN!", BALL, sim.inAt, 30); say("AND IT'S OUT!", BALL, sim.outAt, 40); say('SMASH!', '#fff', sim.smashAt, 40);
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

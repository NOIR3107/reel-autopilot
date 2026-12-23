// "Who wins?" swarm battle reel, drawn on a 2D canvas. Props come from scripts/swarm.mjs:
// {n, trio: [{name, emoji, color} x3], verbs: [3], seed, end}. Team i beats team (i+1) % 3.
import React, {useLayoutEffect, useRef, useState} from 'react';
import {AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame} from 'remotion';
import '@fontsource/montserrat/900.css';
import {simulate, wall, W, H} from './swarmSim.mjs';

const HOLD = 30, OUTRO = 105;
export const swarmFrames = (p) => (p.end ?? 900) + HOLD + OUTRO;
const SC = 1.1, AX = (1080 - W * SC) / 2, AY = 228; // arena on screen
const cache = new Map();
const sim = (seed) => { if (!cache.has(seed)) cache.set(seed, simulate(seed, 70)); return cache.get(seed); };
const EMO = '"Apple Color Emoji","Noto Color Emoji","Segoe UI Emoji",sans-serif';

function round(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }

function draw(g, f, p) {
  const {frames, events} = sim(p.seed), end = p.end, trio = p.trio;
  const fr = frames[Math.min(f, end, frames.length - 1)], accent = trio[0].color;
  g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#0b0d10'; g.fillRect(0, 0, 1080, 1920);
  // opening: tight on the gap between the armies, thrown back out by the first hit
  const hit = events[0]?.f ?? 20, out = Math.min(1, Math.max(0, (f - hit) / 12)), ease = 1 - (1 - out) ** 3, zoom = 1 + (0.62 + 0.18 * Math.min(1, f / hit)) * (1 - ease);
  const CX = 540, CY = AY + H * SC * 0.52, sh = f >= hit && f < hit + 16 ? 26 * (1 - (f - hit) / 16) : 0;
  const cam = () => { g.translate(CX + Math.sin(f * 2.9) * sh, CY + Math.cos(f * 3.7) * sh); g.scale(zoom, zoom); g.translate(-CX, -CY); };
  // title and rules
  g.textAlign = 'center'; g.textBaseline = 'alphabetic';
  g.font = '900 30px Montserrat'; g.fillStyle = '#8b93a1'; g.fillText(`BATTLE #${p.n}`, 540, 62);
  g.font = '900 112px Montserrat'; g.fillStyle = '#fff'; g.fillText('WHO WINS', 505, 168);
  g.fillStyle = '#c6ff3d'; g.fillText('?', 505 + g.measureText('WHO WINS').width / 2 + 34, 168);
  g.font = '900 26px Montserrat'; g.fillStyle = '#aab2bf';
  g.fillText(trio.map((t, i) => `${t.name} ${p.verbs[i]} ${trio[(i + 1) % 3].name}`).join('  ·  ').toLowerCase(), 540, 208);
  // arena
  g.save(); round(g, AX, AY, W * SC, H * SC, 26); g.save(); g.clip(); cam(); g.fillStyle = '#10141a'; g.fillRect(AX, AY, W * SC, H * SC);
  g.strokeStyle = '#ffffff0d'; g.lineWidth = 1;
  for (let x = 0; x <= W; x += 60) { g.beginPath(); g.moveTo(AX + x * SC, AY); g.lineTo(AX + x * SC, AY + H * SC); g.stroke(); }
  for (let y = 0; y <= H; y += 60) { g.beginPath(); g.moveTo(AX, AY + y * SC); g.lineTo(AX + W * SC, AY + y * SC); g.stroke(); }
  const [x0, y0, x1, y1] = wall(Math.min(f, end));
  if (x0 > 1) { // the closing zone: dark outside, glowing red edge
    g.fillStyle = '#000000a0'; g.fillRect(AX, AY, W * SC, y0 * SC); g.fillRect(AX, AY + y1 * SC, W * SC, (H - y1) * SC);
    g.fillRect(AX, AY + y0 * SC, x0 * SC, (y1 - y0) * SC); g.fillRect(AX + x1 * SC, AY + y0 * SC, (W - x1) * SC, (y1 - y0) * SC);
    g.strokeStyle = '#ff3b3b'; g.lineWidth = 4; g.shadowColor = '#ff3b3b'; g.shadowBlur = 18; g.setLineDash([18, 12]); g.lineDashOffset = -f;
    g.strokeRect(AX + x0 * SC, AY + y0 * SC, (x1 - x0) * SC, (y1 - y0) * SC); g.setLineDash([]); g.shadowBlur = 0;
  }
  // catch flashes
  for (const e of events) {
    const age = f - e.f; if (age < 0 || age > 12) continue;
    g.strokeStyle = trio[e.team].color; g.globalAlpha = 1 - age / 12; g.lineWidth = 4;
    g.beginPath(); g.arc(AX + e.x * SC, AY + e.y * SC, 15 + age * 4.2, 0, Math.PI * 2); g.stroke();
  }
  g.globalAlpha = 1;
  g.font = `54px ${EMO}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff'; // the zone's see-through black was carrying over to the emojis
  for (let i = 0; i < fr.x.length; i++) {
    const caught = events.some((e) => e.f >= f - 4 && e.f <= f && Math.abs(e.x - fr.x[i]) < 1 && Math.abs(e.y - fr.y[i]) < 1);
    if (caught) { g.save(); g.translate(AX + fr.x[i] * SC, AY + fr.y[i] * SC); g.scale(1.35, 1.35); g.fillText(trio[fr.team[i]].emoji, 0, 0); g.restore(); }
    else g.fillText(trio[fr.team[i]].emoji, AX + fr.x[i] * SC, AY + fr.y[i] * SC);
  }
  if (f >= hit && f < hit + 14) { // the first hit: white flash and a ring
    const a = (f - hit) / 14, e = events[0]; g.globalAlpha = (1 - a) * 0.75; g.fillStyle = '#fff'; if (f < hit + 4) g.fillRect(AX, AY, W * SC, H * SC);
    g.strokeStyle = '#fff'; g.lineWidth = 26 * (1 - a); g.beginPath(); g.arc(AX + e.x * SC, AY + e.y * SC, 40 + a * 620, 0, Math.PI * 2); g.stroke(); g.globalAlpha = 1;
  }
  g.restore(); g.restore();
  g.lineWidth = 3; g.strokeStyle = accent; round(g, AX, AY, W * SC, H * SC, 26); g.stroke();
  // score bar and counts
  const counts = [0, 0, 0]; for (const t of fr.team) counts[t]++;
  const total = fr.team.length, BY = AY + H * SC + 24; let bx = AX;
  g.save(); round(g, AX, BY, W * SC, 22, 11); g.clip();
  counts.forEach((c, i) => { g.fillStyle = trio[i].color; g.fillRect(bx, BY, W * SC * c / total, 22); bx += W * SC * c / total; });
  g.restore();
  g.textBaseline = 'alphabetic';
  counts.forEach((c, i) => {
    const cx = AX + W * SC * (i + 0.5) / 3;
    g.font = `52px ${EMO}`; g.fillText(trio[i].emoji, cx - 62, BY + 92);
    g.font = '900 66px Montserrat'; g.fillStyle = c ? trio[i].color : '#4a505a'; g.textAlign = 'left'; g.fillText(String(c), cx - 20, BY + 96); g.textAlign = 'center';
  });
  // outro: the winner
  const o = f - end - HOLD;
  if (o >= 0) {
    const w = trio[p.winner], k = Math.min(1, o / 10), bounce = 1 + Math.sin(Math.min(1, o / 14) * Math.PI) * 0.25;
    g.fillStyle = `rgba(5,6,8,${0.82 * k})`; g.fillRect(0, 0, 1080, 1920);
    g.globalAlpha = k; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.font = `${Math.round(240 * bounce)}px ${EMO}`; g.fillText(w.emoji, 540, 720);
    g.textBaseline = 'alphabetic'; g.font = '900 128px Montserrat'; g.fillStyle = w.color; g.fillText(`${w.name.toUpperCase()}`, 540, 990);
    g.fillStyle = '#fff'; g.fillText('WINS!', 540, 1120);
    if (o > 30) { g.globalAlpha = Math.min(1, (o - 30) / 10); g.font = '900 46px Montserrat'; g.fillStyle = '#c6ff3d'; g.fillText('COMMENT THE NEXT BATTLE 👇', 540, 1270); }
    g.globalAlpha = 1;
  }
}

export const Swarm = (p) => {
  const f = useCurrentFrame(), ref = useRef(null);
  const [handle] = useState(() => delayRender('fonts'));
  const [ready, setReady] = useState(false);
  useLayoutEffect(() => { Promise.all([document.fonts.load('900 64px Montserrat'), document.fonts.load(`40px ${EMO}`, p.trio.map((t) => t.emoji).join(''))]).then(() => { setReady(true); continueRender(handle); }); }, []);
  useLayoutEffect(() => { if (ready) draw(ref.current.getContext('2d'), f, p); }, [f, ready]);
  return (
    <AbsoluteFill>
      <canvas ref={ref} width={1080} height={1920} />
      {p.music !== false && <Audio src={staticFile('swarm-sound.wav')} />}
    </AbsoluteFill>
  );
};

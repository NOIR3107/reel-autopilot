// "Will the ball merge into final form?" reel: balls pour from a chute into a rainbow bowl; same forms merge into
// the next form until the final one appears. Physics from mergeSim.mjs; audio from tools/merge_sound.py.
import React, {useLayoutEffect, useRef, useState} from 'react';
import {AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame} from 'remotion';
import '@fontsource/montserrat/900.css';
import {simulate, radius, CX, CY, R, CHUTE} from './mergeSim.mjs';

export const FORMS = [['🛴', '#9aa4b2'], ['🚲', '#4fd1ff'], ['🛵', '#5cff9d'], ['🏍️', '#c6ff3d'], ['🚗', '#ffd23f'], ['🏎️', '#ff8a3d'], ['✈️', '#ff4d6d'], ['🚀', '#c77dff'], ['🛸', '#7df9ff']];
const EMO = '"Apple Color Emoji","Noto Color Emoji","Segoe UI Emoji",sans-serif';
const cache = new Map();
const run = (p) => { const k = `${p.seed}:${p.every}`; if (!cache.has(k)) cache.set(k, simulate({seed: p.seed, every: p.every, tiers: FORMS.length, maxSec: 80})); return cache.get(k); };
export const mergeFrames = (p) => run(p).frames.length;

function ball(g, x, y, tier, scale = 1, glow = 0) {
  const r = radius(tier) * scale, [emo, col] = FORMS[tier];
  g.save(); g.shadowColor = col; g.shadowBlur = 10 + glow * 40;
  g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fillStyle = '#0d0f14'; g.fill();
  g.lineWidth = Math.max(2.5, r * 0.07); g.strokeStyle = col; g.stroke(); g.restore();
  g.font = `${Math.round(r * 1.15)}px ${EMO}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(emo, x, y + r * 0.04);
}

function draw(g, f, p) {
  const sim = run(p), fr = sim.frames[Math.min(f, sim.frames.length - 1)], top = FORMS.length - 1;
  g.fillStyle = '#000'; g.fillRect(0, 0, 1080, 1920);
  // the forms ladder: lit up to the best form reached so far
  const best = Math.max(0, ...fr.map((b) => b[1]));
  FORMS.forEach(([emo], k) => { g.globalAlpha = k <= best ? 1 : 0.22; g.font = `46px ${EMO}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(emo, 540 + (k - 4) * 104, 100); });
  g.globalAlpha = 1;
  // rainbow bowl with a gap under the chute
  const gap = Math.asin(CHUTE / R) + 0.02, seg = 120;
  for (let i = 0; i < seg; i++) {
    const a0 = -Math.PI / 2 + gap + (i / seg) * (Math.PI * 2 - 2 * gap), a1 = a0 + (Math.PI * 2 - 2 * gap) / seg + 0.01;
    g.strokeStyle = `hsl(${(i / seg) * 360 + f * 2},95%,62%)`; g.lineWidth = 9; g.beginPath(); g.arc(CX, CY, R, a0, a1); g.stroke();
  }
  const yTop = CY - Math.sqrt(R * R - CHUTE * CHUTE);
  g.strokeStyle = '#f4f4f4'; g.lineWidth = 7;
  [-1, 1].forEach((sd) => { g.beginPath(); g.moveTo(CX + sd * CHUTE, 160); g.lineTo(CX + sd * CHUTE, yTop + 4); g.stroke(); });
  // the queue in the chute: the next balls slide down toward the bowl
  if (sim.final < 0 || f < sim.final) {
    const next = sim.spawns.filter((s) => s > f).slice(0, 5);
    next.forEach((s, k) => { const y = yTop - 10 - (s - f) * ((yTop - 200) / (5 * p.every)); if (y > 190) ball(g, CX, y, 0); });
  }
  // merge flashes: rings that grow and fade, bigger for higher forms
  for (const e of sim.events) {
    const age = f - e.f, life = 14 + e.tier * 3; if (age < 0 || age > life) continue;
    const k = age / life, r = radius(e.tier) * (1 + k * 1.6);
    g.save(); g.globalAlpha = 1 - k; g.strokeStyle = FORMS[e.tier][1]; g.lineWidth = 4 + e.tier; g.shadowColor = FORMS[e.tier][1]; g.shadowBlur = 25;
    g.beginPath(); g.arc(e.x, e.y, r, 0, Math.PI * 2); g.stroke(); g.restore();
  }
  for (const [, tier, x, y] of fr) {
    const fresh = sim.events.find((e) => e.tier === tier && f - e.f >= 0 && f - e.f < 8 && Math.abs(e.x - x) < radius(tier) && Math.abs(e.y - y) < radius(tier) + 30);
    const pop = fresh ? 1 + Math.sin(((f - fresh.f) / 8) * Math.PI) * 0.18 : 1;
    ball(g, x, y, tier, pop, tier === top ? 0.6 + 0.4 * Math.sin(f * 0.25) : fresh ? 0.5 : 0);
  }
  // final form: golden rings pulsing out
  if (sim.final >= 0 && f >= sim.final) {
    const o = f - sim.final, fb = fr.find((b) => b[1] === top);
    if (fb) for (let k = 0; k < 4; k++) {
      const ph = ((o + k * 12) % 48) / 48;
      g.save(); g.globalAlpha = 1 - ph; g.strokeStyle = '#ffd86b'; g.lineWidth = 5; g.shadowColor = '#ffd86b'; g.shadowBlur = 30;
      g.beginPath(); g.arc(fb[2], fb[3], radius(top) * (1.05 + ph * 0.9), 0, Math.PI * 2); g.stroke(); g.restore();
    }
    g.globalAlpha = Math.min(1, o / 12); g.font = '900 78px Montserrat'; g.fillStyle = '#ffd86b'; g.textAlign = 'center'; g.textBaseline = 'alphabetic';
    g.fillText('FINAL FORM!', 540, 1575); g.globalAlpha = 1;
  }
  g.font = '900 44px Montserrat'; g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'alphabetic';
  g.fillText('Will the Ball Merge Into Final Form?', 540, 1480);
}

export const Merge = (p) => {
  const f = useCurrentFrame(), ref = useRef(null);
  const [handle] = useState(() => delayRender('fonts'));
  const [ready, setReady] = useState(false);
  useLayoutEffect(() => { Promise.all([document.fonts.load('900 64px Montserrat'), document.fonts.load(`40px ${EMO}`, FORMS.map((x) => x[0]).join(''))]).then(() => { setReady(true); continueRender(handle); }); }, []);
  useLayoutEffect(() => { if (ready) draw(ref.current.getContext('2d'), f, p); }, [f, ready]);
  return (
    <AbsoluteFill>
      <canvas ref={ref} width={1080} height={1920} />
      {p.audio && <Audio src={staticFile(p.audio)} />}
    </AbsoluteFill>
  );
};

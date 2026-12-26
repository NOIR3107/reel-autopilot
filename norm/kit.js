// Character + prop kit for "The Accidental Boxer". Every function returns an SVG string,
// takes pose values, and draws from the feet up at (0,0), so the same art can be animated later.
const INK = '#1b1420', W = 1080, H = 1920;
const SK = '#ffd2b0', SKD = '#f0ab84', RED = '#f2483f', TEAL = '#1fa79a', GOLD = '#ffc93c', CREAM = '#fff6e3';
const g = (x, y, s, r, inner, sx = 1) => `<g transform="translate(${x} ${y}) rotate(${r}) scale(${s * sx} ${s})">${inner}</g>`;
const P = (d, fill, sw = 9, extra = '') => `<path d="${d}" fill="${fill}" stroke="${INK}" stroke-width="${sw}" stroke-linejoin="round" stroke-linecap="round" ${extra}/>`;
const L = (d, sw = 7, c = INK, extra = '') => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${sw}" stroke-linejoin="round" stroke-linecap="round" ${extra}/>`;
const E = (x, y, rx, ry, fill, sw = 9, extra = '') => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="${fill}" stroke="${INK}" stroke-width="${sw}" ${extra}/>`;
const R = (x, y, w, h, r, fill, sw = 9, extra = '') => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${fill}" stroke="${INK}" stroke-width="${sw}" ${extra}/>`;
const limb = (d, w, c) => L(d, w + 17, INK) + L(d, w, c);
const T = (x, y, size, t, o = {}) => `<text x="${x}" y="${y}" font-family="${o.f || 'Nunito'}" font-weight="${o.f ? 400 : 900}" font-size="${size}" text-anchor="${o.a || 'middle'}" fill="${o.c || INK}" ${o.s ? `stroke="${o.sc || INK}" stroke-width="${o.s}" paint-order="stroke" stroke-linejoin="round"` : ''} ${o.r ? `transform="rotate(${o.r} ${x} ${y})"` : ''} letter-spacing="${o.ls || 0}">${t}</text>`;

function glove(x, y, s, r, c = RED, flip = 1) {
  return g(x, y, s, r, P('M-34 58 L-40 92 L40 92 L34 58Z', '#fff', 9) +
    P('M-62 0 C-66 -62 62 -70 66 -4 C68 44 42 66 0 66 C-42 66 -60 44 -62 0Z', c) +
    P('M-62 6 C-92 -4 -92 -52 -58 -46 C-34 -42 -30 -8 -40 14', c) +
    L('M-10 -42 C14 -50 36 -40 44 -22', 9, '#ffffffaa'), flip);
}
function hand(x, y, s = 1) { return E(x, y, 27 * s, 25 * s, SK, 8); }

// Poses are plain numbers so any two can be blended: arm = [elbow x, y, hand x, y], leg = [knee x, y, foot x, y, foot angle]
const N0 = { aL: [-170, -420, -120, -320], aR: [170, -420, 120, -320], lL: [-38, -150, -38, 0, 0], lR: [38, -150, 38, 0, 0], head: 0, hy: 0, gLr: 0, gRr: 0, sq: 1 };
const mixv = (a, b, k) => Array.isArray(a) ? a.map((v, i) => v + (b[i] - v) * k) : a + (b - a) * k;
const mixp = (a, b, k) => { const o = { ...N0, ...a, ...Object.fromEntries(Object.entries({ ...N0, ...b }).filter(([q]) => !(q in N0))) }, A = { ...N0, ...a }, B = { ...N0, ...b }; for (const q in N0) o[q] = mixv(A[q], B[q], k); return o; };
function norm(o = {}) {
  const a = { ...N0, gloves: 0, eyes: 'worried', mouth: 'wobble', shorts: '#3f7fd1', tag: 1, sweat: 1, ...o };
  let s = '';
  const leg = (x, l) => limb(`M${x} -270 Q${l[0]} ${l[1]} ${l[2]} ${l[3] - 26}`, 30, SK), foot = (l, d) => g(l[2], l[3] - 8, 1, l[4], R(-20, -62, 40, 58, 6, '#fff', 8) + L('M-16 -44 H16', 7, RED) + P('M-26 -12 C-26 -34 20 -34 30 -18 C48 -14 66 -8 64 12 L-26 12Z', '#ffe15a', 8), d);
  s += leg(-34, a.lL) + leg(34, a.lR) + foot(a.lL, -1) + foot(a.lR, 1);
  s += P('M-74 -330 L74 -330 L82 -214 L10 -214 L0 -262 L-10 -214 L-82 -214Z', a.shorts);
  s += P('M-70 -556 C-40 -572 40 -572 70 -556 L78 -322 L-78 -322Z', '#7fd6c4') + L('M-26 -562 L0 -524 L26 -562', 8);
  if (a.tag) s += g(34, -468, 1, 5, R(-37, -18, 74, 36, 6, '#fff', 6) + T(0, 8, 21, 'NORM'));
  const arm = (x, q) => limb(`M${x} -520 Q${q[0]} ${q[1]} ${q[2]} ${q[3]}`, 25, SK);
  const end = (q, r, d) => a.gloves ? glove(q[2], q[3], 1.05, r, RED, d) : hand(q[2], q[3]);
  const arms = arm(-66, a.aL) + arm(66, a.aR) + (a.held || '') + end(a.aL, a.gLr, -1) + end(a.aR, a.gRr, 1);
  if (!a.armsFront) s += arms;
  // head
  let h = limb('M0 -30 L0 40', 40, SK);
  const FC = a.red ? '#ff9f8a' : SK; h += E(-138, -170, 28, 38, FC) + E(138, -170, 28, 38, FC);
  h += P('M-134 -200 C-142 -390 142 -390 134 -200 C134 -60 78 0 0 0 C-78 0 -134 -60 -134 -200Z', FC);
  h += `<ellipse cx="-88" cy="-108" rx="28" ry="18" fill="#ff9d86" opacity=".7"/><ellipse cx="88" cy="-108" rx="28" ry="18" fill="#ff9d86" opacity=".7"/>`;
  // combed-over ginger hair: a few long strands
  h += P('M-138 -196 C-168 -268 -120 -300 -112 -262 C-108 -238 -118 -214 -124 -196Z', '#e2762b') + P('M138 -196 C168 -268 120 -300 112 -262 C108 -238 118 -214 124 -196Z', '#e2762b');
  h += L('M-104 -296 C-50 -392 66 -378 116 -286', 13, '#b9551a') + L('M-96 -312 C-34 -404 60 -396 108 -304', 9, '#e2762b') + L('M20 -352 C40 -420 80 -404 70 -430', 9, '#b9551a');
  if (a.band) h += P('M-137 -238 C-60 -262 60 -262 137 -238 L137 -202 C60 -226 -60 -226 -137 -202Z', RED) ;
  // glasses + eyes
  const lens = (x) => E(x, -178, 58, 60, '#f3fcff', 11);
  h += lens(-60) + lens(60) + L('M-6 -190 Q0 -198 6 -190', 10) + L('M-118 -186 L-134 -192', 9) + L('M118 -186 L134 -192', 9);
  const e = a.eyes, lk = a.look || [0, 0];
  for (const x of [-60, 60]) {
    if (e === 'x') h += L(`M${x - 24} -202 L${x + 24} -154 M${x + 24} -202 L${x - 24} -154`, 12);
    else if (e === 'closed') h += L(`M${x - 28} -176 Q${x} -148 ${x + 28} -176`, 10);
    else h += `<circle cx="${x + lk[0]}" cy="${-176 + lk[1]}" r="${e === 'tiny' ? 10 : 19}" fill="${INK}"/><circle cx="${x + lk[0] - 6}" cy="${-183 + lk[1]}" r="${e === 'tiny' ? 3 : 6}" fill="#fff"/>`;
  }
  h += a.brow === 'up' ? L('M-96 -262 Q-60 -284 -30 -270 M96 -262 Q60 -284 30 -270', 11) : L('M-100 -246 L-36 -268 M100 -246 L36 -268', 11);
  h += P('M-16 -146 C-34 -110 -26 -92 0 -92 C26 -92 34 -110 16 -146', SKD, 8);
  const m = a.mouth;
  if (m === 'talk') h += P(`M-30 -52 C-30 -66 30 -66 30 -52 C30 ${-52 + 44 * (a.jaw ?? 1)} -30 ${-52 + 44 * (a.jaw ?? 1)} -30 -52Z`, '#7a1f2b', 8);
  else if (m === 'open') h += P('M-36 -52 C-36 -76 36 -76 36 -52 C36 -14 -36 -14 -36 -52Z', '#7a1f2b', 8) + P('M-18 -62 L18 -62 L16 -50 L-16 -50Z', '#fff', 5);
  else if (m === 'smile') h += L('M-38 -50 Q0 -18 38 -50', 9);
  else if (m === 'grit') h += R(-36, -64, 72, 30, 12, '#fff', 8) + L('M-14 -62 V-36 M12 -62 V-36', 5);
  else if (m === 'grin') h += P('M-46 -60 L46 -60 C44 -8 -44 -8 -46 -60Z', '#fff', 8) + L('M-42 -44 H42', 5);
  else if (m === 'tongue') h += L('M-34 -44 Q0 -58 34 -44', 9) + P('M4 -50 C4 -10 40 -8 34 -46Z', '#ff7d8c', 7);
  else h += L('M-40 -44 q13 -14 26 0 t26 0 t26 0', 9);
  h += P('M0 -88 C-26 -96 -66 -82 -74 -56 C-46 -70 -22 -62 0 -72 C22 -62 46 -70 74 -56 C66 -82 26 -96 0 -88Z', '#e2762b', 8);
  if (a.bump) h += E(20, -330, 40, 38, '#ff8d86', 9) + L('M8 -344 q12 -10 24 0', 6, '#fff');
  if (a.sweat) for (const [x, y, k] of [[-178, -300, 1], [180, -276, 1.1], [168, -350, .8]]) h += g(x, y, k, 0, P('M0 -24 C16 0 18 20 0 22 C-18 20 -16 0 0 -24Z', '#8ed8ff', 6));
  s += g(0, -590 + a.hy, 1, a.head, h);
  if (a.armsFront) s += arms;
  return s;
}

const TS = '#f3b48a', TSD = '#cf8558';
const T0 = { aL: [-440, -740, -330, -560], aR: [440, -740, 330, -560], gLr: 0, gRr: 0, head: 0 };
const mixt = (a, b, k) => { const A = { ...T0, ...a }, B = { ...T0, ...b }, o = { ...a, ...b }; for (const q in T0) o[q] = mixv(A[q], B[q], k); return o; };
function titan(o = {}) {
  const a = { ...T0, grin: 1, belt: 1, ...o };
  let s = '';
  for (const d of [-1, 1]) s += limb(`M${d * 78} -330 L${d * 104} -60`, 92, TS) + g(d * 108, 0, 1, 0, P('M-54 -120 L54 -120 L58 -20 L96 -4 L96 24 L-58 24Z', '#5b2a86') + L('M-30 -92 L34 -92 M-30 -66 L34 -66 M-30 -40 L34 -40', 7, '#fff'), d);
  s += P('M-172 -470 L172 -470 L206 -228 L22 -228 L0 -300 L-22 -228 L-206 -228Z', '#7b3fb8') + L('M-170 -440 L-196 -240 M170 -440 L196 -240', 16, GOLD);
  s += limb(`M-300 -900 Q${a.aL.join(' ')}`, 146, TS) + limb(`M300 -900 Q${a.aR.join(' ')}`, 146, TS);
  s += P('M-120 -1050 C-250 -1060 -390 -1010 -392 -900 C-380 -760 -230 -620 -176 -450 L176 -450 C230 -620 380 -760 392 -900 C390 -1010 250 -1060 120 -1050Z', TS);
  s += L('M0 -930 L0 -500 M-230 -820 C-150 -760 -50 -770 0 -810 C50 -770 150 -760 230 -820', 9, TSD);
  for (const y of [-720, -650, -580]) for (const d of [-1, 1]) s += `<rect x="${d < 0 ? -96 : 16}" y="${y}" width="80" height="54" rx="16" fill="none" stroke="${TSD}" stroke-width="8"/>`;
  if (a.belt) s += P('M-184 -500 L184 -500 L180 -436 L-180 -436Z', '#3a2030') + E(0, -468, 82, 58, GOLD) + T(0, -448, 58, 'KO', { f: 'Luckiest Guy' }) + E(-134, -468, 24, 24, GOLD, 7) + E(134, -468, 24, 24, GOLD, 7);
  s += glove(a.aL[2], a.aL[3], 1.95, a.gLr, '#2b2140', -1) + glove(a.aR[2], a.aR[3], 1.95, a.gRr, '#2b2140', 1);
  // small head on a big neck: that is the joke silhouette
  let h = P('M-96 10 C-84 -40 84 -40 96 10 L120 60 L-120 60Z', TS);
  h += P('M-92 -140 C-92 -226 92 -226 92 -140 L104 -50 C100 6 50 24 0 24 C-50 24 -100 6 -104 -50Z', TS);
  h += P('M-94 -128 C-102 -176 -100 -204 -96 -214 L-70 -204 L-46 -220 L-16 -206 L14 -222 L44 -206 L72 -218 L96 -208 C102 -190 100 -160 94 -128 C50 -166 -50 -166 -94 -128Z', '#f2c230');
  h += L('M-74 -122 L-18 -100 M74 -122 L18 -100', 16);
  h += `<circle cx="-42" cy="-84" r="11" fill="${INK}"/><circle cx="42" cy="-84" r="11" fill="${INK}"/>`;
  h += L('M0 -84 L-14 -54 L12 -50', 8, TSD);
  h += a.grin ? P('M-52 -32 L52 -32 C50 6 -50 6 -52 -32Z', '#fff', 8) + L('M-26 -30 V-4 M0 -30 V0 M26 -30 V-4', 5) : L('M-40 -18 L40 -18', 10);
  h += L('M62 -126 L46 -60', 7, '#8a3b33');
  s += g(0, -1040, 1.12, a.head || 0, h);
  return s;
}

const star = (x, y, r1, r2, n, fill, rot = 0, sw = 10) => {
  let d = ''; for (let i = 0; i < n * 2; i++) { const r = i % 2 ? r2 : r1, t = Math.PI * i / n + rot; d += (i ? 'L' : 'M') + (x + r * Math.cos(t)).toFixed(1) + ' ' + (y + r * Math.sin(t)).toFixed(1); } return P(d + 'Z', fill, sw);
};
const rays = (cx, cy, c, n = 18) => { let d = ''; for (let i = 0; i < n; i++) { const a = i / n * 2 * Math.PI, b = a + Math.PI / n; d += `M${cx} ${cy}L${cx + 2400 * Math.cos(a)} ${cy + 2400 * Math.sin(a)}L${cx + 2400 * Math.cos(b)} ${cy + 2400 * Math.sin(b)}Z`; } return `<path d="${d}" fill="${c}"/>`; };
const jar = (x, y, s, r, lid = 1, top = '') => g(x, y, s, r, P('M-60 -120 L60 -120 C78 -100 80 -80 80 -60 L80 60 C80 80 66 84 50 84 L-50 84 C-66 84 -80 80 -80 60 L-80 -60 C-80 -80 -78 -100 -60 -120Z', '#cdeFA8') +
  [[-36, 10, -8], [6, 20, 5], [42, 4, 12]].map(([a, b, c]) => g(a, b, 1, c, E(0, 0, 19, 54, '#5aa12f', 7) + L('M-6 -26 v2 M5 -4 v2 M-5 18 v2', 7, '#3b7a1c'))).join('') +
  R(-64, -34, 128, 54, 6, '#fff', 7) + T(0, 3, 27, 'PICKLES') + L('M-62 -84 L-62 40', 8, '#ffffffaa') + (lid ? R(-70, -158, 140, 42, 10, RED) : '') + top);

// fighting-game bars: survival chance for Norm, and the countdown
function hud(o = {}) {
  const pct = o.pct ?? 0, days = o.days ?? 10, b = o.bar ?? 1, w = o.watch === undefined ? [866, 288, 1, 4] : o.watch;
  return (b <= 0 ? '' : g(384, 288, b, 0, R(-320, -52, 640, 104, 24, INK, 0) + T(-294, -12, 32, 'NORM’S SURVIVAL CHANCE', { a: 'start', c: '#fff', ls: 1 }) + R(-296, 2, 470, 32, 12, '#4b3b52', 0) + (pct > 0 ? `<rect x="-296" y="2" width="${4.7 * pct}" height="32" rx="12" fill="${pct > 50 ? '#48c774' : pct > 25 ? GOLD : RED}"/>` : '') + T(296, 36, 50, pct + '%', { a: 'end', c: '#ff6a5e' }))) +
    (w ? g(...w, P('M-20 -92 C-20 -122 20 -122 20 -92Z', '#d99a16', 8) + E(0, 0, 92, 92, GOLD, 11) + E(0, 0, 70, 70, CREAM, 6) + T(0, 18, 74, days, { f: 'Luckiest Guy' }) + T(0, 46, 25, 'DAYS')) : '');
}
function caption(lines, y = 1440) { // [["word", highlight?], ...] per line
  return lines.map((ln, i) => `<text x="540" y="${y + i * 98}" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="88" stroke="${INK}" stroke-width="24" paint-order="stroke" stroke-linejoin="round" xml:space="preserve">${ln.map(([w, hi]) => `<tspan fill="${hi ? GOLD : '#fff'}">${w}</tspan>`).join(' ')}</text>`).join('');
}

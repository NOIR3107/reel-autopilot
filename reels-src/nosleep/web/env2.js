// Props for "What if you never slept?": bedroom, clock, bed, desk + laptop, coffee, calendar, brain, street sign,
// lab cage + rat, thought bubble, Zzz. Same ink-outline, bright flat style as env.js.
function drawRoom(ctx, wall = '#5b7fd6', floor = '#c98a52', fy = 1300) {
  ctx.fillStyle = wall; ctx.fillRect(-600, -600, 2400, fy + 600);
  // wallpaper stripes
  ctx.save(); ctx.globalAlpha = .08; ctx.fillStyle = '#fff'; for (let x = -600; x < 1800; x += 90) ctx.fillRect(x, -600, 30, fy + 600); ctx.restore();
  ctx.fillStyle = '#e9e2d3'; ctx.fillRect(-600, fy - 40, 2400, 40); line(ctx, -600, fy - 40, 1800, fy - 40, 6);
  ctx.fillStyle = floor; ctx.fillRect(-600, fy, 2400, 1400);
  ctx.save(); ctx.globalAlpha = .14; for (let x = -600; x < 1800; x += 140) line(ctx, x, fy, x - 60, 2600, 4, '#5a3418'); ctx.restore();
  line(ctx, -600, fy, 1800, fy, 6);
}
function drawWindow(ctx, x, y, w, h, night = 1, t = 0) {
  rrect(ctx, x - 14, y - 14, w + 28, h + 28, 14); fillStroke(ctx, '#f3ead8', 6);
  const g = ctx.createLinearGradient(0, y, 0, y + h);
  g.addColorStop(0, mix('#3ea6ee', '#151a45', night)); g.addColorStop(1, mix('#c9ecfb', '#3b3f8f', night));
  ctx.fillStyle = g; ctx.fillRect(x, y, w, h);
  if (night > .5) {
    ctx.save(); ctx.beginPath(); ctx.rect(x, y, w, h); ctx.clip();
    circle(ctx, x + w * .7, y + h * .3, 46); ctx.fillStyle = '#fff4c8'; ctx.fill();
    circle(ctx, x + w * .7 + 22, y + h * .3 - 12, 42); ctx.fillStyle = mix('#3ea6ee', '#151a45', night); ctx.fill();
    const r = rng(9); for (let i = 0; i < 14; i++) { const a = .5 + .5 * Math.sin(t * 3 + i); star5(ctx, x + r() * w, y + r() * h * .8, 6 + r() * 5, 0, `rgba(255,240,180,${a})`); }
    ctx.restore();
  }
  line(ctx, x + w / 2, y, x + w / 2, y + h, 8, '#f3ead8'); line(ctx, x, y + h / 2, x + w, y + h / 2, 8, '#f3ead8');
  rrect(ctx, x, y, w, h, 2); ctx.lineWidth = 6; ctx.strokeStyle = INK; ctx.stroke();
}
function drawBed(ctx, x, y, s = 1, blanket = '#e0392f') {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  rrect(ctx, -330, -260, 40, 300, 10); fillStroke(ctx, '#8a5a34', 6); // headboard
  rrect(ctx, -300, -90, 620, 90, 18); fillStroke(ctx, '#f6f1e8', 6); // mattress
  rrect(ctx, -280, -150, 180, 80, 36); fillStroke(ctx, '#fff', 6); // pillow
  path(ctx, [[-120, -110], [330, -110], [340, 10], [-110, 10]]); fillStroke(ctx, blanket, 6);
  ctx.save(); ctx.globalAlpha = .18; for (let i = 0; i < 5; i++) line(ctx, -60 + i * 80, -100, -40 + i * 80, 0, 10, '#fff'); ctx.restore();
  rrect(ctx, -310, 0, 30, 70, 6); fillStroke(ctx, '#8a5a34', 6); rrect(ctx, 300, 0, 30, 70, 6); fillStroke(ctx, '#8a5a34', 6);
  ctx.restore();
}
function drawClock(ctx, x, y, r, hours, t = 0, col = '#f2b52a') {
  rrect(ctx, x - r * 1.3, y - r * .9, r * 2.6, r * 1.8, r * .3); fillStroke(ctx, col, 6);
  rrect(ctx, x - r * 1.05, y - r * .6, r * 2.1, r * 1.2, r * .15); fillStroke(ctx, '#1b1d24', 5);
  const h = Math.floor(hours) % 24, m = Math.floor((hours % 1) * 60);
  const blink = Math.floor(t * 2) % 2 ? ':' : ' ';
  text(ctx, `${String(h).padStart(2, '0')}${blink}${String(m).padStart(2, '0')}`, x, y + r * .25, r * .8, '#ff4b3a', null, 0, 'Poppins', 700);
}
function drawMug(ctx, x, y, s = 1, t = 0) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.beginPath(); ctx.arc(62, -55, 26, -1.2, 1.2); ctx.lineWidth = 14; ctx.strokeStyle = INK; ctx.stroke(); ctx.lineWidth = 6; ctx.strokeStyle = '#f6f1e8'; ctx.stroke();
  rrect(ctx, -55, -120, 115, 120, 16); fillStroke(ctx, '#f6f1e8', 6);
  ellipse(ctx, 2, -118, 52, 12); fillStroke(ctx, '#5a3418', 5);
  for (let i = 0; i < 3; i++) { const a = .5 + .5 * Math.sin(t * 2 + i); ctx.save(); ctx.globalAlpha = .6 * a; ctx.beginPath(); ctx.moveTo(-20 + i * 22, -135); ctx.bezierCurveTo(-35 + i * 22, -170, -5 + i * 22, -190, -20 + i * 22, -225 - a * 10); ctx.lineWidth = 7; ctx.strokeStyle = '#fff'; ctx.stroke(); ctx.restore(); }
  text(ctx, 'COFFEE', 2, -50, 22, INK, null, 0);
  ctx.restore();
}
function drawDesk(ctx, x, y, w = 700) {
  rrect(ctx, x - w / 2, y, w, 40, 8); fillStroke(ctx, '#a0673a', 6);
  rrect(ctx, x - w / 2 + 30, y + 40, 30, 300, 6); fillStroke(ctx, '#7d4f2b', 6);
  rrect(ctx, x + w / 2 - 60, y + 40, 30, 300, 6); fillStroke(ctx, '#7d4f2b', 6);
}
function drawLaptop(ctx, x, y, s = 1, glow = 1) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  path(ctx, [[-150, 0], [150, 0], [130, -190], [-130, -190]]); fillStroke(ctx, '#3a3f4b', 6);
  path(ctx, [[-125, -15], [125, -15], [108, -175], [-108, -175]]); ctx.fillStyle = mix('#6fd3ff', '#b6ecff', glow * .5); ctx.fill();
  for (let i = 0; i < 4; i++) { rrect(ctx, -90, -150 + i * 30, 110 + (i % 2) * 60, 10, 5); ctx.fillStyle = 'rgba(30,60,90,.45)'; ctx.fill(); }
  rrect(ctx, -180, 0, 360, 22, 8); fillStroke(ctx, '#5a6070', 6);
  ctx.restore();
}
function drawCalendar(ctx, x, y, s, big, small = 'DAY', col = '#e0392f', flip = 0) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  rrect(ctx, -120, -140, 240, 280, 22); fillStroke(ctx, '#f6f1e8', 7);
  rrect(ctx, -120, -140, 240, 80, 22); fillStroke(ctx, col, 7);
  text(ctx, small, 0, -84, 44, '#fff', null, 0);
  ctx.save(); ctx.scale(1, 1 - flip * .9); text(ctx, String(big), 0, 70, 150, INK, null, 0); ctx.restore();
  for (const rx of [-60, 60]) { rrect(ctx, rx - 10, -165, 20, 50, 8); fillStroke(ctx, '#9aa0a8', 5); }
  ctx.restore();
}
function drawBrain(ctx, x, y, r, col = '#f49ac1', t = 0, wobble = 0) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(Math.sin(t * 9) * wobble * .12);
  ctx.beginPath();
  const n = 9;
  for (let i = 0; i <= n; i++) { const a = Math.PI + (i / n) * Math.PI, rr = r * (1 + .08 * Math.sin(i * 2.7)); const px = Math.cos(a) * rr, py = Math.sin(a) * rr * .8; if (i === 0) ctx.moveTo(px, py); else ctx.quadraticCurveTo(Math.cos(a - .17) * rr * 1.15, Math.sin(a - .17) * rr * .9, px, py); }
  ctx.quadraticCurveTo(r * 1.05, r * .55, 0, r * .55); ctx.quadraticCurveTo(-r * 1.05, r * .55, -r, 0);
  fillStroke(ctx, col, 7);
  ctx.save(); ctx.lineWidth = 6; ctx.strokeStyle = 'rgba(150,40,90,.55)';
  ctx.beginPath(); ctx.moveTo(0, -r * .75); ctx.lineTo(0, r * .5); ctx.stroke();
  for (const sx of [-1, 1]) { ctx.beginPath(); ctx.moveTo(sx * r * .2, -r * .45); ctx.bezierCurveTo(sx * r * .6, -r * .5, sx * r * .4, -r * .1, sx * r * .75, -r * .05); ctx.stroke(); ctx.beginPath(); ctx.moveTo(sx * r * .25, r * .15); ctx.bezierCurveTo(sx * r * .55, 0, sx * r * .5, r * .35, sx * r * .8, r * .3); ctx.stroke(); }
  ctx.restore(); ctx.restore();
}
function drawStreetSign(ctx, x, y, s = 1, alive = 0, t = 0) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  rrect(ctx, -14, -520, 28, 520, 8); fillStroke(ctx, '#9aa0a8', 6);
  ctx.save(); ctx.translate(0, -560); ctx.rotate(Math.sin(t * 4) * alive * .08);
  rrect(ctx, -200, -60, 400, 120, 16); fillStroke(ctx, '#2f9a5b', 7);
  rrect(ctx, -185, -45, 370, 90, 10); ctx.lineWidth = 5; ctx.strokeStyle = '#fff'; ctx.stroke();
  text(ctx, 'MAIN ST', 0, 20, 58, '#fff', null, 0);
  if (alive > 0) { // the hallucination: the sign grows a face and waves
    ctx.globalAlpha = alive;
    for (const ex of [-70, 70]) { circle(ctx, ex, -105, 30); fillStroke(ctx, '#fff', 6); circle(ctx, ex + 6, -100, 12); ctx.fillStyle = INK; ctx.fill(); }
    ctx.beginPath(); ctx.arc(0, 75, 60, .2, Math.PI - .2); ctx.lineWidth = 9; ctx.strokeStyle = INK; ctx.stroke();
    const wv = Math.sin(t * 8) * .5;
    line(ctx, 200, 0, 300, -90 + wv * 40, 14); circle(ctx, 300, -90 + wv * 40, 22); fillStroke(ctx, HEAD, 6);
  }
  ctx.restore(); ctx.restore();
}
function drawCage(ctx, x, y, w, h, dim = 0) {
  rrect(ctx, x - w / 2, y - h, w, h, 18); ctx.fillStyle = `rgba(200,230,255,${.25 * (1 - dim)})`; ctx.fill();
  for (let i = 0; i <= 10; i++) line(ctx, x - w / 2 + (i * w) / 10, y - h, x - w / 2 + (i * w) / 10, y, 5, '#7b8490');
  rrect(ctx, x - w / 2, y - h, w, h, 18); ctx.lineWidth = 7; ctx.strokeStyle = INK; ctx.stroke();
  rrect(ctx, x - w / 2 - 20, y, w + 40, 30, 8); fillStroke(ctx, '#c9ced6', 6);
}
function drawRat(ctx, x, y, s = 1, t = 0, eyes = 'wide') {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.beginPath(); ctx.moveTo(-120, -20); ctx.bezierCurveTo(-220, -10, -230, -90, -170, -100); ctx.lineWidth = 8; ctx.strokeStyle = '#f2a6b8'; ctx.stroke();
  ellipse(ctx, -40, -50, 110, 60); fillStroke(ctx, '#e8e2dc', 7);
  ellipse(ctx, 70, -70, 70, 50, -.2); fillStroke(ctx, '#e8e2dc', 7);
  circle(ctx, 40, -125, 30); fillStroke(ctx, '#f2a6b8', 6);
  circle(ctx, 138, -66, 12); fillStroke(ctx, '#f27a96', 4);
  if (eyes === 'spiral') { ctx.beginPath(); for (let a = 0; a < 12; a += .3) ctx.lineTo(90 + Math.cos(a + t * 8) * a * 1.4, -85 + Math.sin(a + t * 8) * a * 1.4); ctx.lineWidth = 4; ctx.strokeStyle = INK; ctx.stroke(); }
  else { circle(ctx, 90, -85, 16); fillStroke(ctx, '#fff', 4); circle(ctx, 94, -84, 7); ctx.fillStyle = INK; ctx.fill(); }
  for (const lx of [-90, 0]) line(ctx, lx, 0, lx - 10, 18, 9);
  ctx.restore();
}
function drawBubble(ctx, x, y, w, h, tailX, tailY) {
  for (const [k, r] of [[.25, 14], [.5, 22]]) { circle(ctx, lerp(tailX, x, k), lerp(tailY, y + h / 2, k), r); fillStroke(ctx, '#fff', 6); }
  ctx.beginPath(); const n = 12;
  for (let i = 0; i <= n; i++) { const a = (i / n) * TAU; const px = x + Math.cos(a) * w / 2, py = y + Math.sin(a) * h / 2; ctx.arc(px, py, Math.min(w, h) * .2, 0, TAU); }
  ctx.fillStyle = '#fff'; ctx.fill(); ellipse(ctx, x, y, w / 2, h / 2); ctx.fill();
  ctx.lineWidth = 6; ctx.strokeStyle = INK; ellipse(ctx, x, y, w / 2 + 4, h / 2 + 4); ctx.stroke();
}
function drawZzz(ctx, x, y, t, a = 1) {
  for (let i = 0; i < 3; i++) { const k = (t * .7 + i / 3) % 1; ctx.save(); ctx.globalAlpha = a * (1 - k); text(ctx, 'Z', x + k * 80 + i * 10, y - k * 160, 50 + i * 16, '#fff', INK, 8); ctx.restore(); }
}
function drawBlob(ctx, x, y, r, col, t, seed) { // hallucination creature
  ctx.beginPath(); const n = 10;
  for (let i = 0; i <= n; i++) { const a = (i / n) * TAU, rr = r * (1 + .18 * Math.sin(t * 3 + i * 1.7 + seed)); const px = x + Math.cos(a) * rr, py = y + Math.sin(a) * rr; i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); }
  fillStroke(ctx, col, 6);
  for (const ex of [-.3, .3]) { circle(ctx, x + ex * r, y - r * .15, r * .22); fillStroke(ctx, '#fff', 4); circle(ctx, x + ex * r + 4, y - r * .12, r * .1); ctx.fillStyle = INK; ctx.fill(); }
  ctx.beginPath(); ctx.arc(x, y + r * .2, r * .3, .2, Math.PI - .2); ctx.lineWidth = 6; ctx.strokeStyle = INK; ctx.stroke();
}

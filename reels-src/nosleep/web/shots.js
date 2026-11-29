// "What if you never slept again?" Shot list, timed to audio/words_ref.json (seconds of the voiceover).
const ME = { cols: PAL.blue };
const RANDY = { cols: PAL.yellow, hat: 'bandana', hatCol: '#e0392f', dotCol: '#fff' };
const C = (base, extra) => Object.assign({}, base, extra);
const handheld = (t, a = 4) => shake(t * .35, a, 1, 2);
const walkLegs = (t, sp = 9, amp = .55) => ({ L: [Math.sin(t * sp) * amp + .05, -Math.max(0, Math.sin(t * sp + 1)) * .7], R: [-Math.sin(t * sp) * amp + .05, -Math.max(0, -Math.sin(t * sp + 1)) * .7] });
const camOf = (t, lt, z0 = 1, zk = .03, y = 960) => { const hh = handheld(t, 3); return { x: 540 + hh[0], y: y + hh[1], z: z0 + lt * zk, r: Math.sin(t * .5) * .005 }; };
const flash = (ctx, a, col = '#fff') => { if (a <= 0) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = clamp(a); ctx.fillStyle = col; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const badge = (ctx, str, x, y, size, col, pop = 1) => { if (pop <= 0) return; ctx.save(); ctx.translate(x, y); ctx.scale(pop, pop); ctx.rotate(-.05); const w = str.length * size * .62 + 60; rrect(ctx, -w / 2, -size * .75, w, size * 1.5, size * .4); fillStroke(ctx, col, 7); text(ctx, str, 0, 4, size, '#fff', INK, 0); ctx.restore(); };

const SHOTS = [];
// A: hook. 3 AM, wide awake in bed, the clock blinking
SHOTS.push({ start: 0, end: 1.73, tr: 'whip', draw(ctx, lt, t) {
  const cam = camOf(t, lt, 1.05, .06);
  applyCam(ctx, cam, .3); drawRoom(ctx, '#3b4aa8', '#7a5233', 1380); drawWindow(ctx, 600, 330, 330, 360, 1, t);
  applyCam(ctx, cam, 1);
  drawStick(ctx, C(ME, { x: 330, y: 1380, s: 640, shadow: false, arms: { L: [.2, -.1], R: [.2, -.1] },
    face: { eyes: 'wide', look: [Math.sin(t * 2.4) * .8, -.2], mouth: 'flat', browUp: 1 } }));
  drawBed(ctx, 470, 1420, 1.25, '#e0392f');
  rrect(ctx, 760, 1210, 240, 170, 14); fillStroke(ctx, '#8a5a34', 6);
  drawClock(ctx, 880, 1120, 85, 3 + Math.floor(lt * 3) / 60, t, '#f2b52a');
} });
// B: "most people think you'd just feel tired": yawning with coffee
SHOTS.push({ start: 1.73, end: 3.93, tr: 'cut', draw(ctx, lt, t) {
  const cam = camOf(t, lt, 1.0, .04);
  applyCam(ctx, cam, .3); drawRoom(ctx, '#f2b52a', '#c98a52', 1360); drawWindow(ctx, 120, 330, 300, 330, 0, t);
  applyCam(ctx, cam, 1);
  const yawn = kf(lt, [[.4, 0], [.8, 1], [1.6, 1], [1.9, 0]]);
  drawStick(ctx, C(ME, { x: 520, y: 1560, s: 820, bob: Math.sin(t * 2) * .004, headTilt: -.1 * yawn,
    arms: { L: [2.6 * yawn + .3 * (1 - yawn), .3], R: [1.3, -1.9] },
    face: { eyes: 'half', blink: .3 + yawn * .4, mouth: yawn > .4 ? 'o' : 'flat', look: [0, .3] } }));
  drawMug(ctx, 820, 1035, 1.1, t);
  drawZzz(ctx, 760, 520, t, .9);
} });
// C: "but your body has other plans": the brain pops up, alarm red
SHOTS.push({ start: 3.93, end: 5.74, tr: 'whip', draw(ctx, lt, t) {
  const cam = camOf(t, lt, 1.0, .08);
  const alarm = Math.floor(t * 6) % 2;
  applyCam(ctx, cam, .2); drawSky(ctx, alarm ? '#ff6b5a' : '#ffb347', '#ffe0a8');
  applyCam(ctx, cam, .4); burst(ctx, 540, 640, 620 + Math.sin(t * 5) * 30, 16, 'rgba(255,255,255,.25)', 4, .5);
  applyCam(ctx, cam, 1);
  drawStick(ctx, C(ME, { x: 540, y: 2050, s: 1300, shadow: false, face: { eyes: 'wide', mouth: 'teeth', browUp: 1 } }));
  const up = kf(lt, [[.15, 0], [.55, 1, backOut]]);
  drawBrain(ctx, 540, lerp(1000, 560, up), 210 * up + 1, '#f49ac1', t, 1);
  if (up > .9) { for (const [x, y] of [[250, 430], [830, 420]]) text(ctx, '!', x, y + Math.sin(t * 12) * 8, 140, '#fff', INK, 14); }
  flash(ctx, kf(lt, [[.5, 0], [.56, .5], [.8, 0]]));
} });
// D: 24 hours awake = like you've been drinking. Wobbly walk, stars round the head
SHOTS.push({ start: 5.74, end: 9.78, tr: 'whip', draw(ctx, lt, t) {
  const cam = camOf(t, lt, 1.0, .03);
  applyCam(ctx, cam, .08); drawSky(ctx, '#3ea6ee', '#c9ecfb');
  applyCam(ctx, cam, .15); drawCloud(ctx, 200 + t * 8, 300, 110, 1); drawCloud(ctx, 850 + t * 5, 200, 80, 2);
  applyCam(ctx, cam, .5); ctx.fillStyle = '#7cc95a'; ctx.fillRect(-600, 1150, 2400, 300); line(ctx, -600, 1150, 1800, 1150, 6);
  applyCam(ctx, cam, 1); ctx.fillStyle = '#c4c9cf'; ctx.fillRect(-600, 1300, 2400, 1000); line(ctx, -600, 1300, 1800, 1300, 6);
  const sway = Math.sin(t * 3.2) * .22, px = 520 + Math.sin(t * 1.6) * 90;
  drawStick(ctx, C(ME, { x: px, y: 1640, s: 760, lean: sway, legs: walkLegs(t, 5, .5), arms: { L: [1.4 + Math.sin(t * 4) * .5, .4], R: [1.6 - Math.sin(t * 4) * .5, .4] },
    face: { eyes: 'spiral', mouth: 'grin' } }));
  const hx = px + Math.sin(sway) * 650, hy = 1640 - 760 * .9;
  for (let i = 0; i < 4; i++) { const a = t * 4 + i * TAU / 4; star5(ctx, hx + Math.cos(a) * 190, hy - 120 + Math.sin(a) * 50, 30, a, '#ffe14d'); }
  badge(ctx, '24 HRS AWAKE', 540, 330, 70, '#e0392f', kf(lt, [[.3, 0], [.6, 1, backOut]]));
  badge(ctx, '= TIPSY BRAIN', 540, 470, 56, '#7a4bc4', kf(lt, [[2.0, 0], [2.35, 1, backOut]]));
} });
// E: day 2, microsleeps. Desk, head nods, jolts awake
SHOTS.push({ start: 9.78, end: 14.34, tr: 'whip', draw(ctx, lt, t) {
  const cam = camOf(t, lt, 1.0, .035);
  applyCam(ctx, cam, .3); drawRoom(ctx, '#2f9a8a', '#a0673a', 1330);
  drawCalendar(ctx, 840, 430, .9, 2, 'DAY', '#e0392f');
  applyCam(ctx, cam, 1);
  const nod1 = kf(lt, [[1.9, 0], [2.3, 1], [2.55, 1], [2.62, 0, easeOut]]), nod2 = kf(lt, [[3.3, 0], [3.6, 1], [3.75, 1], [3.8, 0, easeOut]]);
  const nod = Math.max(nod1, nod2), jolt = (lt > 2.6 && lt < 2.9) || (lt > 3.8 && lt < 4.1);
  drawStick(ctx, C(ME, { x: 330, y: 1640, s: 760, headTilt: nod * .5, lean: nod * .12, bob: jolt ? -.02 : 0,
    arms: { L: [1.2, -1.0], R: [1.25, -1.0] }, face: { eyes: jolt ? 'wide' : nod > .5 ? 'happy' : 'half', blink: nod > .5 ? 1 : .35, mouth: jolt ? 'o' : 'flat', browUp: jolt ? 1 : 0 } }));
  drawDesk(ctx, 640, 1150, 620); drawLaptop(ctx, 780, 1150, .85, 1); drawMug(ctx, 930, 1150, .6, t);
  if (nod > .5) drawZzz(ctx, 470, 700, t * 2, 1);
  if (jolt) { burst(ctx, 230, 560, 80, 10, '#ffe14d', 3); text(ctx, '!', 230, 570, 90, INK); }
} });
// F: day 3, mood crashes, memory slips: grumpy, things fall out of the thought bubble
SHOTS.push({ start: 14.34, end: 17.67, tr: 'whip', draw(ctx, lt, t) {
  const cam = camOf(t, lt, 1.0, .04);
  applyCam(ctx, cam, .3); drawRoom(ctx, '#6b6f8f', '#8a6a52', 1360);
  drawCalendar(ctx, 190, 420, .8, 3, 'DAY', '#7a4bc4');
  applyCam(ctx, cam, 1);
  drawCloud(ctx, 520, 430, 110, 7); for (let i = 0; i < 9; i++) { const k = (t * 1.6 + i / 9) % 1; line(ctx, 430 + i * 22, 520 + k * 240, 422 + i * 22, 550 + k * 240, 6, '#5aa9e6'); }
  drawStick(ctx, C(ME, { x: 470, y: 1640, s: 800, arms: { L: [.9, -2.2], R: [.9, -2.2] }, face: { eyes: 'squint', mouth: 'frown', browAng: .5 } }));
  drawBubble(ctx, 810, 800, 300, 230, 690, 920);
  ['KEYS', 'NAME?', 'WHY?'].forEach((s, i) => { const drop = kf(lt, [[1.6 + i * .35, 0], [2.2 + i * .35, 1, easeIn]]); ctx.save(); ctx.globalAlpha = 1 - drop * .9; text(ctx, s, 810, 745 + i * 55 + drop * 500, 44, INK, null, 0); ctx.restore(); });
} });
// G: day 4, seeing things. Dark room, creatures appear
SHOTS.push({ start: 17.67, end: 20.15, tr: 'whip', draw(ctx, lt, t) {
  const cam = camOf(t, lt, 1.0, .06);
  applyCam(ctx, cam, .3); drawRoom(ctx, '#2a2050', '#3a2a40', 1360);
  drawCalendar(ctx, 880, 400, .75, 4, 'DAY', '#3fa35b');
  applyCam(ctx, cam, 1);
  const blobs = [[200, 620, 90, '#7a4bc4', .3], [880, 760, 70, '#3fa35b', .7], [230, 1000, 60, '#e0392f', 1.1], [860, 1060, 85, '#2f63c9', 1.4]];
  blobs.forEach(([x, y, r, c, at], i) => { const a = kf(lt, [[at, 0], [at + .3, 1, backOut]]); if (a > 0) drawBlob(ctx, x + Math.sin(t * 2 + i) * 20, y + Math.cos(t * 1.7 + i) * 15, r * a, c, t, i); });
  drawStick(ctx, C(ME, { x: 560, y: 1660, s: 780, arms: { L: [2.4, .6], R: [2.4, .6] }, legs: { L: [.25, -.08], R: [.25, -.08] }, bob: Math.sin(t * 30) * .003,
    face: { eyes: 'wide', look: [Math.sin(t * 5), -.3], mouth: 'teeth', browUp: 1 } }));
  sweat(ctx, 700, 820, 1.6, 1);
} });
// H: 1964, Randy Gardner, 11 days. Retro room, the calendar flips to 11
SHOTS.push({ start: 20.15, end: 26.11, tr: 'whip', draw(ctx, lt, t) {
  const cam = camOf(t, lt, 1.0, .025);
  applyCam(ctx, cam, .3); drawRoom(ctx, '#d98a3a', '#7d4f2b', 1360);
  rrect(ctx, 760, 900, 260, 220, 20); fillStroke(ctx, '#8a5a34', 6); rrect(ctx, 785, 925, 170, 150, 18); fillStroke(ctx, '#9cc9b4', 6);
  line(ctx, 840, 900, 800, 820, 5); line(ctx, 880, 900, 930, 820, 5);
  applyCam(ctx, cam, 1);
  badge(ctx, '1964', 540, 330, 110, '#e0392f', kf(lt, [[.1, 0], [.45, 1, backOut]]));
  const day = Math.max(1, Math.min(11, 1 + Math.floor(Math.max(0, lt - 2.6) * 3.2)));
  drawCalendar(ctx, 300, 760, 1.0, day, 'DAY', '#2f63c9');
  drawStick(ctx, C(RANDY, { x: 650, y: 1660, s: 760, arms: { L: [.4, -.1], R: [2.7, .3] }, face: { eyes: day > 8 ? 'half' : 'normal', mouth: day >= 11 ? 'grin' : 'smile', blink: day > 8 ? .35 : 0 } }));
  if (day >= 11) badge(ctx, '264 HOURS', 540, 480, 64, '#3fa35b', kf(lt, [[5.4, 0], [5.65, 1, backOut]]));
} });
// I: he thought a street sign was a person
SHOTS.push({ start: 26.11, end: 28.73, tr: 'whip', draw(ctx, lt, t) {
  const cam = camOf(t, lt, 1.0, .05);
  applyCam(ctx, cam, .08); drawSky(ctx, '#3ea6ee', '#c9ecfb');
  applyCam(ctx, cam, .15); drawCloud(ctx, 300, 300, 100, 3);
  applyCam(ctx, cam, 1); ctx.fillStyle = '#c4c9cf'; ctx.fillRect(-600, 1300, 2400, 1000); line(ctx, -600, 1300, 1800, 1300, 6);
  const alive = kf(lt, [[.9, 0], [1.3, 1]]);
  drawStreetSign(ctx, 740, 1360, 1.05, alive, t);
  drawStick(ctx, C(RANDY, { x: 260, y: 1650, s: 700, arms: { L: [.4, -.1], R: [2.6 + Math.sin(t * 8) * .3, .3] }, face: { eyes: 'half', blink: .3, mouth: 'smile', look: [1, -.3] } }));
  if (alive > .5) text(ctx, 'hi!', 340, 700, 70, '#fff', INK, 10);
} });
// J: lab rats kept awake didn't make it past a few weeks
SHOTS.push({ start: 28.73, end: 32.21, tr: 'whip', draw(ctx, lt, t) {
  const cam = camOf(t, lt, 1.0, .04);
  applyCam(ctx, cam, .3); drawRoom(ctx, '#d8eef0', '#9aa6ad', 1360);
  applyCam(ctx, cam, 1);
  const dim = kf(lt, [[2.6, 0], [3.3, 1]]);
  rrect(ctx, 160, 1170, 760, 30, 8); fillStroke(ctx, '#c9ced6', 6);
  drawCage(ctx, 540, 1170, 620, 520, dim);
  drawRat(ctx, 520, 1160, 1.3, t, lt > 1.2 ? 'spiral' : 'wide');
  drawCalendar(ctx, 870, 420, .75, Math.min(3, 1 + Math.floor(lt * 1.1)), 'WEEK', '#2a3f8f');
  darkness(ctx, dim * .65);
} });
// K: so what happens to a human past day 11? Dark, glowing eyes, DAY 12?
SHOTS.push({ start: 32.21, end: 35.37, tr: 'cut', draw(ctx, lt, t) {
  const cam = camOf(t, lt, 1.0, .07);
  applyCam(ctx, cam, .3); ctx.fillStyle = '#0b0a16'; ctx.fillRect(-600, -600, 2400, 3200);
  applyCam(ctx, cam, 1);
  drawStick(ctx, C(ME, { x: 540, y: 1750, s: 900, sil: '#05040a', eyesGlow: true, face: { eyes: 'wide' } }));
  const g = Math.floor(t * 14) % 5 === 0 ? 12 : 0;
  text(ctx, 'DAY 12?', 540 + g, 480, 170, '#e0392f', INK, 14);
  for (let i = 0; i < 5; i++) { ctx.save(); ctx.globalAlpha = .4 + .6 * Math.abs(Math.sin(t * 2 + i)); text(ctx, '?', 140 + i * 200, 700 + Math.sin(t * 3 + i) * 30, 90, '#fff', INK, 10); ctx.restore(); }
} });
// L: follow for part two
SHOTS.push({ start: 35.37, end: 37.4, tr: 'cut', draw(ctx, lt, t) {
  const cam = camOf(t, lt, 1.0, .05);
  applyCam(ctx, cam, .2); drawSky(ctx, '#7a4bc4', '#f49ac1');
  applyCam(ctx, cam, .5); burst(ctx, 540, 700, 900, 18, 'rgba(255,255,255,.18)', 6, .5);
  applyCam(ctx, cam, 1);
  const p = kf(lt, [[0, .4], [.3, 1, backOut]]);
  ctx.save(); ctx.translate(540, 560); ctx.scale(p, p); text(ctx, 'PART 2', 0, 0, 190, '#ffe14d', INK, 18); ctx.restore();
  const b = kf(lt, [[.5, 0], [.8, 1, backOut]]), tap = lt > 1.25 && lt < 1.45 ? .9 : 1, done = lt > 1.3;
  if (b > 0) { ctx.save(); ctx.translate(540, 820); ctx.scale(b * tap, b * tap); rrect(ctx, -230, -70, 460, 140, 40); fillStroke(ctx, done ? '#3a3f4b' : '#2f8cff', 8); text(ctx, done ? 'Following' : 'Follow', 0, 6, 72, '#fff', INK, 0); ctx.restore(); }
  drawStick(ctx, C(ME, { x: 300, y: 1700, s: 700, arms: { L: [.4, -.1], R: [2.0, -.2] }, face: { eyes: 'happy', mouth: 'grin' } }));
} });

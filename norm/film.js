// Day 1 film: frame(t) returns the whole picture at second t. TL (timeline.js) holds when every word is said.
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), lerp = (a, b, k) => a + (b - a) * k;
const seg = (t, a, b) => cl((t - a) / (b - a)), eio = (k) => k * k * (3 - 2 * k), out = (k) => 1 - (1 - k) ** 3, inn = (k) => k * k * k;
const back = (k) => { const c = 1.9; return 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2; };
const popk = (t, a, d = .26) => t < a ? 0 : back(cl((t - a) / d));               // 0 -> overshoot -> 1
const osc = (t, f, p = 0) => Math.sin(2 * Math.PI * f * t + p);
const shake = (t, a, amp, d = .45) => { if (t < a || t > a + d) return [0, 0]; const k = amp * (1 - (t - a) / d) ** 2; return [k * Math.sin((t - a) * 95), k * Math.cos((t - a) * 78)]; };
const cam = (z, cx, cy, inner, r = 0, sh = [0, 0]) => { const m = Math.max(Math.abs(sh[0]) / 540, Math.abs(sh[1]) / 960); z = Math.max(z, 1 + m) + m * .25; const hx = (540 + Math.abs(sh[0])) / z, hy = (960 + Math.abs(sh[1])) / z; cx = cl(cx, hx, 1080 - hx); cy = cl(cy, hy, 1920 - hy); return `<g transform="translate(${540 + sh[0]} ${960 + sh[1]}) rotate(${r}) scale(${z}) translate(${-cx} ${-cy})">${inner}</g>`; };
const at = (x, y, s, inner, r = 0) => s <= 0 ? '' : g(x, y, s, r, inner);
const blink = (t) => (t % 2.3) < .11;
const wd = (i, w, n = 0) => TL.lines[i].words.filter(([q]) => q.toLowerCase().replace(/[^a-z0-9]/g, '') === w)[n][1];
const S = (i) => TL.lines[i].t, En = (i) => TL.lines[i].t + TL.lines[i].sec;
const talk = (t, i) => t >= S(i) && t <= En(i) ? { mouth: 'talk', jaw: .35 + .65 * Math.abs(osc(t, 4.3)) } : {};
const confetti = (t, a, n = 46, y0 = 560) => { if (t < a) return ''; let s = '', q = t - a; for (let i = 0; i < n; i++) { const r = (k) => { const v = Math.sin(i * 91.7 + k * 47.3) * 43758.5; return v - Math.floor(v); }; const x = 540 + (r(1) - .5) * 1500 * out(cl(q * 1.4)) , y = y0 - 420 * r(2) * out(cl(q * 2)) + 620 * q * q * (.5 + r(3)); s += `<rect x="-13" y="-8" width="26" height="16" fill="${[RED, GOLD, '#4d8bff', '#48c774', '#fff'][i % 5]}" stroke="${INK}" stroke-width="4" transform="translate(${x} ${y}) rotate(${q * 400 * (r(4) - .5) + i * 40})"/>`; } return s; };
const stars = (x, y, t, n = 4, rx = 170) => { let s = ''; for (let i = 0; i < n; i++) { const a = t * 5 + i * 2 * Math.PI / n; s += star(x + rx * Math.cos(a), y + rx * .28 * Math.sin(a), 30, 13, 5, GOLD, t * 3, 7); } return s; };
const flash = (t, a, d = .1) => t >= a && t < a + d ? `<rect width="1080" height="1920" fill="#fff" opacity="${.85 * (1 - (t - a) / d)}"/>` : '';
const speed = (t, c = '#fff', n = 14, o = .5) => { let s = ''; for (let i = 0; i < n; i++) { const y = (i * 137 + 60) % 1900, x = 1300 - ((t * 5200 + i * 531) % 2600); s += `<rect x="${x}" y="${y}" width="${260 + i * 23 % 200}" height="${7 + i % 3 * 5}" rx="6" fill="${c}" opacity="${o}"/>`; } return s; };
const tapeTag = (x, y, r, t, w, size = 58) => g(x, y, 1, r, P(`M${-w} -40 l-10 16 l10 16 l-10 16 l10 16 l-6 16 H${w} l10 -16 l-10 -16 l10 -16 l-10 -16 l8 -16Z`, '#fff3b8', 6) + T(0, size * .36, size, t, { f: 'Permanent Marker' }));
const lid = (x, y, s, r) => g(x, y, s, r, R(-74, -26, 148, 52, 12, RED) + L('M-46 -24 V24 M-16 -24 V24 M16 -24 V24 M46 -24 V24', 6, '#b52a24'));
const shades = (y) => g(0, y, 1, 0, P('M-86 -24 H86 V-6 C84 34 22 38 12 -4 H-12 C-22 38 -84 34 -86 -6Z', INK, 6) + L('M-66 -10 l20 20 M30 -10 l20 20', 7, '#ffffff99'));
const jarBelt = P('M-88 30 H88 V66 H-88Z', '#3a2030', 7) + E(0, 48, 46, 34, GOLD, 7) + T(0, 60, 32, 'KO', { f: 'Luckiest Guy' });

// ---------- the scenes ----------
const HIT = .42; // the lid hits Norm; the reel opens on him straining for a few frames only
const FL = [
  // 0: the jar wins
  { a: 0, cy: (t) => t > wd(0, 'by') - .1 ? 1490 : t > .95 ? 1300 : t > HIT ? 1400 : 1560, draw(t) {
    const by = wd(0, 'by') - .1, down = 1.25;
    if (t < by) {
      const k = seg(t, HIT, down), fly = t >= HIT, sx = fly ? 0 : osc(t, 17) * 9, z = fly ? lerp(1.34, 1, out(seg(t, HIT, HIT + .5))) : 1.22 + t * .3;
      let s = kitchen();
      if (fly) s += `<g opacity="${.55 * (1 - seg(t, HIT, down))}">${rays(600, 760, '#fff4c2', 14)}</g>`;
      const floor = t >= down, y = lerp(1560, 1690, k) - 330 * Math.sin(Math.PI * k), x = lerp(500, 540, out(k)), bounce = floor ? -46 * Math.sin(Math.PI * seg(t, down, down + .22)) : 0;
      s += shadow(x, 1712, 230);
      const strain = { armsFront: 1, eyes: 'closed', mouth: 'grit', red: 1, sweat: 1, aL: [-200, -400, -52, -390], aR: [200, -470, 48, -500], head: osc(t, 14) * 3, held: jar(4, -372, .92, osc(t, 16) * 4) };
      const hurt = { eyes: 'x', mouth: 'open', sweat: 0, bump: t > HIT + .3, aL: [-230, -600, -250, -720 + osc(t, 5) * 20], aR: [230, -560, 270, -640 + osc(t, 6) * 20], lL: [-120, -190, -110, -60, -20], lR: [120, -190, 170, -90, 20] };
      const flat = { eyes: 'x', mouth: 'tongue', sweat: 0, bump: 1, aL: [-190, -560, -230, -640], aR: [190, -560, 240, -620], lL: [-90, -150, -96, -10, -24], lR: [90, -150, 100, -10, 24] };
      if (!fly) s += g(x + sx, 1690, 1.16, sx * .15, norm(strain));
      else if (!floor) s += g(x + 420 * out(k), y, lerp(1.1, .94, k), lerp(0, -90, out(k)), norm(hurt));
      else s += g(960, 1690 + bounce, .94, -90, norm(flat)) + stars(200, 1520 + bounce, t, 5, 190);
      if (fly) { // jar pops out of his hands and lands on its feet
        const j = seg(t, HIT, HIT + .75); s += jar(lerp(530, 900, j), lerp(1340, 1045, j) - 420 * Math.sin(Math.PI * j), lerp(1.05, 1.15, j), 360 * eio(j), 0);
        const q = t - HIT; s += lid(lerp(470, 230, cl(q * 1.6)), 610 - 300 * Math.sin(cl(q * 1.4) * 2.4) + 500 * q * q, 1.25, 30 + q * 900);
        const b = popk(t, HIT, .16) * (1 - seg(t, HIT + .55, HIT + .7)); s += at(455, 690, b, star(0, 0, 260, 130, 11, '#fff', .2) + star(0, 0, 176, 90, 11, GOLD, .5, 8)) + at(640, 400, b, T(0, 0, 220, 'BONK!', { f: 'Luckiest Guy', c: '#fff', s: 34 }), -9);
      } else s += L('M330 1180 l-60 -40 M320 1260 l-76 0 M770 1180 l60 -40 M780 1260 l76 0', 12, '#fff', `opacity="${.5 + .5 * osc(t, 9)}"`);
      const ko = popk(t, down + .12, .2); s += at(560, 760, ko, star(0, 0, 330, 215, 16, RED, .1, 13) + T(0, 62, 190, 'K.O.!', { f: 'Luckiest Guy', c: '#fff', s: 30 }), -8);
      const h = shake(t, HIT, 46), d = shake(t, down, 34); return cam(z * (floor ? 1.02 + .05 * seg(t, down, by) : 1), 540, 960, s, 0, [h[0] + d[0], h[1] + d[1]]) + flash(t, HIT);
    }
    const q = t - by, land = popk(t, by, .3); // the winner
    let s = bg('#1b5e58') + `<g transform="rotate(${q * 14} 540 900)">${rays(540, 900, '#237a70', 16)}</g>` + `<path d="M360 -20 H720 L980 1500 H100Z" fill="#fff" opacity=".16"/>` + E(540, 1330, 400, 78, '#e0b04a', 12) + E(540, 1300, 400, 78, GOLD, 12);
    s += g(540, lerp(300, 1055, cl(land)), 2.9, osc(t, 2.4) * 3, jar(0, 0, 1, 0, 1, t > by + .3 ? shades(lerp(-420, -78, out(seg(t, by + .3, by + .55)))) : ''));
    s += at(540, 440, popk(t, wd(0, 'pickle') + .05, .22), R(-330, -86, 660, 172, 30, RED, 13) + T(0, 48, 138, 'WINNER!', { f: 'Luckiest Guy', c: '#fff', s: 20 }), -4) + confetti(t, by + .22, 50, 700);
    return cam(1 + .1 * q, 540, 960, s, 0, shake(t, by + .16, 26)) + flash(t, by, .08);
  } },
  // 1: ten days until he meets the champion
  { a: () => S(1) - .08, tr: 'slide', cy: 1470, draw(t) {
    const drop = wd(1, 'world') - .06, l = seg(t, drop - .2, drop), days = wd(1, 'ten') - .05, land = t >= drop;
    let s = ring();
    const hop = land ? -150 * Math.sin(Math.PI * seg(t, drop, drop + .45)) : 0;
    s += `<ellipse cx="690" cy="1690" rx="${lerp(60, 340, seg(t, days + .7, drop))}" ry="${lerp(10, 48, seg(t, days + .7, drop))}" fill="#000" opacity="${lerp(0, .4, seg(t, days + .7, drop))}"/>`;
    if (l > 0) s += g(700, lerp(-300, 1690, inn(l)), .98, 0, titan({ aL: [-440, -760, -330, -650 + osc(t, 1.4) * 8], aR: [440, -760, 326, -640 + osc(t, 1.4, 1) * 8], head: osc(t, .9) * 2 }));
    const nx = lerp(480, 205, eio(seg(t, drop - .5, drop + .05)));
    s += shadow(nx, 1702, 130) + g(nx, 1700 + hop, .82, 0, norm(land ? { gloves: 1, band: 1, eyes: 'tiny', look: [14, -12], brow: 'up', aL: [-160, -440, -104, -400 + osc(t, 11) * 5], aR: [160, -440, 104, -400 + osc(t, 11, 1) * 5], hy: osc(t, 12) * 3 }
      : { gloves: 1, band: 1, eyes: blink(t) ? 'closed' : 'open', brow: 'up', mouth: 'smile', sweat: 0, bump: 1, look: seg(t, days + .8, days + .9) ? [6, -26] : [0, 0], aL: [-180, -460, -150, -590 + osc(t, 3) * 26], aR: [180, -460, 150, -590 - osc(t, 3) * 26], hy: Math.abs(osc(t, 1.5)) * -8 }));
    if (land) for (const d of [-1, 1]) for (let i = 0; i < 4; i++) { const q = seg(t, drop, drop + .5); if (q < 1) s += E(690 + d * (200 + i * 90 * q + 260 * q), 1690 - i * 34 * q, 52 * (1 - q) + 6, 40 * (1 - q) + 5, '#fff', 7); }
    const b = popk(t, days, .28), m = eio(seg(t, days + .62, days + .92)); // the stopwatch slams in big, then parks in the corner
    s = cam(land ? lerp(1.08, 1, seg(t, drop, drop + .5)) : 1, 540, 960, s, 0, shake(t, drop, 60, .6)) + flash(t, drop, .08);
    return s + hud({ pct: 0, watch: b > 0 ? [lerp(540, 866, m), lerp(760, 288, m), b * lerp(3.1, 1, m), lerp(-6, 4, m) + osc(t, 9) * 4 * (1 - m)] : null, bar: popk(t, drop + .35, .25) });
  } },
  // 2: Norm at work
  { a: () => S(2) - .08, tr: 'slide', cy: (t) => t > wd(2, 'tests') - .1 && t < S(3) - .06 ? 1230 : 1490, draw(t) {
    const nap = S(3) - .06, fall = wd(2, 'tests') - .02, k = inn(seg(t, fall, fall + .34)), hit = fall + .34;
    if (t < nap) {
      let s = store() + g(540, 1560, 1, 0, R(-440, 30, 880, 110, 20, '#8a5a3a') + R(-450, -70 + 26 * Math.exp(-9 * Math.max(0, t - hit)) * (t > hit ? Math.cos((t - hit) * 26) : 0), 900, 130, 50, '#fff') + L('M-400 0 H400', 7, '#c9d4e6'));
      const p = mixp({ eyes: blink(t) ? 'closed' : 'open', brow: 'up', mouth: 'smile', sweat: 0, aR: [190, -520, 196, -690 + osc(t, 2.6) * 22], aL: [-170, -420, -120, -330], hy: osc(t, 1.3) * 4 }, { eyes: 'open', brow: 'up', mouth: 'grin', sweat: 0, aL: [-230, -540, -250, -600], aR: [230, -540, 250, -600], lL: [-90, -150, -80, -10, -10], lR: [90, -150, 80, -10, 10] }, seg(t, fall, fall + .15));
      const b = t > hit ? -60 * Math.exp(-5 * (t - hit)) * Math.abs(Math.cos((t - hit) * 11)) : 0;
      s += k < 1 && t < fall ? g(540, 1500, 1.02, 0, norm(p)) : g(lerp(540, 950, k), lerp(1500, 1455, k) + b, lerp(1.02, .92, k), -90 * k, norm(p));
      s += at(200, 720, popk(t, wd(2, 'norm') - .02), tapeTag(0, 0, -7, 'NORM', 104)) + at(890, 700, popk(t, wd(2, 'thirtyfour') - .02), tapeTag(0, 0, 6, 'AGE 34', 124));
      return cam(1.03 + .02 * seg(t, S(2), nap), 540, 960, s, 0, shake(t, hit, 20)) + hud({ pct: 0 });
    }
    let s = bg('#24305e') + `<circle cx="860" cy="640" r="96" fill="#ffeec2" stroke="${INK}" stroke-width="9"/><circle cx="820" cy="615" r="84" fill="#24305e"/>`; // asleep on the job
    s += g(250, 720, 1, -3, R(-170, -150, 340, 290, 16, '#c98a4a', 11) + R(-140, -122, 280, 232, 8, CREAM, 6) + T(0, -62, 38, 'EMPLOYEE OF') + T(0, -20, 38, 'THE MONTH') + T(0, 62, 62, 'zzz', { f: 'Luckiest Guy', c: '#3a56a8' }));
    const br = osc(t, .55);
    s += R(60, 1360, 960, 130, 24, '#8a5a3a') + R(40, 1210, 1000, 180, 70, '#fff') + g(230, 1165, 1, 0, R(-170, -60, 330, 130, 56, '#ffd35c'));
    s += g(350, 1120, 1.02, -84 + br * 1.5, `<g transform="translate(0 590)">${norm({ eyes: 'closed', brow: 'up', mouth: 'talk', jaw: .4 + .3 * br, sweat: 0, tag: 0 })}</g>`);
    s += P(`M400 1385 C400 ${1130 - 22 * br} 520 ${1075 - 26 * br} 680 ${1090 - 26 * br} C860 ${1090 - 14 * br} 1010 1180 1030 1385Z`, '#4d8bff') + L(`M470 1190 C560 ${1140 - 16 * br} 760 ${1140 - 16 * br} 930 1220`, 12, '#9dbfff');
    s += E(372, 1035, 34 + 20 * br, 34 + 20 * br, '#d6f3ff', 7, 'opacity=".9"');
    for (let i = 0; i < 3; i++) { const q = ((t * .55 + i / 3) % 1); s += g(420 + q * 210 + osc(q, 1) * 26, 960 - q * 420, .5 + q * .9, 10, `<g opacity="${1 - q * q}">${T(0, 0, 130, 'Z', { f: 'Luckiest Guy', c: '#fff', s: 18 })}</g>`); }
    return cam(1.02 + .05 * seg(t, nap, S(4)), 500, 1000, s) + hud({ pct: 0 });
  } },
  // 3: Titan and the wave
  { a: () => S(4) - .08, tr: 'up', cy: 1480, draw(t) {
    const p0 = wd(4, 'punched') + .06, sorry = S(5) - .05, wind = seg(t, p0 - .5, p0 - .1), k = out(seg(t, p0 - .08, p0 + .02));
    let s = bg('#58c3ee') + `<g transform="rotate(${t * 6} 540 700)">${rays(540, 700, '#74d2f5')}</g>` + E(900, 560, 92, 92, '#ffe15a');
    const rise = out(seg(t, wd(4, 'he') - .35, p0 - .15)), sad = seg(t, sorry, sorry + .3), sq = t > p0 ? 1 - .24 * Math.exp(-6 * (t - p0)) * Math.cos((t - p0) * 20) : 1;
    s += `<rect y="1240" width="1080" height="700" fill="#1fa0d8"/>` + L('M0 1240 H1080', 10);
    s += g(210, lerp(2100, 1420, rise) + 150 * sad, 1.12, sad * -7, `<g transform="scale(${2 - sq} ${sq * (1 - .14 * sad)})">` + P('M-330 100 C-300 -420 -90 -640 190 -600 C90 -580 60 -500 130 -450 C40 -440 40 -330 130 -300 L240 100Z', '#1c84c6') + L('M-250 20 C-210 -260 -110 -440 40 -520 M-130 40 C-110 -160 -50 -290 20 -350', 14, '#bfeaff') +
      [[150, -610, 42], [210, -560, 30], [120, -450, 28], [140, -300, 30], [80, -640, 26]].map(([x, y, r]) => E(x, y, r, r, '#fff', 8)).join('') +
      E(-110, -260, 40, 46, '#fff', 9) + E(0, -270, 40, 46, '#fff', 9) + `<circle cx="${-100 + 6 * sad}" cy="${-252 - 14 * sad}" r="18" fill="${INK}"/><circle cx="${8 + 6 * sad}" cy="${-262 - 14 * sad}" r="18" fill="${INK}"/>` +
      (sad > .5 ? L('M-150 -330 L-96 -346 M40 -350 L-14 -352', 12) + L('M-92 -170 q14 -16 28 0 t28 0 t28 0', 10) + g(-120, -196 + (t * 160 % 60), 1.2, 0, P('M0 -24 C16 0 18 20 0 22 C-18 20 -16 0 0 -24Z', '#d6f3ff', 6)) : L('M-160 -330 L-90 -308 M50 -334 L-20 -316', 14) + P('M-100 -190 C-60 -214 0 -214 20 -194 C0 -150 -80 -150 -100 -190Z', '#0d4f7c', 8)) + '</g>');
    s += P('M-20 1520 C300 1440 760 1460 1100 1520 L1100 1940 L-20 1940Z', '#ffe3a3') + shadow(700, 1760, 330);
    const idle = { aL: [-560, -960, -390, -1150 + osc(t, 2) * 10], aR: [560, -960, 390, -1150 + osc(t, 2) * 10], gLr: 20, gRr: 20 }, cock = { aL: [-150, -640, -60, -700], aR: [470, -800, 330, -640], gLr: -40 }, hitp = { aL: [-430, -880, -500, -760], aR: [440, -760, 340, -600], gLr: -78, head: -5 }, cool = { aL: [-440, -740, -330, -580], aR: [440, -740, 330, -580], head: osc(t, .8) * 2 };
    let p = mixt(idle, cock, eio(wind)); if (t > p0 - .08) p = mixt(cock, hitp, k); if (t > sorry - .1) p = mixt(hitp, cool, eio(seg(t, sorry - .1, sorry + .25)));
    s += g(720 - 40 * k * (1 - seg(t, sorry - .1, sorry + .2)), 1750, .94, 0, titan(p));
    const b = popk(t, p0, .14) * (1 - seg(t, p0 + .4, p0 + .55)); s += at(250, 1030, b, star(0, 0, 250, 140, 12, '#fff', .1) + star(0, 0, 165, 88, 12, GOLD, .4, 8) + T(0, 42, 130, 'POW!', { f: 'Luckiest Guy', c: RED, s: 16, sc: '#fff' }), -8);
    s += at(255, 560, popk(t, wd(5, 'sorry') - .04, .22), P('M-200 -80 h400 q34 0 34 34 v84 q0 34 -34 34 h-210 l-50 62 l2 -62 h-142 q-34 0 -34 -34 v-84 q0 -34 34 -34Z', '#fff', 10) + T(0, 22, 86, 'SORRY!!'), -3);
    s += at(270, 560, .86 * popk(t, wd(4, 'titan') - .02, .2) * (1 - seg(t, p0 - .5, p0 - .3)), R(-250, -86, 500, 172, 26, '#7b3fb8', 12) + T(0, 50, 144, 'TITAN', { f: 'Luckiest Guy', c: GOLD, s: 20 }), -4);
    return cam(1.02 + .1 * Math.max(0, wind * (1 - seg(t, p0 + .3, p0 + .6))), 480, 1000, s, 0, shake(t, p0, 52, .5)) + flash(t, p0, .07) + hud({ pct: 0 });
  } },
  // 4: scoreboard
  { a: () => S(6) - .08, tr: 'slide', cy: (t) => t > S(7) - .02 ? 1560 : 1470, draw(t) {
    const two = wd(6, 'knockouts'), one = wd(6, 'one') - .02, jr = S(7) - .02, won = wd(7, 'won') - .05;
    if (t < jr) {
      const n = Math.round(62 * out(seg(t, wd(6, 'sixtytwo') - .1, two))), sp = eio(seg(t, wd(6, 'norm') - .25, wd(6, 'norm'))), split = lerp(1130, 480, sp);
      let s = bg('#4b2a7b') + `<g transform="rotate(${t * 9} 380 900)">${rays(380, 900, '#5d3796')}</g>` + g(lerp(540, 250, sp), lerp(1760, 1610, sp), lerp(.84, .74, sp), 0, titan({ aL: [-560, -960, -390, -1130 + osc(t, 3) * 14], aR: [560, -960, 390, -1130 - osc(t, 3) * 14], gLr: 20, gRr: 20 }));
      const joy = t > one, j = joy ? Math.abs(osc(t, 2.2)) * -90 : 0;
      s += `<g transform="translate(${split} 0)">` + `<path d="M0 -10 L-60 1930 H1300 V-10Z" fill="#ff8a2a" stroke="${INK}" stroke-width="16"/>` + `<g opacity=".6">${`<svg x="0" y="0" width="1100" height="1920" overflow="hidden">${rays(300, 1000, '#ffa04f')}</svg>`}</g>` + g(300, 1650 + j, .96, joy ? osc(t, 2.2) * 5 : 0, norm(joy ? { gloves: 1, band: 1, bump: 1, eyes: 'open', brow: 'up', mouth: 'grin', sweat: 0, aL: [-210, -600, -170, -790], aR: [210, -600, 170, -790] } : { gloves: 1, band: 1, bump: 1, aL: [-160, -440, -104, -400], aR: [160, -440, 104, -400] })) + '</g>';
      const plate = (x, name, v, c, k) => at(x, 470, k, R(-225, -130, 450, 270, 30, '#fff', 13) + `<rect x="-219" y="-124" width="438" height="84" rx="24" fill="${c}"/>` + T(0, -62, 58, name, { f: 'Luckiest Guy', c: '#fff' }) + T(0, 86, 150, v, { f: 'Luckiest Guy' }) + T(0, 122, 32, 'KNOCKOUTS'));
      s += plate(lerp(540, 268, sp), 'TITAN', n, '#7b3fb8', popk(t, S(6), .25)) + plate(800, 'NORM', joy ? 1 : 0, '#e0562a', popk(t, wd(6, 'norm') - .05, .25) * (joy ? 1 + .14 * (1 - seg(t, one, one + .3)) : 1));
      return cam(1, 540, 960, s, 0, shake(t, one, 24)) + (joy ? confetti(t, one, 46, 700) : '');
    }
    let s = kitchen() + shadow(270, 1690, 150) + g(270, 1690, .84, -3, norm({ gloves: 1, band: 1, bump: 1, look: [22, 6], brow: t > won ? 0 : 'up', mouth: 'wobble', head: t > won ? 9 : 0, hy: t > won ? 10 : 0, aL: [-150, -420, -110, -300], aR: [150, -420, 110, -300] }));
    s += `<path d="M640 -20 H820 L1060 1420 H440Z" fill="#fff" opacity=".28"/>` + jar(750, 1000, 2.05, osc(t, 1.6) * 2, 1, (t > won ? jarBelt : '') + shades(-78));
    s += at(750, 480, popk(t, S(7) + .08), R(-250, -100, 500, 190, 28, '#5aa12f', 12) + T(0, -30, 56, 'THE JAR', { f: 'Luckiest Guy', c: '#fff' }) + T(0, 52, 66, t > won ? '1 WIN' : 'VS NORM', { f: 'Luckiest Guy', c: GOLD }), 3);
    s += at(280, 700, popk(t, won, .18), R(-190, -70, 380, 140, 16, '#fff', 0) + `<rect x="-180" y="-60" width="360" height="120" rx="12" fill="none" stroke="${RED}" stroke-width="13"/>` + T(0, 34, 92, 'LOSER', { f: 'Luckiest Guy', c: RED }), -13) + (t > won ? confetti(t, won, 30, 700) : '');
    return cam(1.03 + .06 * seg(t, jr, En(7)), 540, 960, s, 0, shake(t, won, 22)) + flash(t, jr, .07);
  } },
  // 5: the form
  { a: () => S(8) - .08, tr: 'slide', cy: (t) => t > S(10) - .08 ? 420 : 1500, draw(t) {
    const sg = wd(8, 'signed'), sp = S(9) - .1, piz = S(10) - .08;
    if (t < piz) {
      const m = out(seg(t, sp, sp + .45)), sn = seg(t, sg, sg + .5);
      let s = bg('#e4574b') + `<g transform="rotate(${t * 5} 540 860)">${rays(540, 860, '#ee6b5c')}</g>` + at(540, 790, popk(t, S(8) - .02, .3), R(-380, -430, 760, 900, 22, '#fffdf4', 11) + `<rect x="-374" y="-424" width="748" height="190" rx="18" fill="${GOLD}"/>` + T(0, -290, 112, 'FREE PIZZA!', { f: 'Luckiest Guy' }) +
        g(0, -70, 1.15 * (1 + .05 * Math.max(0, osc(t, 2))), osc(t, 1.4) * 4, P('M-130 -80 C-60 -130 60 -130 130 -80 L0 130Z', '#ffd35c') + P('M-136 -72 C-60 -126 60 -126 136 -72 C146 -96 134 -118 116 -122 C50 -160 -50 -160 -116 -122 C-134 -118 -146 -96 -136 -72Z', '#c97a35') + E(-40, -40, 24, 22, RED, 7) + E(38, -30, 24, 22, RED, 7) + E(-2, 34, 22, 20, RED, 7)) +
        T(-320, 200, 46, 'Sign here:', { a: 'start' }) + L('M-80 210 H320', 6) + `<svg x="-90" y="90" width="${430 * sn}" height="160" viewBox="-90 90 ${Math.max(1, 430 * sn)} 160" overflow="hidden">${T(110, 192, 96, 'Norm', { f: 'Permanent Marker', c: '#2f58c9', r: -4 })}</svg>` + [300, 328, 356, 384, 412].map((y) => `<rect x="-320" y="${y}" width="${y === 412 ? 380 : 640}" height="9" rx="4" fill="#b9adb4"/>`).join(''), -4);
      if (m < .3) s += g(lerp(470, 800, sn) + (sn >= 1 ? 260 * seg(t, sg + .5, sg + .8) : 0), 960 + osc(t, 9) * 12 * (sn > 0 && sn < 1) + (sn >= 1 ? 700 * inn(seg(t, sg + .5, sg + .9)) : 0), 1, 0, P('M0 0 L26 -58 L150 -210 L196 -170 L64 -22Z', '#3f7fd1') + P('M0 0 L26 -58 L64 -22Z', '#fff', 8) + limb('M150 -120 Q330 40 420 330', 40, SK) + E(140, -112, 58, 50, SK));
      if (m > 0) { const y = lerp(2300, 1030, m); s += L(`M770 ${y + 190} L930 ${y + 370}`, 60) + L(`M770 ${y + 190} L930 ${y + 370}`, 40, '#7b4a2b') + E(560, y, 350, 250, '#eaf9ff', 24);
        const row = (dy, z, x, c, a) => at(560, y + dy, popk(t, a, .2), T(0, 0, z, x, { c: c || INK })); s += row(-88, 44, 'you agree to fight the', 0, sp + .4) + row(-8, 64, 'WORLD CHAMPION', '#e0352b', sp + .62) + row(64, 50, 'in 10 days.', 0, sp + .85) + row(142, 62, 'NO PIZZA.', '#e0352b', sp + 1.1); }
      return cam(1.02 + .05 * m, 540, 960, s, 0, shake(t, sp + .62, 16));
    }
    const tk = talk(t, 10), o = popk(t, piz + .1, .25); // the empty box
    let s = bg('#ffd98a') + rays(540, 900, '#ffe3a3') + g(540, 2130, 1.6, 0, norm({ eyes: blink(t) ? 'closed' : 'open', look: [0, 20], brow: 'up', sweat: 1, mouth: 'wobble', head: 6 * osc(t, .5), ...tk, aL: [-240, -340, -190, -300], aR: [240, -340, 190, -300] }));
    s += g(540, 1640, 1, 0, g(0, -40, 1, 0, P(`M-330 0 L-290 ${-190 * o} L290 ${-190 * o} L330 0Z`, '#fff2d6') + T(0, -70 * o, 60, 'PIZZA', { f: 'Luckiest Guy', c: RED })) + P('M-340 -40 H340 L300 130 H-300Z', '#e9c08a') + P('M-300 -28 H300 L286 18 H-286Z', '#7a5030', 7));
    const f = t - piz - .25; if (f > 0) { const wx = 540 + 150 * Math.sin(f * 3.4), wy = 1580 - 330 * f; s += g(wx, wy, 1.3, 20 * osc(f, 1.5), E(-26, -8, 26, 12 + 12 * Math.abs(osc(f, 9)), '#d9d2e6', 6) + E(26, -8, 26, 12 + 12 * Math.abs(osc(f, 9)), '#d9d2e6', 6) + E(0, 0, 8, 22, '#8b7f96', 5)); }
    return cam(1.02 + .06 * seg(t, piz, S(11)), 540, 1050, s);
  } },
  // 6: survival chance
  { a: () => S(11) - .08, tr: 'up', cy: 478, draw(t) {
    const z0 = wd(11, 'zero') - .03, fl = S(12) - .02, k = seg(t, S(11) + .1, z0 - .25), v = t < z0 - .25 ? 38 * out(k) * (.86 + .14 * osc(t, 7)) : 38 * (1 - inn(seg(t, z0 - .25, z0)));
    const dead = t >= z0, dim = seg(t, fl, fl + .4);
    let s = bg(dead ? '#b3262b' : '#234a86') + `<g transform="rotate(${t * 7} 540 800)">${rays(540, 800, dead ? '#c4383c' : '#2f5b9f')}</g>`;
    s += `<g opacity="${dim}">${bg('#2b2740') + rays(540, 500, '#353050')}</g>`;
    const sag = dead ? 5 * osc(Math.min(1, (t - z0) * 1.2), .5) + 4 * dim : 0;
    s += g(540, 780, dead && t < z0 + .3 ? lerp(1.16, 1, seg(t, z0, z0 + .3)) : 1, sag, R(-450, -210, 900, 420, 40, INK, 0) + `<rect x="-430" y="-190" width="860" height="380" rx="30" fill="#fff6e3"/>` + T(0, -112, 64, 'NORM’S SURVIVAL') + R(-380, -76, 760, 92, 26, '#4b3b52', 9) + (v > .6 ? `<rect x="-374" y="-70" width="${748 * v / 100}" height="80" rx="20" fill="${v > 25 ? GOLD : RED}"/>` : '') + T(0, 158, 150, Math.round(v) + '%', { f: 'Luckiest Guy', c: dead ? '#e0352b' : INK }));
    s += dim > 0 ? '' : shadow(540, 1690, 150); const kneel = dead ? { eyes: 'tiny', brow: 'up', mouth: 'open', aL: [-190, -620, -150, -760], aR: [190, -620, 150, -760] } : { eyes: 'open', look: [0, -22], brow: 'up', mouth: 'smile', gloves: 0, aL: [-150, -420, -60, -400], aR: [150, -420, 60, -400] };
    if (dim < 1) s += `<g opacity="${1 - dim}">${g(540, 1880, .86, dead ? osc(t, 9) * 1.5 : 0, norm({ band: 1, ...kneel }))}</g>`;
    if (dim > 0) { const q = back(cl((t - fl) / .4)); // the meter's wreath
      let w = ''; for (let i = 0; i < 16; i++) { const a = i / 16 * 2 * Math.PI, x = 205 * Math.cos(a), y = 205 * Math.sin(a); w += E(x, y, 62, 62, '#3f8f45', 8); } for (let i = 0; i < 11; i++) { const a = i / 11 * 2 * Math.PI + .2, x = 205 * Math.cos(a), y = 205 * Math.sin(a); w += [0, 1, 2, 3, 4].map((j) => E(x + 24 * Math.cos(j * 1.257), y + 24 * Math.sin(j * 1.257), 19, 19, ['#ff9ec4', '#fff', '#ffe15a'][i % 3], 5)).join('') + E(x, y, 13, 13, GOLD, 5); }
      s += g(540, lerp(2300, 1210, q), 1.02, osc(t, .8) * 2.5, L('M-150 230 L-210 420 M150 230 L210 420', 18, '#7b4a2b') + w + P('M-330 -44 L330 -44 L300 0 L330 44 L-330 44 L-300 0Z', '#fff', 9) + T(0, 20, 54, 'GOODBYE NORM', { f: 'Luckiest Guy' })); }
    return cam(1.01 + .04 * seg(t, S(11), En(12)), 540, 960, s, 0, shake(t, z0, 50, .5)) + (dead ? flash(t, z0, .08) : '');
  } },
  // 7: you are the coach
  { a: () => S(13) - .08, tr: 'slide', cy: 1590, draw(t) {
    const you = wd(13, 'you') - .03, co = S(14) - .02, k = popk(t, you, .22), c = popk(t, co + .02, .3);
    let s = ring('#0e5b63', '#13707a');
    const base = { gloves: 1, band: 1, eyes: t > wd(13, 'one') ? 'open' : 'worried', brow: t > wd(13, 'one') ? 'up' : 0, mouth: t > you ? 'grin' : t > wd(13, 'one') ? 'smile' : 'wobble', sweat: t < you, aL: [-150, -420, -110, -330], hy: osc(t, 1.2) * 5 };
    const body = cl(k), ny = 1700 + 90 * body + 110 * eio(seg(t, co - .05, co + .2)); s += shadow(540, ny + 12, 220) + g(540, ny, 1.12 + .1 * body, 0, norm({ ...base, ...(t > you ? {} : { aR: [150, -420, 110, -330] }), aR: t > you ? [150, -470, 60, -470] : [150, -420, 110, -330] }));
    if (k > 0) s += `<g transform="translate(0 ${ny - 1760})">` + limb('M620 1080 Q700 1180 620 1240', 40 + 40 * body, SK) + at(610, 1230, k * 1.55 + .05 * osc(t, 3), E(0, 0, 128, 118, RED, 12) + P('M-128 10 C-190 -20 -190 -110 -120 -104 C-80 -96 -78 -30 -92 30', RED, 12) + L('M-50 -76 C10 -96 60 -70 80 -36', 16, '#ffffffaa')) + '</g>';
    s = cam(lerp(1, 1.1, body) + .03 * seg(t, S(13), En(14)), 540, 1050, s, 0, shake(t, you, 26)) + (t >= you ? flash(t, you, .06) : '');
    if (t > you && t < co + .1) s += at(540, 470, k, T(0, 0, 300, 'YOU!', { f: 'Luckiest Guy', c: GOLD, s: 44 }), -5);
    if (c > 0) s += g(540, lerp(-420, 0, cl(c)), 1, 0, P('M-560 -40 L560 -40 L560 170 C300 90 -300 90 -560 170Z', '#2f58c9', 14) + P('M-640 150 C-330 60 330 60 640 150 C700 260 560 292 420 262 C180 214 -180 214 -420 262 C-560 292 -700 260 -640 150Z', '#1f3f96', 14) + T(0, 80, 74, 'COACH', { f: 'Luckiest Guy', c: '#fff' })) + // your own cap brim, seen from under it
      at(540, 470, c, P('M-440 -92 H440 L404 0 L440 92 H-440 L-404 0Z', RED, 12) + T(0, 32, 90, 'YOU’RE HIS COACH', { f: 'Luckiest Guy', c: '#fff', s: 14 }), -2);
    return s;
  } },
  // 8: the vote
  { a: () => S(15) - .08, tr: 'up', cy: 1510, capx: 660, size: 74, draw(t) {
    const pu = wd(15, 'punch') - .04, ru = wd(15, 'run') - .04, cm = S(16) - .02, fo = wd(16, 'followers') - .04;
    let s = ring('#0e5b63', '#13707a') + hud({ pct: 0 });
    s += at(540, 490, popk(t, S(15), .25), P('M-400 -80 H400 L368 0 L400 80 H-400 L-368 0Z', RED) + T(0, 26, 72, 'DAY 2: TRAIN WHAT?', { f: 'Luckiest Guy', c: '#fff' }), -2);
    const card = (x, a, c, tx, e, r) => at(x, 830, popk(t, a, .24) * (t > cm ? 1 + .035 * osc(t, 1.6, x) : 1), R(-215, -205, 430, 400, 36, c, 13) + `<rect x="-190" y="-180" width="380" height="250" rx="22" fill="#fff" opacity=".28"/>` + e + T(0, 158, 96, tx, { f: 'Luckiest Guy', c: '#fff', s: 18 }), r);
    const deck = (x, a, b, r) => t < b + .1 ? at(x, 830, popk(t, a, .24) * (1 - seg(t, b, b + .1)), R(-215, -205, 430, 400, 36, '#2f3f8f', 13) + R(-180, -170, 360, 330, 24, '#4257b8', 8) + T(0, 90, 270, '?', { f: 'Luckiest Guy', c: GOLD, s: 24 }), r + 2 * osc(t, 2.2, x)) : '';
    s += deck(280, S(15) + .12, pu, -4) + deck(780, S(15) + .24, ru, 4);
    const jab = Math.max(0, osc(t, 2.2)) * 24;
    s += card(280, pu, '#ff8a2a', 'PUNCH', glove(jab, -62 - jab * .4, 1.45, 14), -4) + card(780, ru, '#3f7fd1', 'RUN', g(0, -40 - Math.abs(osc(t, 2.6)) * 18, 1.5, -8 + osc(t, 2.6) * 6, P('M-74 -40 L-14 -40 C-6 -14 20 -6 44 0 C80 8 84 24 82 44 L-76 44Z', '#ffe15a') + P('M-80 40 H86 V62 H-80Z', '#fff', 8) + L('M-6 -26 L14 -36 M10 -14 L30 -24', 7) + L('M-108 -20 H-134 M-104 10 H-144 M-108 36 H-130', 9, '#fff')), 4);
    s += at(530, 830, popk(t, wd(15, 'or') - .02, .2), `<circle r="60" fill="${INK}"/>` + T(0, 20, 56, 'OR', { f: 'Luckiest Guy', c: GOLD }));
    s += at(510, 1146, popk(t, cm, .25) * (1 + .03 * osc(t, 1.8)), R(-390, -58, 780, 116, 58, '#fff', 11) + T(0, 20, 57, 'COMMENT ONE WORD 👇'));
    s += at(620, 1290, popk(t, fo, .2), R(-250, -46, 500, 92, 14, CREAM, 0) + `<rect x="-242" y="-38" width="484" height="76" rx="10" fill="none" stroke="#e0352b" stroke-width="9"/>` + T(0, 17, 48, 'FOLLOWERS ONLY', { c: '#e0352b' }), -4);
    const box = t > pu && t < ru, run = t >= ru, r = osc(t, 3.4), j = osc(t, 4);
    const p = box ? { mouth: 'grit', eyes: 'worried', aL: [-170, -480, -60 - 40 * j, -560 - 70 * Math.max(0, j)], aR: [170, -480, 60 + 40 * j, -560 - 70 * Math.max(0, -j)] } : run ? { eyes: 'tiny', brow: 'up', mouth: 'open', aL: [-190, -430, -120, -440 - 110 * r], aR: [190, -430, 120, -440 + 110 * r], lL: [-60, -170, -44, -60 * Math.max(0, r), 0], lR: [60, -170, 44, -60 * Math.max(0, -r), 0], hy: -8 * Math.abs(r) } : { eyes: blink(t) ? 'closed' : 'open', brow: 'up', mouth: 'smile', sweat: 0, aL: [-170, -480, -110, -480], aR: [170, -480, 110, -480] };
    s += shadow(205, 1770, 100) + g(205, 1768 - (run ? Math.abs(r) * 14 : 0), .5, box ? 4 * j : 0, norm({ gloves: 1, band: 1, bump: 1, ...p }));
    return cam(1, 540, 960, s, 0, shake(t, fo, 14, .3));
  } },
];
const val = (x) => typeof x === 'function' ? x() : x;

function subs(t, sc) { // the chunk being spoken; the current word is yellow
  const c = TL.caps.find((c) => t >= c.t && t < c.e); if (!c) return '';
  const size = sc.size || 88, x = sc.capx || 540, y = typeof sc.cy === 'function' ? sc.cy(t) : sc.cy || 1450, k = Math.min(1, .82 + .18 * back(cl((t - c.t) / .13))), now = c.w.filter((w) => t >= w.t - .02).length - 1;
  const lines = []; let i = 0; for (const n of c.br) { lines.push(c.w.slice(i, i + n).map((w, j) => [w.w, i + j === Math.max(0, now)])); i += n; }
  return `<g transform="translate(${x} ${y}) scale(${k})">` + lines.map((ln, q) => `<text y="${(q - (lines.length - 1)) * size * 1.12 + size * .56}" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="${size}" stroke="${INK}" stroke-width="${size * .28}" paint-order="stroke" stroke-linejoin="round" xml:space="preserve">${ln.map(([w, hi]) => `<tspan fill="${hi ? GOLD : '#fff'}">${w.toUpperCase()}</tspan>`).join(' ')}</text>`).join('') + '</g>';
}
function frame(t) {
  let i = FL.length - 1; while (i && t < val(FL[i].a)) i--;
  const sc = FL[i], a = val(sc.a), k = sc.tr ? cl((t - a) / .2) : 1; let s = sc.draw(t);
  if (k < 1) { const e = 1 - out(k), p = FL[i - 1].draw(a - .001), v = sc.tr === 'up', box = (x, y, q) => `<svg x="${v ? 0 : x}" y="${v ? y : 0}" width="1080" height="1920" viewBox="0 0 1080 1920" overflow="hidden">${q}</svg>`;
    s = box(-(1 - e) * W, -(1 - e) * H, p) + box(e * W, e * H, s) + (v ? '' : speed(t, '#fff', 14, .55 * e)); }
  return `<rect width="1080" height="1920" fill="${INK}"/>` + s + subs(t, sc);
}

// "Hallmark" skill reel: a product-launch style film (soft light background, drifting colour blobs, frosted glass
// cards, big clean type) explaining the Hallmark design skill. Timed to series/hallmark/timing.json (one entry per line).
import React from 'react';
import {AbsoluteFill, Audio, interpolate, spring, staticFile, useCurrentFrame} from 'remotion';
import '@fontsource/inter/500.css';
import '@fontsource/inter/700.css';
import '@fontsource/inter/800.css';
import T from '../../series/hallmark/timing.json';
import MOUTH from '../../series/hallmark/mouth.json';

const FPS = 30, INK = '#f4f6fb', BLUE = '#5b8cff', MUTE = '#8f98ab';
export const hallmarkFrames = () => Math.round(T.dur * FPS);
const L = (i) => T.lines[i] ?? T.dur;
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'};
const backOut = (x) => 1 + 2.2 * Math.pow(x - 1, 3) + 1.2 * Math.pow(x - 1, 2); // lands with a soft overshoot
const ease = (t, a, d = 0.6) => interpolate(t, [a, a + d], [0, 1], {...clamp, easing: backOut});
const inOut = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const glass = {background: 'linear-gradient(160deg, rgba(255,255,255,0.14), rgba(255,255,255,0.04))', backdropFilter: 'blur(30px) saturate(180%)', WebkitBackdropFilter: 'blur(30px) saturate(180%)',
  border: '1.5px solid rgba(255,255,255,0.22)', boxShadow: '0 40px 100px rgba(0,0,0,0.55), inset 0 1px 0 rgba(255,255,255,0.35)', borderRadius: 44};
const font = {fontFamily: 'Inter', color: INK, letterSpacing: '-0.035em'};

// a piece that rises into place: k 0..1
const rise = (k, dy = 50) => ({opacity: Math.min(1, k * 1.6), transform: `perspective(1400px) translateY(${(1 - k) * dy * 1.6}px) translateZ(${(1 - k) * -420}px) rotateX(${(1 - k) * 32}deg)`});
const Head = ({t, at, children, top = 200, size = 124}) => (
  <div style={{position: 'absolute', top, left: 50, right: 50, textAlign: 'center', ...font, fontWeight: 800, fontSize: size, lineHeight: 0.98, letterSpacing: '-0.05em', textShadow: '0 10px 40px rgba(0,0,0,0.5)', ...rise(ease(t, at, 0.55))}}>{children}</div>
);

// background: deep violet into electric blue, with slow glowing light moving through it
const Blobs = ({t}) => (
  <AbsoluteFill style={{background: `linear-gradient(${160 + Math.sin(t * 0.2) * 12}deg, #12052e 0%, #1a0b4d 38%, #0a1a63 72%, #050a2a 100%)`, overflow: 'hidden'}}>
    {[['#7c3aed', 230, 360, 520], ['#2563ff', 860, 620, 480], ['#a855f7', 260, 1250, 460], ['#1d4ed8', 880, 1560, 440], ['#6366f1', 540, 950, 380]].map(([c, x, y, r], i) => (
      <div key={i} style={{position: 'absolute', left: x - r + Math.sin(t * 0.33 + i * 1.7) * 110, top: y - r + Math.cos(t * 0.28 + i) * 90, width: r * 2, height: r * 2, borderRadius: '50%', background: c, opacity: 0.42, filter: 'blur(120px)'}} />
    ))}
  </AbsoluteFill>
);

// the generic "AI-made" website everyone recognises
const Slop = ({w = 420, tells = 0}) => (
  <div style={{width: w, height: w * 1.25, borderRadius: 28, overflow: 'hidden', background: '#fff', boxShadow: '0 20px 50px rgba(40,20,90,0.18)', position: 'relative', fontFamily: 'Inter'}}>
    <div style={{height: '48%', background: 'linear-gradient(135deg,#7b5cff,#d65cff 60%,#ff7ab6)', padding: w * 0.07, color: '#fff'}}>
      <div style={{fontSize: w * 0.045, opacity: 0.8, fontWeight: 700}}>✨ NovaAI</div>
      <div style={{fontSize: w * 0.085, fontWeight: 800, marginTop: w * 0.06, lineHeight: 1.1}}>Unlock Your Potential 🚀</div>
      <div style={{marginTop: w * 0.05, width: '46%', height: w * 0.075, borderRadius: 99, background: 'rgba(255,255,255,0.95)'}} />
    </div>
    <div style={{display: 'flex', gap: w * 0.04, padding: w * 0.07}}>
      {['⚡', '🎯', '💡'].map((e) => <div key={e} style={{flex: 1, height: w * 0.32, borderRadius: 16, background: '#f3f0ff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: w * 0.09}}>{e}</div>)}
    </div>
    {tells > 0 && [[0.66, 0.09, 'purple gradient'], [0.5, 0.66, 'emoji icons'], [0.38, 0.4, 'empty slogan']].slice(0, tells).map(([x, y, label], i) => (
      <div key={i} style={{position: 'absolute', left: `${x * 100}%`, top: `${y * 100}%`, transform: 'translate(-50%,-50%)', border: '5px solid #ff3b3b', borderRadius: 999, padding: '10px 22px', background: 'rgba(255,255,255,0.92)', color: '#e02424', fontWeight: 800, fontSize: w * 0.05, whiteSpace: 'nowrap'}}>{label}</div>
    ))}
  </div>
);

// small page mockups in different "materials" (made up here, in the spirit of themes like Dusk, Atelier, Cobalt)
const THEMES = [
  {name: 'Dusk', bg: '#141821', fg: '#e9e4d8', acc: '#d9b46a', serif: true, line: 'Close the books in a day.'},
  {name: 'Atelier', bg: '#f3ece1', fg: '#2b2420', acc: '#8a5a3c', serif: true, line: 'Scent, made slowly.'},
  {name: 'Cobalt', bg: '#0d2bd4', fg: '#ffffff', acc: '#9fe3ff', serif: false, line: 'Webhooks that never drop.'},
  {name: 'Ribbon', bg: '#ffe9ef', fg: '#3b1f2b', acc: '#ff6f91', serif: false, line: 'Sleep sounds, softly.'},
  {name: 'Furrow', bg: '#e8e2cf', fg: '#2f3a22', acc: '#6b8e23', serif: true, line: 'Every field, on record.'},
  {name: 'Refract', bg: '#dff3ff', fg: '#06324a', acc: '#00a3c4', serif: false, line: 'The pool opens at seven.'},
];
const Page = ({th, w = 300, cta = 'Get started'}) => (
  <div style={{width: w, height: w * 1.3, borderRadius: 24, overflow: 'hidden', background: th.bg, color: th.fg, padding: w * 0.08, boxSizing: 'border-box', boxShadow: '0 24px 60px rgba(20,30,60,0.22)', fontFamily: th.serif ? 'Georgia, serif' : 'Inter', display: 'flex', flexDirection: 'column'}}>
    <div style={{fontSize: w * 0.05, letterSpacing: '0.12em', opacity: 0.7, fontFamily: 'Inter', fontWeight: 700}}>{th.name.toUpperCase()}</div>
    <div style={{fontSize: w * 0.12, lineHeight: 1.05, marginTop: w * 0.12, fontWeight: th.serif ? 400 : 800, letterSpacing: th.serif ? '-0.01em' : '-0.04em'}}>{th.line}</div>
    <div style={{flex: 1}} />
    <div style={{height: w * 0.3, borderRadius: 14, background: `linear-gradient(160deg, ${th.acc}55, ${th.fg}22)`, marginBottom: w * 0.06}} />
    <div style={{alignSelf: 'flex-start', padding: `${w * 0.035}px ${w * 0.07}px`, borderRadius: 999, background: th.acc, color: th.bg, fontFamily: 'Inter', fontWeight: 800, fontSize: w * 0.05}}>{cta}</div>
  </div>
);

// the mascot: a soft glass blob with big eyes; its mouth follows the voice, it blinks, bobs and leans in when it talks
const Blob = ({t, f}) => {
  const m = MOUTH[Math.min(f, MOUTH.length - 1)] ?? 0, hook = t < L(3), end = t > T.dur - 2.4;
  const blink = (t % 3.3) > 3.18, bob = Math.sin(t * 2.4) * 8, squash = 1 + Math.sin(t * 4.8) * 0.025 + m * 0.06;
  const sh = hook ? Math.max(0, 1 - ((t - (T.lines.filter((x) => x <= t).pop() ?? 0)) / 0.35)) : 0;
  const look = hook ? [0, -6] : [10 + Math.sin(t * 0.7) * 6, -8 + Math.cos(t * 0.5) * 4];
  const wave = end ? Math.sin(t * 9) * 25 : -20 + m * 30;
  return (
    <div style={{position: 'absolute', left: 50 + Math.sin(t * 60) * 14 * sh, top: 1385 + bob - (hook ? 30 : 0), width: 230, height: 230, transform: `scale(${1 / squash}, ${squash})`, transformOrigin: '50% 100%'}}>
      <div style={{position: 'absolute', left: 30, right: 30, bottom: -26, height: 26, borderRadius: '50%', background: 'rgba(0,0,0,0.45)', filter: 'blur(10px)'}} />
      <div style={{position: 'absolute', right: -26, top: 120, width: 70, height: 34, borderRadius: 20, background: 'linear-gradient(135deg,#9d8bff,#4f46ff)', transform: `rotate(${wave}deg)`, transformOrigin: '0% 50%'}} />
      <div style={{position: 'absolute', inset: 0, borderRadius: '50% 50% 46% 46% / 56% 56% 44% 44%', background: 'radial-gradient(circle at 34% 28%, #d9d0ff 0%, #8b7bff 30%, #4f46ff 68%, #2a2ad8 100%)', boxShadow: '0 0 60px rgba(124,92,255,0.65), inset -12px -18px 40px rgba(20,10,90,0.45)'}} />
      <div style={{position: 'absolute', left: 52, top: 26, width: 58, height: 30, borderRadius: '50%', background: 'rgba(255,255,255,0.55)', transform: 'rotate(-22deg)', filter: 'blur(2px)'}} />
      {[-1, 1].map((sd) => <div key={sd} style={{position: 'absolute', left: 115 + sd * 40 - 24, top: 78, width: 48, height: hook ? 64 : 56, borderRadius: '50%', background: '#fff', transform: `scaleY(${blink ? 0.1 : 1})`, boxShadow: 'inset 0 -4px 0 rgba(0,0,0,0.08)'}}>
        <div style={{position: 'absolute', left: 13 + look[0] * 0.8, top: 18 + look[1] * 0.6 + 6, width: hook ? 18 : 22, height: hook ? 18 : 22, borderRadius: '50%', background: '#151530'}}><div style={{position: 'absolute', left: 4, top: 3, width: 7, height: 7, borderRadius: '50%', background: '#fff'}} /></div>
      </div>)}
      <div style={{position: 'absolute', left: 115 - (28 + m * 8), top: 150, width: 56 + m * 16, height: 8 + m * 38, borderRadius: m > 0.08 ? '45% 45% 50% 50%' : '0 0 40px 40px', background: m > 0.08 ? '#1b1036' : 'transparent', borderBottom: m > 0.08 ? 'none' : '6px solid #1b1036'}} />
      {[-1, 1].map((sd) => <div key={`c${sd}`} style={{position: 'absolute', left: 115 + sd * 66 - 14, top: 136, width: 28, height: 16, borderRadius: '50%', background: 'rgba(255,120,190,0.45)', filter: 'blur(3px)'}} />)}
    </div>
  );
};

// what it says, in a glass speech bubble: each word fades and lifts in as it's spoken; lines crossfade
const Line = ({t, line, alpha, dy}) => (
  <div style={{position: 'absolute', inset: '30px 38px', display: 'flex', alignItems: 'center', opacity: alpha, transform: `translateY(${dy}px)`}}>
    <div style={{...font, fontWeight: 700, fontSize: 44, lineHeight: 1.22, letterSpacing: '-0.02em'}}>
      {T.words.filter((w) => w[3] === line).map(([w, s], i) => { const k = interpolate(t, [s - 0.06, s + 0.14], [0, 1], clamp);
        return <span key={i} style={{display: 'inline-block', marginRight: 12, color: `rgba(244,246,251,${0.32 + 0.68 * k})`, transform: `translateY(${(1 - k) * 8}px)`, filter: `blur(${(1 - k) * 1.5}px)`}}>{w}</span>; })}
    </div>
  </div>
);
const Captions = ({t}) => {
  const line = T.lines.filter((s) => s <= t + 0.05).length - 1;
  if (line < 3 || t > T.dur - 2.4) return null;
  const since = t - T.lines[line], k = Math.min(1, since / 0.36), show = ease(t, L(3), 0.5);
  const out = Math.min(1, k * 2), inn = Math.max(0, k * 2 - 1); // the old line lifts out first, then the new one rises in
  return (
    <div style={{position: 'absolute', left: 300, right: 44, top: 1300, height: 250, ...glass, borderRadius: 38, opacity: show, transform: `scale(${0.9 + 0.1 * show})`, transformOrigin: '0% 100%'}}>
      <div style={{position: 'absolute', left: -14, bottom: 46, width: 30, height: 30, background: 'rgba(255,255,255,0.12)', borderLeft: '1.5px solid rgba(255,255,255,0.22)', borderBottom: '1.5px solid rgba(255,255,255,0.22)', transform: 'rotate(45deg)'}} />
      {line > 3 && out < 1 && <Line t={t} line={line - 1} alpha={1 - out} dy={-out * 22} />}
      <Line t={t} line={line} alpha={line > 3 ? inn : k} dy={(1 - (line > 3 ? inn : k)) * 22} />
    </div>
  );
};

function Scene({t, f}) {
  // the hook: three huge WAIT!s, one per spoken "wait", each slamming in and shaking the screen
  if (t < L(3)) {
    return <>{[0, 1, 2].map((i) => { const at = L(i), o = t - at; if (o < 0) return null;
      const k = ease(t, at, 0.12), sh = Math.max(0, 1 - o / 0.35), dx = Math.sin(o * 90) * 34 * sh, dy = Math.cos(o * 70) * 22 * sh;
      return <div key={i} style={{position: 'absolute', left: 0, right: 0, top: 260 + i * 430, textAlign: 'center', ...font, fontWeight: 800, fontSize: 270, lineHeight: 1, letterSpacing: '-0.06em',
        color: i === 2 ? BLUE : INK, textShadow: `0 0 ${60 * sh}px ${i === 2 ? BLUE : '#ffffff'}66`, transform: `translate(${dx}px, ${dy}px) scale(${2.2 - 1.2 * k}) rotate(${(i - 1) * -3 + dx * 0.05}deg)`, opacity: k}}>WAIT!</div>; })}</>;
  }
  // 0: every AI website looks the same
  if (t < L(4)) {
    return <>
      <Head t={t} at={L(3) + 0.05}>Every AI site<br /><span style={{color: MUTE}}>looks the same.</span></Head>
      <div style={{position: 'absolute', top: 600, left: 0, right: 0, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: 26}}>
        {Array.from({length: 6}, (_, i) => <div key={i} style={{...rise(ease(t, 0.25 + i * 0.12, 0.45), 80), transform: `${rise(ease(t, 0.25 + i * 0.12, 0.45), 80).transform} rotate(${(i % 2 ? 1 : -1) * 2}deg)`}}><Slop w={255} /></div>)}
      </div>
    </>;
  }
  // 1: the tells
  if (t < L(5)) {
    const k = ease(t, L(4), 0.6);
    return <>
      <Head t={t} at={L(4)}>Everyone<br />can tell.</Head>
      <div style={{position: 'absolute', top: 560, left: 0, right: 0, display: 'flex', justifyContent: 'center', ...rise(k)}}><Slop w={560} tells={Math.min(3, Math.floor((t - L(4)) / 0.9) + 1)} /></div>
    </>;
  }
  // 2: Hallmark reveal
  if (t < L(6)) {
    const k = ease(t, L(5) + 0.9, 0.8), stars = Math.round(interpolate(t, [L(5) + 1.2, L(6) - 0.3], [0, 69.6], clamp) * 10) / 10;
    return <>
      <Head t={t} at={L(5)} top={230}>This fixes it.</Head>
      <div style={{position: 'absolute', top: 600, left: 130, right: 130, height: 380, ...glass, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', ...rise(k, 80)}}>
        <div style={{...font, fontWeight: 800, fontSize: 150}}>Hallmark</div>
        <div style={{...font, fontWeight: 700, fontSize: 46, color: MUTE, marginTop: 10}}>★ {stars.toFixed(1)}k on GitHub</div>
      </div>
    </>;
  }
  // 3: refuses to look AI-generated: the generic page turns into a designed one
  if (t < L(7)) {
    const m = ease(t, L(6) + 0.8, 0.9);
    return <>
      <Head t={t} at={L(6)}>Refuses to<br /><span style={{color: BLUE}}>look AI-made.</span></Head>
      <div style={{position: 'absolute', top: 600, left: 0, right: 0, height: 700, display: 'flex', justifyContent: 'center'}}>
        <div style={{position: 'absolute', opacity: 1 - m, transform: `scale(${1 - m * 0.1}) rotate(${-m * 6}deg)`}}><Slop w={470} /></div>
        <div style={{position: 'absolute', opacity: m, transform: `scale(${0.9 + m * 0.1})`}}><Page th={THEMES[1]} w={470} cta="Book a fitting" /></div>
      </div>
    </>;
  }
  // 4: three themes from fifty
  if (t < L(8)) {
    const pick = ease(t, L(7) + 1.4, 0.8), picks = [0, 1, 2];
    return <>
      <Head t={t} at={L(7)}>3 themes.<br /><span style={{color: MUTE}}>Picked from 50.</span></Head>
      <div style={{position: 'absolute', top: 600, left: 90, right: 90, display: 'grid', gridTemplateColumns: 'repeat(10, 1fr)', gap: 12, opacity: 1 - pick * 0.7}}>
        {Array.from({length: 50}, (_, i) => { const th = THEMES[i % 6]; return <div key={i} style={{height: 120, borderRadius: 14, background: th.bg, border: `3px solid ${th.acc}`, ...rise(ease(t, L(7) + i * 0.012, 0.4), 30)}} />; })}
      </div>
      <div style={{position: 'absolute', top: 700, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 22}}>
        {picks.map((p, i) => <div key={p} style={{...rise(ease(t, L(7) + 1.4 + i * 0.15, 0.6), 120), transform: `${rise(ease(t, L(7) + 1.4 + i * 0.15, 0.6), 120).transform} rotate(${(i - 1) * 4}deg)`}}><Page th={THEMES[p]} w={290} /></div>)}
      </div>
    </>;
  }
  // 5: built around the visitor's job
  if (t < L(9)) {
    const tap1 = L(8) + 3.1, tap2 = L(8) + 4.4;
    const Phone = ({th, cta, tap, x}) => { const k = ease(t, tap, 0.25), on = t > tap && t < tap + 0.5;
      return <div style={{position: 'absolute', left: x, top: 600, padding: 18, ...glass, borderRadius: 56}}>
        <div style={{transform: on ? 'scale(0.98)' : 'none'}}><Page th={th} w={360} cta={cta} /></div>
        {t > tap - 0.6 && <div style={{position: 'absolute', left: 90, top: 420 + (1 - k) * 60, width: 70, height: 70, borderRadius: '50%', background: 'rgba(47,107,255,0.25)', border: '4px solid ' + BLUE, transform: `scale(${on ? 0.8 : 1})`, opacity: t < tap + 0.8 ? 1 : 0}} />}
      </div>; };
    return <>
      <Head t={t} at={L(8)}>Built for<br /><span style={{color: BLUE}}>your visitor.</span></Head>
      <div style={rise(ease(t, L(8) + 0.4, 0.6), 80)}><Phone th={THEMES[0]} cta="Book a demo" tap={tap1} x={90} /></div>
      <div style={rise(ease(t, L(8) + 0.6, 0.6), 80)}><Phone th={THEMES[3]} cta="Add to bag" tap={tap2} x={570} /></div>
    </>;
  }
  // 6: real, credited photos
  if (t < L(10)) {
    const scenes = [['#9cc7e8', '#f2d9a6', '#6b8f5e'], ['#ffd1a1', '#ff9a76', '#5b3a52'], ['#cfe8ff', '#7aa6c2', '#e9eef2'], ['#e8f0d8', '#a7c48a', '#4d6b3a'], ['#2b3a55', '#f3c96b', '#18223a'], ['#f7e3d4', '#d9a48f', '#7b4d3f']];
    return <>
      <Head t={t} at={L(9)}>Real photos.<br /><span style={{color: MUTE}}>Zero fakes.</span></Head>
      <div style={{position: 'absolute', top: 600, left: 90, right: 90, display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 20}}>
        {scenes.map(([sky, sun, land], i) => <div key={i} style={{height: 300, borderRadius: 26, overflow: 'hidden', position: 'relative', background: `linear-gradient(180deg, ${sky}, ${sun})`, boxShadow: '0 18px 40px rgba(20,30,60,0.18)', ...rise(ease(t, L(9) + 0.2 + i * 0.1, 0.5), 60)}}>
          <div style={{position: 'absolute', left: -40, right: -40, bottom: -60, height: 180, borderRadius: '50% 50% 0 0', background: land}} />
          <div style={{position: 'absolute', left: 12, bottom: 12, padding: '6px 14px', borderRadius: 99, ...glass, boxShadow: 'none', fontFamily: 'Inter', fontWeight: 700, fontSize: 20, color: INK}}>✓ credited</div>
        </div>)}
      </div>
    </>;
  }
  // 7: checked in a real browser at 8 widths
  if (t < L(11)) {
    const widths = [170, 200, 230, 260, 300, 340, 390, 440];
    return <>
      <Head t={t} at={L(10)}>Tested on<br /><span style={{color: BLUE}}>8 screens.</span></Head>
      <div style={{position: 'absolute', top: 600, left: 60, right: 60, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', alignItems: 'flex-end', gap: 18}}>
        {widths.map((w, i) => { const at = L(10) + 1.0 + i * 0.42, ok = t > at; return <div key={i} style={{width: w * 0.62, height: 250 - i * 8, ...glass, borderRadius: 22, position: 'relative', ...rise(ease(t, L(10) + 0.3 + i * 0.06, 0.5), 50)}}>
          <div style={{margin: 12, height: 14, borderRadius: 7, background: 'rgba(22,24,29,0.12)'}} /><div style={{margin: '0 12px', height: 70, borderRadius: 10, background: `${THEMES[2].bg}`}} />
          <div style={{position: 'absolute', right: -12, top: -12, width: 48, height: 48, borderRadius: '50%', background: '#21b35b', color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 30, fontWeight: 800, transform: `scale(${ok ? spring({frame: f - Math.round(at * FPS), fps: FPS, config: {damping: 10}}) : 0})`}}>✓</div>
        </div>; })}
      </div>
      <div style={{position: 'absolute', top: 1160, left: 0, right: 0, textAlign: 'center', ...font, fontWeight: 800, fontSize: 64, color: '#21b35b'}}>{Math.min(8, Math.max(0, Math.floor((t - L(10) - 1.0) / 0.42) + 1))}/8 passed</div>
    </>;
  }
  // 8: one command redesigns your site
  if (t < L(12)) {
    const cmd = '/hallmark redesign ./my-site', typed = cmd.slice(0, Math.max(0, Math.floor((t - L(11) - 0.3) * 22))), wipe = ease(t, L(11) + 2.2, 0.8);
    return <>
      <Head t={t} at={L(11)}>Old site?<br /><span style={{color: MUTE}}>One command.</span></Head>
      <div style={{position: 'absolute', top: 580, left: 90, right: 90, padding: '30px 36px', ...glass, borderRadius: 30, fontFamily: 'ui-monospace, Menlo, monospace', fontSize: 40, color: INK}}>
        <span style={{color: BLUE}}>❯ </span>{typed}<span style={{opacity: Math.floor(t * 2) % 2}}>▍</span>
      </div>
      <div style={{position: 'absolute', top: 720, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
        <div style={{position: 'relative', width: 370, height: 481}}>
          <div style={{position: 'absolute'}}><Slop w={370} /></div>
          <div style={{position: 'absolute', clipPath: `inset(0 ${(1 - wipe) * 100}% 0 0)`}}><Page th={THEMES[4]} w={370} cta="See this season" /></div>
        </div>
      </div>
      <div style={{position: 'absolute', top: 1230, left: 0, right: 0, textAlign: 'center', ...font, fontWeight: 700, fontSize: 40, color: '#21b35b', opacity: ease(t, L(11) + 3.0)}}>✓ your content kept</div>
    </>;
  }
  // 9: open source, ~70k stars
  if (t < L(13)) {
    const n = Math.round(interpolate(t, [L(12) + 0.3, L(13) - 0.4], [0, 69600], {...clamp, easing: (x) => 1 - Math.pow(1 - x, 3)}));
    return <>
      <Head t={t} at={L(12)}>Free.<br /><span style={{color: MUTE}}>Open source.</span></Head>
      <div style={{position: 'absolute', top: 560, left: 110, right: 110, height: 520, ...glass, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', ...rise(ease(t, L(12) + 0.2, 0.7), 80)}}>
        <div style={{...font, fontWeight: 800, fontSize: 170, fontVariantNumeric: 'tabular-nums'}}>{n.toLocaleString('en-US')}</div>
        <div style={{...font, fontWeight: 700, fontSize: 52, color: MUTE}}>★ developers starred it</div>
      </div>
    </>;
  }
  // 10: comment + follow
  const c = 'HALLMARK', typed = c.slice(0, Math.max(0, Math.floor((t - L(13) - 0.6) * 9))), fol = t > L(13) + 3.0;
  return <>
    <Head t={t} at={L(13)} size={140}>Want it?</Head>
    <div style={{position: 'absolute', top: 510, left: 90, right: 90, padding: '34px 40px', ...glass, borderRadius: 40, display: 'flex', alignItems: 'center', gap: 26, ...rise(ease(t, L(13) + 0.2, 0.6), 60)}}>
      <div style={{width: 92, height: 92, borderRadius: '50%', background: 'linear-gradient(135deg,#4c8dff,#a36bff)'}} />
      <div style={{flex: 1, ...font, fontWeight: 800, fontSize: 64}}>{typed || <span style={{color: 'rgba(244,246,251,0.35)', fontWeight: 600}}>Add a comment…</span>}{typed && typed.length < c.length && <span style={{color: BLUE}}>▍</span>}</div>
      <div style={{...font, fontWeight: 800, fontSize: 42, color: typed.length === c.length ? BLUE : 'rgba(91,140,255,0.35)'}}>Post</div>
    </div>
    <div style={{position: 'absolute', top: 700, left: 0, right: 0, textAlign: 'center', ...font, fontWeight: 700, fontSize: 50, color: MUTE, opacity: ease(t, L(13) + 1.5)}}>Comment <b style={{color: INK}}>HALLMARK</b>. I'll send it to you.</div>
    <div style={{position: 'absolute', top: 860, left: 0, right: 0, display: 'flex', justifyContent: 'center', ...rise(ease(t, L(13) + 2.4, 0.6), 60)}}>
      <div style={{padding: '30px 110px', borderRadius: 999, background: fol ? 'rgba(255,255,255,0.14)' : BLUE, color: '#fff', ...font, fontWeight: 800, fontSize: 64, boxShadow: fol ? 'none' : '0 20px 50px rgba(47,107,255,0.45)', transform: `scale(${t > L(13) + 2.9 && t < L(13) + 3.1 ? 0.93 : 1})`}}>{fol ? 'Following ✓' : 'Follow'}</div>
    </div>
    <div style={{position: 'absolute', top: 1060, left: 0, right: 0, textAlign: 'center', ...font, fontWeight: 700, fontSize: 46, color: MUTE, opacity: ease(t, L(13) + 3.2)}}>One new skill like this, every week.</div>
  </>;
}

// Transitions: around each scene change the old scene leaves while the new one arrives, with motion blur,
// instead of a hard cut. The style rotates so no two changes in a row feel the same.
const TR = 0.32; // seconds either side of the change
const STYLES = ['whip', 'zoom', 'rise', 'flip', 'whipBack', 'push'];
const exitStyle = (kind, p) => ({
  whip: {transform: `translateX(${-p * 1150}px) skewX(${p * 8}deg)`, filter: `blur(${p * 22}px)`},
  whipBack: {transform: `translateX(${p * 1150}px) skewX(${-p * 8}deg)`, filter: `blur(${p * 22}px)`},
  zoom: {transform: `scale(${1 + p * 0.9})`, opacity: 1 - p, filter: `blur(${p * 18}px)`},
  rise: {transform: `translateY(${-p * 900}px) scale(${1 - p * 0.1})`, opacity: 1 - p * 0.8, filter: `blur(${p * 14}px)`},
  flip: {transform: `perspective(1600px) rotateY(${-p * 85}deg) translateZ(${-p * 300}px)`, opacity: 1 - p},
  push: {transform: `scale(${1 - p * 0.25}) translateY(${-p * 200}px)`, opacity: 1 - p, filter: `blur(${p * 10}px)`},
}[kind]);
const enterStyle = (kind, p) => { const q = 1 - p; return {
  whip: {transform: `translateX(${q * 1150}px) skewX(${q * 8}deg)`, filter: `blur(${q * 22}px)`},
  whipBack: {transform: `translateX(${-q * 1150}px) skewX(${-q * 8}deg)`, filter: `blur(${q * 22}px)`},
  zoom: {transform: `scale(${0.7 + p * 0.3})`, opacity: p, filter: `blur(${q * 18}px)`},
  rise: {transform: `translateY(${q * 1100}px)`, filter: `blur(${q * 14}px)`},
  flip: {transform: `perspective(1600px) rotateY(${q * 85}deg) translateZ(${-q * 300}px)`, opacity: p},
  push: {transform: `translateY(${q * 1920}px) scale(${0.9 + p * 0.1})`},
}[kind]; };
const Flow = ({t, f}) => {
  const cuts = T.lines.slice(3); // the WAITs (lines 0-2) are one scene
  const k = cuts.findIndex((b) => t > b - TR && t < b + TR);
  if (k < 0) return <Scene t={t} f={f} />;
  const b = cuts[k], p = inOut((t - (b - TR)) / (2 * TR)), kind = STYLES[k % STYLES.length];
  return <>
    <div style={{position: 'absolute', inset: 0, ...exitStyle(kind, p)}}><Scene t={b - 0.001} f={Math.round((b - 0.001) * FPS)} /></div>
    <div style={{position: 'absolute', inset: 0, ...enterStyle(kind, p)}}><Scene t={Math.max(t, b)} f={Math.max(f, Math.round(b * FPS))} /></div>
  </>;
};

export const HallmarkReel = ({audio}) => {
  const f = useCurrentFrame(), t = f / FPS;
  const st = [...T.lines].reverse().find((x) => t >= x) ?? 0, since = t - st;
  const zoom = 1.02 + Math.sin(t * 0.35) * 0.015 + since * 0.006, tilt = Math.sin(t * 0.27) * 0.35; // the camera keeps drifting, never still
  return (
    <AbsoluteFill>
      <Blobs t={t} />
      <div style={{position: 'absolute', inset: 0, transform: `scale(${zoom}) rotate(${tilt}deg)`}}><Flow t={t} f={f} /></div>
      <Captions t={t} />
      <Blob t={t} f={f} />
      {audio && <Audio src={staticFile(audio)} />}
    </AbsoluteFill>
  );
};

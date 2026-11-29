// Guessing reel: "×10 vs CUBED, which breaks all 6 floors first?" Split screen, the whole tower in view.
// Balls do 1 damage per bounce; each broken floor multiplies the BALLS (left ×10, right cubed). Sim: factorialSim.mjs.
import React from 'react';
import {AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame} from 'remotion';
import '@fontsource/montserrat/800.css';
import '@fontsource/montserrat/900.css';
import {DROP, FLOORS, SLAB, R, X0, X1, HP, SIDES, SIM, END, floorY, factorialSeconds} from './factorialSim.mjs';
export {factorialSeconds};

const FPS = 30, clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'};
const SUP = '⁰¹²³⁴⁵⁶⁷⁸⁹';
// commas up to trillions, then 2.4 × 10²⁴ style
const full = (n) => n < 1e15 ? Math.round(n).toLocaleString('en-US') : (() => { const e = Math.floor(Math.log10(n)); return `${(n / 10 ** e).toFixed(1)} × 10${String(e).split('').map((d) => SUP[d]).join('')}`; })();

const Half = ({si, t}) => {
  const side = SIDES[si], sim = SIM[si], fr = sim.frames[Math.min(sim.frames.length - 1, Math.floor(t * 30))];
  const won = sim.done >= 0 && t >= sim.done;
  const mult = sim.events.filter((e) => e.type === 'multiply' && e.t <= t).pop();
  const c = side.color;
  return (
    <svg width={540} height={1920} style={{position: 'absolute', left: si * 540, top: 0}}>
      <defs>
        <radialGradient id={`ball${si}`} cx="0.35" cy="0.3" r="0.8"><stop offset="0" stopColor="#fff" /><stop offset="0.45" stopColor={c} /><stop offset="1" stopColor={c} stopOpacity="0.7" /></radialGradient>
        <filter id={`glow${si}`} x="-0.5" y="-0.5" width="2" height="2"><feGaussianBlur stdDeviation="6" /></filter>
      </defs>
      <rect x={X0 - 6} y={300} width={6} height={floorY(FLOORS - 1) + SLAB - 300} fill={c} opacity={0.55} />
      <rect x={X1} y={300} width={6} height={floorY(FLOORS - 1) + SLAB - 300} fill={c} opacity={0.55} />
      {HP.map((h, L) => {
        const y = floorY(L), br = sim.events.find((e) => e.type === 'break' && e.level === L), age = br ? t - br.t : -1;
        if (age >= 0) return (
          <g key={L}>{Array.from({length: 12}, (_, k) => {
            const vx = (k - 5.5) * 70, vy0 = -250 - (k % 3) * 120, a = Math.min(age, 1.2), px = 270 + vx * a, py = y + vy0 * a + 2400 * a * a;
            return <rect key={k} x={px - 18} y={py} width={36} height={22} fill={c} opacity={Math.max(0, 1 - a * 1.1)} transform={`rotate(${a * (k - 6) * 200} ${px} ${py})`} />;
          })}</g>
        );
        const left = fr.hp[L], pct = left / h, active = fr.level === L && t >= DROP;
        return (
          <g key={L}>
            {active && <rect x={X0 - 4} y={y - 4} width={X1 - X0 + 8} height={SLAB + 8} rx={12} fill={c} opacity={0.35} filter={`url(#glow${si})`} />}
            <rect x={X0} y={y} width={X1 - X0} height={SLAB} rx={10} fill="#10131c" stroke={c} strokeWidth={4} />
            <rect x={X0 + 2} y={y + 2} width={Math.max(0, (X1 - X0 - 4) * pct)} height={SLAB - 4} rx={8} fill={c} opacity={0.28} />
            {pct < 0.999 && Array.from({length: Math.ceil((1 - pct) * 7)}, (_, k) => <line key={k} x1={X0 + 40 + k * 58} y1={y + 4} x2={X0 + 60 + k * 58} y2={y + SLAB - 4} stroke="#fff" strokeOpacity={0.55} strokeWidth={3} />)}
            <text x={270} y={y + SLAB / 2 + 15} textAnchor="middle" fontFamily="Montserrat" fontWeight={900} fontSize={44} fill="#fff">{full(left)}</text>
          </g>
        );
      })}
      {fr.balls.map(([x, y], k) => <circle key={k} cx={x} cy={y} r={R} fill={`url(#ball${si})`} />)}
      {mult && t - mult.t < 1.4 && fr.level < FLOORS && (
        <text x={270} y={floorY(fr.level) - 120} textAnchor="middle" fontFamily="Montserrat" fontWeight={900} fontSize={interpolate(t - mult.t, [0, 0.15], [100, 64], clamp)} fill="#ffe14a"
          stroke="#000" strokeWidth={8} paintOrder="stroke" opacity={interpolate(t - mult.t, [1.0, 1.4], [1, 0], clamp)}>{full(mult.count)} BALLS</text>
      )}
      {won && <text x={270} y={1850} textAnchor="middle" fontFamily="Montserrat" fontWeight={900} fontSize={84} fill="#ffe14a">WINNER</text>}
      {!won && t > END && <text x={270} y={1840} textAnchor="middle" fontFamily="Montserrat" fontWeight={900} fontSize={50} fill="#fff">FLOOR {fr.level + 1}/6</text>}
    </svg>
  );
};

export const Factorial = ({audio}) => {
  const f = useCurrentFrame(), t = f / FPS;
  const count = t < DROP ? Math.ceil(DROP - t) : 0;
  return (
    <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 30%, #1a1f33, #07080d 70%)', fontFamily: 'Montserrat'}}>
      <Half si={0} t={t} />
      <Half si={1} t={t} />
      <div style={{position: 'absolute', left: 537, top: 230, width: 6, height: 1690, background: '#ffffff22'}} />
      <div style={{position: 'absolute', top: 50, left: 0, right: 0, textAlign: 'center', fontWeight: 900, color: '#fff', fontSize: 58, lineHeight: 1.05}}>
        WHICH BREAKS <span style={{color: '#ffe14a'}}>ALL 6 FLOORS</span> FIRST?
      </div>
      {SIDES.map((s, si) => {
        const fr = SIM[si].frames[Math.min(SIM[si].frames.length - 1, f)];
        return (
          <div key={si} style={{position: 'absolute', top: 190, left: si * 540, width: 540, textAlign: 'center'}}>
            <div style={{fontSize: 76, fontWeight: 900, color: s.color, lineHeight: 1, textShadow: `0 0 26px ${s.color}aa`}}>{s.name}</div>
            <div style={{fontSize: 26, fontWeight: 800, color: '#fff', opacity: 0.75, marginTop: 4}}>{s.rule}</div>
            <div style={{fontSize: 38, fontWeight: 900, color: '#fff', marginTop: 6}}>{full(fr.count)} {fr.count === 1 ? 'BALL' : 'BALLS'}</div>
          </div>
        );
      })}
      {t < DROP && (
        <div style={{position: 'absolute', top: 780, left: 0, right: 0, textAlign: 'center', fontWeight: 900, color: '#fff', textShadow: '0 6px 24px #000'}}>
          <div style={{fontSize: 50, background: '#000a', display: 'inline-block', padding: '8px 24px'}}>COMMENT YOUR GUESS</div>
          <div style={{fontSize: 220, color: '#ffe14a', transform: `scale(${1 + (1 - (DROP - t) % 1) * 0.25})`}}>{count}</div>
        </div>
      )}
      {t > END + 1.0 && (() => {
        const w = SIM[0].done >= 0 && SIM[0].done <= END + 0.01 ? 0 : 1, lose = SIM[1 - w].frames[Math.min(SIM[1 - w].frames.length - 1, Math.floor(END * 30))];
        return (
          <AbsoluteFill style={{background: `rgba(5,6,10,${interpolate(t, [END + 1, END + 1.4], [0, 0.85], clamp)})`, justifyContent: 'center', alignItems: 'center', textAlign: 'center', color: '#fff'}}>
            <div style={{opacity: interpolate(t, [END + 1.2, END + 1.5], [0, 1], clamp), padding: '0 70px'}}>
              <div style={{fontSize: 120, fontWeight: 900, color: SIDES[w].color}}>{SIDES[w].name} WINS</div>
              <div style={{fontSize: 46, fontWeight: 800, marginTop: 24, lineHeight: 1.3}}>{SIDES[1 - w].name} was still on floor {lose.level + 1}<br />with {full(lose.count)} balls</div>
              <div style={{fontSize: 42, fontWeight: 800, marginTop: 46, lineHeight: 1.3, opacity: interpolate(t, [END + 2.2, END + 2.6], [0, 1], clamp)}}>
                Cubing starts slow…<br />then <span style={{color: SIDES[1].color}}>explodes</span> past everything
              </div>
              <div style={{fontSize: 54, fontWeight: 900, marginTop: 56, color: '#ffe14a', opacity: interpolate(t, [END + 3.2, END + 3.5], [0, 1], clamp)}}>Did you guess right?</div>
            </div>
          </AbsoluteFill>
        );
      })()}
      {audio && <Audio src={staticFile(audio)} />}
    </AbsoluteFill>
  );
};

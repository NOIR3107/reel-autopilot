// Messi vs Ronaldo color battle (src/reels/colorSim.mjs). Names and colours only, no likenesses.
import React, {useMemo} from 'react';
import {AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame, Easing} from 'remotion';
import '@fontsource/montserrat/800.css';
import '@fontsource/montserrat/900.css';
import {simulate, COLS, ROWS, CELL, FPS} from './colorSim.mjs';

export const BATTLE = {seed: 219, seconds: 45, endCard: 4};
export const battleSeconds = () => BATTLE.seconds + BATTLE.endCard;
const TEAM = [
  {name: 'MESSI', num: 10, cell: '#75AADB', cell2: '#6aa1d4', ball: '#ffffff', ink: '#1b3f7a'},
  {name: 'RONALDO', num: 7, cell: '#D4213D', cell2: '#c91d38', ball: '#0B6B34', ink: '#ffffff'},
];
const CL = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'};
const GX = 60, GY = 330, SC = 960 / (COLS * CELL); // grid placed at 960 px wide

let cache = null;
const getSim = () => cache || (cache = simulate(BATTLE.seed, BATTLE.seconds));

const Star = ({x, y, t}) => {
  const s = 1 + Math.sin(t * 8) * 0.12;
  const pts = Array.from({length: 10}, (_, i) => { const a = -Math.PI / 2 + (i * Math.PI) / 5, r = i % 2 ? 13 : 30; return `${Math.cos(a) * r},${Math.sin(a) * r}`; }).join(' ');
  return <g transform={`translate(${x},${y}) scale(${s}) rotate(${t * 90})`}><circle r={38} fill="#ffd23a" opacity={0.25} /><polygon points={pts} fill="#ffd23a" stroke="#7a5a00" strokeWidth={3} /></g>;
};

export const ColorBattle = ({audio}) => {
  const f = useCurrentFrame(), t = f / FPS;
  const sim = getSim();
  const last = sim.frames.length - 1, fr = sim.frames[Math.min(f, last)];
  const over = f > last;
  const shareA = fr.shareA, pA = Math.round(shareA * 1000) / 10, pB = Math.round((1 - shareA) * 1000) / 10;
  const lead = shareA > 0.5 ? 0 : 1;
  const winner = sim.frames[last].shareA > 0.5 ? 0 : 1;
  // recent star pickups -> "+4 BALLS" pops
  const pops = useMemo(() => sim.events.filter((e) => e.type === 'star'), [sim]);
  const remain = Math.max(0, BATTLE.seconds - t);
  const finalTen = remain <= 10 && !over;
  const shake = finalTen ? Math.sin(t * 40) * (remain < 3 ? 3 : 1) : 0;
  return (
    <AbsoluteFill style={{background: '#0d1018', fontFamily: 'Montserrat'}}>
      {/* name plates + live percentages */}
      <div style={{position: 'absolute', top: 70, left: 40, right: 40, display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
        {[0, 1].map((k) => (
          <div key={k} style={{display: 'flex', alignItems: 'center', gap: 16, flexDirection: k ? 'row-reverse' : 'row', transform: `scale(${lead === k ? 1.06 : 0.96})`, transition: 'none'}}>
            <div style={{width: 92, height: 92, borderRadius: 46, background: TEAM[k].ball, border: `6px solid ${TEAM[k].cell}`, color: TEAM[k].ink, fontSize: 46, fontWeight: 900, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{TEAM[k].num}</div>
            <div style={{textAlign: k ? 'right' : 'left'}}>
              <div style={{color: '#fff', fontSize: 50, fontWeight: 900, lineHeight: 1}}>{TEAM[k].name}</div>
              <div style={{color: TEAM[k].cell, fontSize: 64, fontWeight: 900, lineHeight: 1.05}}>{(k ? pB : pA).toFixed(1)}%</div>
            </div>
          </div>
        ))}
      </div>
      <div style={{position: 'absolute', top: 250, left: 60, right: 60, height: 26, borderRadius: 13, overflow: 'hidden', display: 'flex', background: '#222'}}>
        <div style={{width: `${shareA * 100}%`, background: TEAM[0].cell}} /><div style={{flex: 1, background: TEAM[1].cell}} />
        <div style={{position: 'absolute', left: '50%', top: -4, width: 4, height: 34, background: '#fff', opacity: 0.8}} />
      </div>
      {/* the battlefield */}
      <svg width={1080} height={1500} style={{position: 'absolute', top: 0, left: 0, transform: `translate(${shake}px, 0)`}} viewBox={`0 0 1080 1500`}>
        <g transform={`translate(${GX},${GY}) scale(${SC})`}>
          {Array.from(fr.grid, (team, i) => <rect key={i} x={(i % COLS) * CELL} y={Math.floor(i / COLS) * CELL} width={CELL + 0.5} height={CELL + 0.5} fill={(i + Math.floor(i / COLS)) % 2 ? TEAM[team].cell : TEAM[team].cell2} />)}
          {fr.star && !over && <Star x={fr.star[0]} y={fr.star[1]} t={t} />}
          {fr.balls.map(([team, x, y, temp], i) => (
            <g key={i} transform={`translate(${x},${y})`}>
              <circle r={temp ? 14 : 17} fill={TEAM[team].ball} stroke="#000" strokeOpacity={0.35} strokeWidth={3} />
              {!temp && <text y={7} textAnchor="middle" fontSize={18} fontWeight={900} fill={TEAM[team].ink}>{TEAM[team].num}</text>}
            </g>
          ))}
          {pops.map((e, i) => { const age = t - e.f / FPS; if (age < 0 || age > 1.2) return null; return (
            <text key={i} x={Math.min(COLS * CELL - 150, Math.max(150, e.x))} y={e.y - age * 60} textAnchor="middle" fontSize={56} fontWeight={900} fill="#ffd23a" stroke="#000" strokeWidth={8} paintOrder="stroke" opacity={1 - Math.max(0, age - 0.8) / 0.4}>+4 {TEAM[e.team].name}</text>); })}
        </g>
        <rect x={GX - 4} y={GY - 4} width={968} height={COLS ? ROWS * CELL * SC + 8 : 0} fill="none" stroke="#fff" strokeOpacity={0.25} strokeWidth={4} rx={8} />
      </svg>
      {/* hook and timer */}
      {t < 3 && (
        <div style={{position: 'absolute', top: 760, left: 60, right: 60, textAlign: 'center', transform: `scale(${interpolate(t, [0, 0.25], [1.5, 1], {...CL, easing: Easing.out(Easing.back(2))})})`}}>
          <div style={{fontSize: 120, fontWeight: 900, color: '#fff', WebkitTextStroke: '14px #000', paintOrder: 'stroke fill', lineHeight: 1}}>WHO WINS?</div>
          <div style={{marginTop: 20, fontSize: 56, fontWeight: 900, color: '#ffd23a', WebkitTextStroke: '8px #000', paintOrder: 'stroke fill'}}>comment before it ends 👇</div>
        </div>
      )}
      {finalTen && <div style={{position: 'absolute', top: 1800 - 18, left: 0, right: 0, textAlign: 'center', fontSize: 56, fontWeight: 900, color: '#ff4a4a'}}>FINAL {Math.ceil(remain)} SECONDS</div>}
      {!over && !finalTen && <div style={{position: 'absolute', top: 1790, left: 0, right: 0, textAlign: 'center', fontSize: 60, fontWeight: 900, color: '#fff'}}>0:{String(Math.ceil(remain)).padStart(2, '0')}</div>}
      {over && (
        <AbsoluteFill style={{background: '#000c', justifyContent: 'center', alignItems: 'center', textAlign: 'center'}}>
          <div style={{fontSize: 70, fontWeight: 900, color: TEAM[winner].cell}}>{(winner ? pB : pA).toFixed(1)}%</div>
          <div style={{fontSize: 170, fontWeight: 900, color: '#fff', WebkitTextStroke: '14px #000', paintOrder: 'stroke fill', lineHeight: 1, transform: `scale(${interpolate(f - last, [0, 8], [1.5, 1], CL)})`}}>{TEAM[winner].name}<br />WINS</div>
          <div style={{marginTop: 50, fontSize: 54, fontWeight: 900, color: '#ffd23a'}}>Who should battle next? 👇</div>
          <div style={{marginTop: 40, fontSize: 60, fontWeight: 900, color: '#fff', background: f - last > 45 ? '#3a3f4b' : '#2f8cff', borderRadius: 40, padding: '16px 60px'}}>{f - last > 45 ? 'Following' : 'Follow'}</div>
        </AbsoluteFill>
      )}
      {audio && <Audio src={staticFile(audio)} />}
    </AbsoluteFill>
  );
};

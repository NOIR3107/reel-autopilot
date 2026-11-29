// Guessing reel: "×10 vs FACTORIAL, which smashes through 10 MILLION first?"
// Split screen. Each ball drops onto a stack of 6 floors (HP 10, 1K, 10K, 100K, 1M, 10M). Every bounce deals the ball's
// current number as damage, then the number grows: left ×10 (1, 10, 100...), right n! (1, 2, 6, 24, 120...).
// A floor at 0 HP shatters and the ball falls to the next one. Deterministic, so renders and the sound line up.
import React from 'react';
import {AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame} from 'remotion';
import '@fontsource/montserrat/800.css';
import '@fontsource/montserrat/900.css';

const FPS = 30, clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'};
import {HP, DROP, BALL, GAP, TOP, SIDES, SIM, factorialSeconds} from './factorialSim.mjs';
export {factorialSeconds};
export const factorialEvents = () => SIM.map((s) => s.events.map((e) => ({...e, t: +e.t.toFixed(3)})));

const fmt = (n) => n >= 1e6 ? `${+(n / 1e6).toFixed(n % 1e6 ? 2 : 0)}M` : n >= 1e3 ? `${+(n / 1e3).toFixed(n % 1e3 ? 1 : 0)}K` : `${n}`;
const full = (n) => n.toLocaleString('en-US');

const Half = ({si, t}) => {
  const side = SIDES[si], sim = SIM[si], fr = sim.frames[Math.min(sim.frames.length - 1, Math.floor(t * 30))];
  const won = sim.done >= 0 && t >= sim.done, first = SIM[si].done <= SIM[1 - si].done;
  const lastHit = sim.events.filter((e) => e.type === 'hit' && e.t <= t).pop();
  return (
    <div style={{position: 'absolute', left: si * 540, top: 0, width: 540, height: 1920, overflow: 'hidden'}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: 540, transform: `translateY(${-fr.cam}px)`}}>
        {/* shaft walls */}
        <div style={{position: 'absolute', left: 40, top: 0, width: 6, height: TOP + GAP * 6 + 400, background: `linear-gradient(${side.color}00, ${side.color}88 15%, ${side.color}88)`}} />
        <div style={{position: 'absolute', left: 494, top: 0, width: 6, height: TOP + GAP * 6 + 400, background: `linear-gradient(${side.color}00, ${side.color}88 15%, ${side.color}88)`}} />
        {HP.map((h, L) => {
          const y = TOP + L * GAP, left = fr.hp[L], br = sim.events.find((e) => e.type === 'break' && e.level === L);
          const age = br ? t - br.t : -1, hitNow = sim.events.filter((e) => e.type === 'hit' && e.level === L && e.t <= t).pop();
          const shake = hitNow && t - hitNow.t < 0.15 ? Math.sin((t - hitNow.t) * 120) * 6 : 0;
          if (age >= 0) return (
            <React.Fragment key={L}>{Array.from({length: 10}, (_, k) => {
              const vx = (k - 4.5) * 90, vy0 = -300 - (k % 3) * 160;
              return <div key={k} style={{position: 'absolute', left: 270 + vx * age - 22, top: y + vy0 * age + 2600 * age * age, width: 44, height: 30, background: side.color,
                opacity: Math.max(0, 1 - age * 1.2), transform: `rotate(${age * (k - 5) * 220}deg)`, boxShadow: `0 0 18px ${side.color}`}} />;
            })}</React.Fragment>
          );
          const pct = left / h;
          return (
            <div key={L} style={{position: 'absolute', left: 50 + shake, top: y, width: 440, height: 96, borderRadius: 10, background: '#10131c', border: `4px solid ${side.color}`,
              boxShadow: `0 0 24px ${side.color}66, inset 0 0 30px ${side.color}22`, overflow: 'hidden'}}>
              <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: `${pct * 100}%`, background: `${side.color}33`}} />
              {pct < 0.999 && Array.from({length: Math.ceil((1 - pct) * 6)}, (_, k) => (
                <div key={k} style={{position: 'absolute', left: 60 + k * 60, top: 0, width: 3, height: 96, background: '#fff8', transform: `rotate(${(k % 2 ? 1 : -1) * 25}deg)`}} />
              ))}
              <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Montserrat', fontWeight: 900, fontSize: left >= 1e6 ? 46 : 52, color: '#fff', textShadow: `0 0 12px ${side.color}`}}>
                {full(left)}
              </div>
            </div>
          );
        })}
        {/* ball */}
        {!(won && t > sim.done + 1.2) && (
          <div style={{position: 'absolute', left: 270 - BALL, top: fr.y - BALL, width: BALL * 2, height: BALL * 2, borderRadius: '50%',
            background: `radial-gradient(circle at 35% 30%, #fff, ${side.color} 45%, ${side.color}aa)`, boxShadow: `0 0 40px ${side.color}`,
            display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Montserrat', fontWeight: 900, color: '#0b0d14', fontSize: fr.value >= 1e6 ? 26 : 32}}>
            {fmt(fr.value)}
          </div>
        )}
        {lastHit && t - lastHit.t < 0.6 && (
          <div style={{position: 'absolute', left: 0, right: 0, top: TOP + lastHit.level * GAP - 190 - (t - lastHit.t) * 160, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900,
            fontSize: 54, color: side.color, opacity: 1 - (t - lastHit.t) / 0.6, textShadow: '0 4px 12px #000'}}>-{full(lastHit.dmg)}</div>
        )}
      </div>
      {/* fixed header for this side */}
      <div style={{position: 'absolute', top: 330, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat'}}>
        <div style={{fontSize: 96, fontWeight: 900, color: side.color, textShadow: `0 0 30px ${side.color}aa`}}>{side.name}</div>
        <div style={{fontSize: 34, fontWeight: 800, color: '#fff', opacity: 0.8}}>{si ? '1, 2, 6, 24, 120...' : '1, 10, 100, 1000...'}</div>
        <div style={{fontSize: 38, fontWeight: 800, color: '#fff', marginTop: 10}}>FLOOR {Math.min(fr.level + 1, 6)}/6 · {fr.hits} HITS</div>
      </div>
      {won && (
        <div style={{position: 'absolute', top: 1450, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, fontSize: first ? 84 : 60, color: first ? '#ffe14a' : '#fff',
          transform: `scale(${interpolate(t - sim.done, [0, 0.15], [1.6, 1], clamp)})`, textShadow: '0 6px 20px #000'}}>
          {first ? 'WINNER' : `+${(sim.done - SIM[1 - si].done).toFixed(1)}s`}
        </div>
      )}
    </div>
  );
};

export const Factorial = ({audio}) => {
  const f = useCurrentFrame(), t = f / FPS, end = Math.max(...SIM.map((s) => s.done));
  const winner = SIM[0].done <= SIM[1].done ? 0 : 1;
  const count = t < DROP ? Math.ceil(DROP - t) : 0;
  return (
    <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 30%, #1a1f33, #07080d 70%)'}}>
      <Half si={0} t={t} />
      <Half si={1} t={t} />
      <div style={{position: 'absolute', left: 537, top: 0, width: 6, height: 1920, background: '#ffffff22'}} />
      {/* top title */}
      <div style={{position: 'absolute', top: 110, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, color: '#fff', fontSize: 62, lineHeight: 1.05}}>
        WHICH SMASHES <span style={{color: '#ffe14a'}}>10 MILLION</span><br />FIRST?
      </div>
      {t < DROP && (
        <div style={{position: 'absolute', top: 1150, left: 0, right: 0, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, color: '#fff', textShadow: '0 6px 24px #000'}}>
          <div style={{fontSize: 48, opacity: 0.9}}>COMMENT YOUR GUESS</div>
          <div style={{fontSize: 200, color: '#ffe14a', transform: `scale(${1 + (1 - (DROP - t) % 1) * 0.25})`}}>{count}</div>
        </div>
      )}
      {t > end + 1.0 && (
        <AbsoluteFill style={{background: `rgba(5,6,10,${interpolate(t, [end + 1, end + 1.4], [0, 0.82], clamp)})`, justifyContent: 'center', alignItems: 'center', fontFamily: 'Montserrat', textAlign: 'center', color: '#fff'}}>
          <div style={{opacity: interpolate(t, [end + 1.2, end + 1.5], [0, 1], clamp), padding: '0 70px'}}>
            <div style={{fontSize: 120, fontWeight: 900, color: SIDES[winner].color}}>{SIDES[winner].name} WINS</div>
            <div style={{fontSize: 46, fontWeight: 800, marginTop: 30, lineHeight: 1.25}}>
              {SIM[winner].frames.length && `${SIM[winner].events.filter((e) => e.type === 'hit').length} hits vs ${SIM[1 - winner].events.filter((e) => e.type === 'hit').length}`}
            </div>
            <div style={{fontSize: 44, fontWeight: 800, marginTop: 50, lineHeight: 1.3, opacity: interpolate(t, [end + 2.0, end + 2.4], [0, 1], clamp)}}>
              But keep going and <span style={{color: SIDES[1].color}}>n!</span> takes over<br />after <span style={{color: '#ffe14a'}}>25 steps</span>
            </div>
            <div style={{fontSize: 52, fontWeight: 900, marginTop: 60, color: '#ffe14a', opacity: interpolate(t, [end + 2.8, end + 3.1], [0, 1], clamp)}}>Did you guess right?</div>
          </div>
        </AbsoluteFill>
      )}
      {audio && <Audio src={staticFile(audio)} />}
    </AbsoluteFill>
  );
};

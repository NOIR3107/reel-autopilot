// Pipton, episode 1: Mayor Pip's city builder. Every follower is a citizen and brings $1,000.
// Isometric (orthographic) view, flat cartoon shading, timed to series/pipton/ep1-timing.json.
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import React, {useLayoutEffect, useMemo} from 'react';
import * as THREE from 'three';
import {AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame, Easing} from 'remotion';
import '@fontsource/montserrat/800.css';
import '@fontsource/montserrat/900.css';
import timing from '../../series/pipton/ep1-timing.json';

const FPS = 30, CL = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'};
const L = timing.lines, lt = (i) => L[Math.min(i, L.length - 1)];
export const piptonSeconds = () => timing.dur;
const FOLLOWERS = 67, HOUSE = 25000, APTS = 50000;
const ease = Easing.out(Easing.cubic);

const IsoCam = ({zoom, at}) => {
  const {camera} = useThree();
  useLayoutEffect(() => {
    camera.position.set(at[0] + 30, 30, at[2] + 30); camera.zoom = zoom; camera.near = 0.1; camera.far = 200;
    camera.lookAt(at[0], 0, at[2]); camera.updateProjectionMatrix();
  });
  return null;
};
const Mat = ({c}) => <meshLambertMaterial color={c} />;
// seeded scatter
const rnd = (i) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

const Tree = ({p, s = 1, kind = 0}) => (
  <group position={p} scale={s}>
    <mesh position={[0, 0.35, 0]} castShadow><cylinderGeometry args={[0.08, 0.1, 0.7, 6]} /><Mat c="#6b4a2e" /></mesh>
    {kind === 0
      ? <><mesh position={[0, 1.05, 0]} castShadow><sphereGeometry args={[0.55, 10, 8]} /><Mat c="#6f9a3a" /></mesh><mesh position={[0.18, 1.3, 0.12]} castShadow><sphereGeometry args={[0.36, 10, 8]} /><Mat c="#82ad45" /></mesh></>
      : <><mesh position={[0, 1.0, 0]} castShadow><coneGeometry args={[0.5, 1.1, 7]} /><Mat c="#3f6b3a" /></mesh><mesh position={[0, 1.55, 0]} castShadow><coneGeometry args={[0.36, 0.8, 7]} /><Mat c="#4b7a42" /></mesh></>}
  </group>
);
// triangle for the house's gable ends (x across the house, y up)
const GABLE = (() => { const sh = new THREE.Shape(); sh.moveTo(-0.65, 0); sh.lineTo(0.65, 0); sh.lineTo(0, 0.5); sh.closePath(); return sh; })();
const Rock = ({p}) => <mesh position={p}><dodecahedronGeometry args={[0.14, 0]} /><Mat c="#a9a99a" /></mesh>;

// a citizen: body, head, little legs swinging when walking
const Citizen = ({p, c, skin, walk, ry = 0}) => (
  <group position={p} rotation={[0, ry, 0]}>
    {[-1, 1].map((sd) => <mesh key={sd} position={[sd * 0.06, 0.12, Math.sin(walk + (sd > 0 ? Math.PI : 0)) * 0.05]}><boxGeometry args={[0.07, 0.24, 0.07]} /><Mat c="#2c2f3a" /></mesh>)}
    <mesh position={[0, 0.36, 0]} castShadow><capsuleGeometry args={[0.11, 0.18, 3, 8]} /><Mat c={c} /></mesh>
    <mesh position={[0, 0.62, 0]} castShadow><sphereGeometry args={[0.1, 10, 8]} /><Mat c={skin} /></mesh>
  </group>
);
// Mayor Pip: round, green suit, tall green top hat with a gold band, sash
const Mayor = ({p, t, wave = 0}) => (
  <group position={p} rotation={[0, Math.PI / 4, 0]}>
    {[-1, 1].map((sd) => <mesh key={sd} position={[sd * 0.08, 0.14, 0]}><boxGeometry args={[0.09, 0.28, 0.09]} /><Mat c="#1f2a22" /></mesh>)}
    <mesh position={[0, 0.46, 0]} castShadow><capsuleGeometry args={[0.16, 0.24, 3, 10]} /><Mat c="#2f7a4a" /></mesh>
    <mesh position={[0, 0.48, 0.02]} rotation={[0, 0, 0.6]}><boxGeometry args={[0.05, 0.42, 0.34]} /><Mat c="#f2c418" /></mesh>
    <mesh position={[0, 0.8, 0]} castShadow><sphereGeometry args={[0.13, 12, 10]} /><Mat c="#f1c59b" /></mesh>
    <mesh position={[0, 0.76, 0.12]}><boxGeometry args={[0.12, 0.03, 0.03]} /><Mat c="#5a3a22" /></mesh>
    <mesh position={[0, 0.93, 0]}><cylinderGeometry args={[0.2, 0.2, 0.03, 16]} /><Mat c="#173d27" /></mesh>
    <mesh position={[0, 1.08, 0]} castShadow><cylinderGeometry args={[0.12, 0.12, 0.28, 16]} /><Mat c="#1f5a36" /></mesh>
    <mesh position={[0, 0.99, 0]}><cylinderGeometry args={[0.125, 0.125, 0.05, 16]} /><Mat c="#f2c418" /></mesh>
    <group position={[0.2, 0.62, 0]} rotation={[0, 0, wave ? -2.4 + Math.sin(t * 10) * 0.35 : 0.2]}><mesh position={[0, -0.12, 0]}><boxGeometry args={[0.07, 0.26, 0.07]} /><Mat c="#2f7a4a" /></mesh></group>
  </group>
);
const House = ({p, s = 1, roof = '#5a5568', wall = '#f3ead2'}) => (
  <group position={p} scale={s}>
    <mesh position={[0, 0.5, 0]} castShadow receiveShadow><boxGeometry args={[1.6, 1, 1.3]} /><Mat c={wall} /></mesh>
    {/* gable roof: two sloped slabs with an overhang, triangle ends in the wall colour, a ridge cap */}
    <mesh position={[-0.8, 1.0, 0]} rotation={[0, Math.PI / 2, 0]} castShadow><extrudeGeometry args={[GABLE, {depth: 1.6, bevelEnabled: false}]} /><Mat c={wall} /></mesh>
    {[-1, 1].map((sd) => <mesh key={sd} position={[0, 1.25, sd * 0.36]} rotation={[sd * 0.62, 0, 0]} castShadow><boxGeometry args={[1.9, 0.07, 0.98]} /><Mat c={roof} /></mesh>)}
    <mesh position={[0, 1.53, 0]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.05, 0.05, 1.92, 8]} /><Mat c="#3e3a48" /></mesh>
    {[-1, 1].map((sd) => <mesh key={`e${sd}`} position={[0, 0.98, sd * 0.86]}><boxGeometry args={[1.92, 0.05, 0.06]} /><Mat c="#f7f2e4" /></mesh>)}
    <mesh position={[0.45, 1.45, -0.25]} castShadow><boxGeometry args={[0.18, 0.5, 0.18]} /><Mat c="#9a4a32" /></mesh>
    <mesh position={[0, 0.32, 0.66]}><boxGeometry args={[0.3, 0.6, 0.02]} /><Mat c="#6b4a2e" /></mesh>
    {[-0.5, 0.5].map((x) => <mesh key={x} position={[x, 0.6, 0.66]}><boxGeometry args={[0.3, 0.28, 0.02]} /><meshBasicMaterial color="#ffe6a3" /></mesh>)}
    {[-0.3, 0.3].map((z) => <mesh key={z} position={[0.81, 0.6, z]}><boxGeometry args={[0.02, 0.28, 0.3]} /><meshBasicMaterial color="#ffe6a3" /></mesh>)}
  </group>
);
// apartment block that rises floor by floor (k: 0..1)
const Apartments = ({p, k}) => {
  const floors = 6, shown = Math.min(floors, Math.floor(k * floors + 0.999));
  return (
    <group position={p}>
      <mesh position={[0, 0.04, 0]} receiveShadow><boxGeometry args={[3.2, 0.08, 2.4]} /><Mat c="#b7b2a3" /></mesh>
      {Array.from({length: shown}, (_, f) => { const drop = f === shown - 1 ? (1 - ((k * floors) % 1 || 1)) * 0.6 : 0; return (
        <group key={f} position={[0, 0.08 + f * 0.62 + drop, 0]}>
          <mesh position={[0, 0.31, 0]} castShadow receiveShadow><boxGeometry args={[2.6, 0.62, 1.9]} /><Mat c={f % 2 ? '#e9dcc0' : '#efe4cb'} /></mesh>
          {[-0.9, -0.3, 0.3, 0.9].map((x) => <mesh key={x} position={[x, 0.33, 0.96]}><boxGeometry args={[0.36, 0.34, 0.02]} /><meshBasicMaterial color={(f + x * 10) % 3 > 1 ? '#ffe6a3' : '#7fa8c9'} /></mesh>)}
          {[-0.55, 0, 0.55].map((z) => <mesh key={z} position={[1.31, 0.33, z]}><boxGeometry args={[0.02, 0.34, 0.32]} /><meshBasicMaterial color="#7fa8c9" /></mesh>)}
          <mesh position={[0, 0.02, 1.0]}><boxGeometry args={[2.7, 0.05, 0.12]} /><Mat c="#c9b996" /></mesh>
        </group>); })}
      {shown === floors && <><mesh position={[0, 0.08 + floors * 0.62 + 0.05, 0]}><boxGeometry args={[2.7, 0.1, 2.0]} /><Mat c="#8a8478" /></mesh>
        <mesh position={[0.7, 0.08 + floors * 0.62 + 0.3, -0.4]}><boxGeometry args={[0.5, 0.4, 0.5]} /><Mat c="#9aa0a8" /></mesh>
        <mesh position={[0, 0.5, 1.0]}><boxGeometry args={[0.5, 0.8, 0.04]} /><Mat c="#5a4030" /></mesh></>}
    </group>
  );
};
const Sign = ({p, text}) => {
  const tex = useMemo(() => { const c = document.createElement('canvas'); c.width = 512; c.height = 128; const g = c.getContext('2d'); g.fillStyle = '#1f2a44'; g.fillRect(0, 0, 512, 128); g.fillStyle = '#fff'; g.font = '900 64px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 256, 66); const x = new THREE.CanvasTexture(c); x.colorSpace = THREE.SRGBColorSpace; return x; }, [text]);
  return (
    <group position={p} rotation={[0, Math.PI / 4, 0]}>
      {[-0.5, 0.5].map((x) => <mesh key={x} position={[x, 0.4, 0]}><boxGeometry args={[0.06, 0.8, 0.06]} /><Mat c="#555" /></mesh>)}
      <mesh position={[0, 0.85, 0]}><boxGeometry args={[1.4, 0.36, 0.05]} /><meshBasicMaterial map={tex} /></mesh>
    </group>
  );
};

const PEOPLE = Array.from({length: FOLLOWERS}, (_, i) => ({
  c: ['#e74c3c', '#3498db', '#f1c40f', '#9b59b6', '#1abc9c', '#e67e22', '#ecf0f1', '#2ecc71', '#fd79a8'][i % 9],
  skin: ['#f1c59b', '#c68b59', '#8d5a3b', '#e0ac85'][(i * 7) % 4],
  lane: (rnd(i) - 0.5) * 1.1, lag: i * 0.11 + rnd(i + 9) * 0.3,
}));

const Scene = ({t}) => {
  const trees = useMemo(() => Array.from({length: 140}, (_, i) => {
    const x = (rnd(i) - 0.5) * 46, z = (rnd(i + 500) - 0.5) * 46;
    if (Math.abs(z - 3) < 2.2 || (Math.abs(x) < 5 && z > -6 && z < 2.5)) return null; // road + town plot
    return {p: [x, 0, z], s: 0.7 + rnd(i + 99) * 0.6, k: rnd(i + 7) > 0.72 ? 1 : 0};
  }).filter(Boolean), []);
  const housesIn = t >= lt(5), aptK = interpolate(t, [lt(7) + 0.6, lt(8) - 0.2], [0, 1], CL);
  const walkInto = interpolate(t, [lt(8), lt(9)], [0, 1], CL); // crowd walks into the apartments
  return (
    <>
      <hemisphereLight args={['#fff8e6', '#5b6b2a', 1.4]} />
      <directionalLight position={[-12, 22, 8]} intensity={1.6} castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-25} shadow-camera-right={25} shadow-camera-top={25} shadow-camera-bottom={-25} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[120, 120]} /><Mat c="#8b9a45" /></mesh>
      {Array.from({length: 60}, (_, i) => <mesh key={i} position={[(rnd(i + 3) - 0.5) * 40, 0.01, (rnd(i + 33) - 0.5) * 40]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[0.5 + rnd(i) * 1.2, 12]} /><Mat c={i % 2 ? '#93a24c' : '#80903f'} /></mesh>)}
      {/* road */}
      <mesh position={[0, 0.02, 3]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[120, 2.4]} /><Mat c="#45474f" /></mesh>
      {[-1, 1].map((sd) => <mesh key={sd} position={[0, 0.025, 3 + sd * 1.25]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[120, 0.12]} /><Mat c="#c9c3b0" /></mesh>)}
      {Array.from({length: 40}, (_, i) => <mesh key={i} position={[-60 + i * 3, 0.03, 3]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[1.2, 0.1]} /><meshBasicMaterial color="#f4f1e6" /></mesh>)}
      {/* town plot: a dirt patch with a path to the road */}
      <mesh position={[0, 0.015, -2]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[9, 7]} /><Mat c="#a9a36a" /></mesh>
      {trees.map((tr, i) => <Tree key={i} p={tr.p} s={tr.s} kind={tr.k} />)}
      {Array.from({length: 20}, (_, i) => <Rock key={i} p={[(rnd(i + 70) - 0.5) * 40, 0.05, (rnd(i + 170) - 0.5) * 40]} />)}
      <Sign p={[4.8, 0, 1.3]} text="PIPTON" />
      <Mayor p={[3.9, 0, 0.9]} t={t} wave={t < lt(1) || t > lt(10)} />
      {housesIn && [[-2.6, -1.6], [2.4, -1.6]].map(([x, z], k) => { const pop = interpolate(t, [lt(5) + k * 0.35, lt(5) + k * 0.35 + 0.3], [0, 1], {...CL, easing: Easing.out(Easing.back(2))}); return pop > 0 && <House key={k} p={[x, 0, z]} s={pop} />; })}
      {t >= lt(7) && <Apartments p={[0, 0, -3.6]} k={aptK} />}
      {/* the crowd walks in along the road from the left, then gathers by the plot */}
      {t >= lt(1) && PEOPLE.map((pp, i) => {
        const tt = t - lt(1) - pp.lag, x = Math.min(-0.6 + (i % 12) * 0.32, -26 + tt * 6.5), arrived = -26 + tt * 6.5 > -0.6 + (i % 12) * 0.32;
        let pos = [x, 0.03, 2.2 + pp.lane * 0.6 - (arrived ? Math.floor(i / 12) * 0.32 : 0)];
        if (walkInto > 0) { const w = Math.min(1, walkInto * 1.6 - (i / FOLLOWERS) * 0.6); if (w > 0) pos = [pos[0] * (1 - w), 0.03, pos[2] + (-2.5 - pos[2]) * w]; if (w >= 1) return null; }
        return <Citizen key={i} p={pos} c={pp.c} skin={pp.skin} walk={arrived && walkInto === 0 ? 0 : t * 14 + i} ry={walkInto > 0 ? Math.PI : Math.PI / 2} />;
      })}
    </>
  );
};

const money = (n) => '$' + Math.round(n).toLocaleString('en-US');
const Pill = ({icon, label, value, w = 430}) => (
  <div style={{display: 'flex', alignItems: 'center', gap: 18, background: '#1d2330e8', borderRadius: 60, padding: '14px 30px 14px 16px', width: w, boxShadow: '0 8px 24px #0006'}}>
    <div style={{width: 64, height: 64, borderRadius: 32, background: icon === '$' ? '#e0a82e' : '#3a6fd8', color: '#fff', fontSize: 38, fontWeight: 900, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{icon === '$' ? '$' : '●'}</div>
    <div><div style={{fontSize: 26, color: '#aeb6c6', fontWeight: 800}}>{label}</div><div style={{fontSize: 52, color: '#fff', fontWeight: 900, lineHeight: 1}}>{value}</div></div>
  </div>
);
const Card = ({children, style, pop = 1}) => (
  <div style={{position: 'absolute', left: 90, right: 90, background: '#1d2330f2', border: '6px solid #e0a82e', borderRadius: 34, padding: '34px 40px', color: '#fff', fontWeight: 900, textAlign: 'center', boxShadow: '0 20px 50px #0008', transform: `scale(${pop})`, ...style}}>{children}</div>
);

export const Pipton = ({audio}) => {
  const f = useCurrentFrame(), t = f / FPS;
  // numbers on the HUD
  const citizens = t < lt(1) ? 0 : Math.round(interpolate(t, [lt(1), lt(2) - 0.2], [0, FOLLOWERS], {...CL, easing: ease}));
  const cash = t < lt(2) ? 0 : t < lt(7) + 0.6 ? interpolate(t, [lt(2) + 0.3, lt(3) + 0.4], [0, FOLLOWERS * 1000], {...CL, easing: ease}) : interpolate(t, [lt(7) + 0.6, lt(7) + 1.4], [FOLLOWERS * 1000, FOLLOWERS * 1000 - APTS], CL);
  const homes = t < lt(5) ? 0 : t < lt(8) ? 8 : Math.round(interpolate(t, [lt(8), lt(9)], [8, FOLLOWERS], CL));
  const zoom = t < lt(1) ? interpolate(t, [0, lt(1)], [150, 130], CL) : t < lt(4) ? 105 : t < lt(7) ? 125 : t < lt(9) ? 100 : 88;
  const at = t < lt(1) ? [-1.4, 0, -2.6] : t < lt(2) ? [-5 + (t - lt(1)) * 1.4, 0, -2.2] : t < lt(7) ? [-2.6, 0, -3.6] : [-2.8, 0, -4.4];
  const pop = (s) => interpolate(t - s, [0, 0.25], [0.6, 1], {...CL, easing: Easing.out(Easing.back(2))});
  const word = [...timing.words].reverse().find(([, st]) => t >= st);
  const end = t >= lt(11);
  const yellow = /^(\$?[\d,]+|zero|sixty-seven|thousand|waitlist|follow|comment|apartment|enough)/i;
  return (
    <AbsoluteFill style={{background: '#8b9a45', fontFamily: 'Montserrat'}}>
      <ThreeCanvas width={1080} height={1920} shadows orthographic camera={{position: [30, 30, 30], zoom: 80}}>
        <IsoCam zoom={zoom} at={at} />
        <color attach="background" args={['#8b9a45']} />
        <Scene t={t} />
      </ThreeCanvas>
      {/* HUD */}
      <div style={{position: 'absolute', top: 120, left: 50, right: 50, display: 'flex', justifyContent: 'space-between'}}>
        <Pill icon="$" label="CITY CASH" value={money(cash)} /><Pill icon="p" label="CITIZENS" value={citizens} w={400} />
      </div>
      <div style={{position: 'absolute', top: 270, left: 200, right: 200, background: '#1d2330e8', borderRadius: 40, padding: '12px 26px', display: 'flex', alignItems: 'center', gap: 18}}>
        <div style={{color: '#fff', fontSize: 30, fontWeight: 900, whiteSpace: 'nowrap'}}>HOMES {homes} / {citizens}</div>
        <div style={{flex: 1, height: 16, background: '#3a4152', borderRadius: 8, overflow: 'hidden'}}><div style={{width: `${citizens ? (homes / citizens) * 100 : 0}%`, height: '100%', background: homes >= citizens && citizens ? '#3ccf6a' : '#e74c3c'}} /></div>
      </div>
      {t < lt(1) && (
        <Card style={{top: 400}} pop={pop(0)}>
          <div style={{fontSize: 92, letterSpacing: 2}}>MAYOR PIP</div>
          <div style={{display: 'inline-block', marginTop: 10, background: '#e74c3c', borderRadius: 30, padding: '6px 28px', fontSize: 40}}>EPISODE 1</div>
          <div style={{marginTop: 26, fontSize: 34, color: '#e0a82e'}}>★ CITIZENS ★</div>
          <div style={{fontSize: 100, display: 'flex', justifyContent: 'center', gap: 50}}><span>0</span><span style={{color: '#e0a82e'}}>→</span><span>?</span></div>
        </Card>
      )}
      {t >= lt(2) && t < lt(4) && (
        <Card style={{top: 420}} pop={pop(lt(2))}>
          <div style={{fontSize: 44, color: '#aeb6c6'}}>NEW FOLLOWERS</div>
          <div style={{fontSize: 110}}>{FOLLOWERS} <span style={{fontSize: 70, color: '#e0a82e'}}>× $1,000</span></div>
          <div style={{height: 5, background: '#3a4152', margin: '16px 0'}} />
          <div style={{fontSize: 120, color: '#3ccf6a'}}>+{money(cash)}</div>
        </Card>
      )}
      {t >= lt(4) && t < lt(7) && (
        <Card style={{top: 420, borderColor: t >= lt(6) ? '#e74c3c' : '#e0a82e'}} pop={pop(lt(4))}>
          <div style={{fontSize: 52, color: '#aeb6c6'}}>{t >= lt(5) ? '2 HOUSES' : 'HOUSE'}</div>
          <div style={{fontSize: 130}}>{money(t >= lt(5) ? HOUSE * 2 : HOUSE)}</div>
          {t >= lt(5) && <div style={{fontSize: 48, color: '#ffb3a8'}}>= 8 beds for {FOLLOWERS} people</div>}
          {t >= lt(6) && <div style={{position: 'absolute', left: 60, right: 60, bottom: -110, background: '#e74c3c', color: '#fff', fontSize: 100, border: '8px solid #fff', borderRadius: 18, transform: `rotate(-6deg) scale(${interpolate(t - lt(6), [0, 0.18], [2, 1], CL)})`}}>NOT ENOUGH</div>}
        </Card>
      )}
      {t >= lt(7) && t < lt(9) && (
        <Card style={{top: 420}} pop={pop(lt(7))}>
          <div style={{fontSize: 52, color: '#aeb6c6'}}>APARTMENTS</div>
          <div style={{fontSize: 130}}>{money(APTS)}</div>
          <div style={{fontSize: 48, color: '#3ccf6a'}}>homes for all {FOLLOWERS}</div>
        </Card>
      )}
      {t >= lt(9) && t < lt(11) && (
        <Card style={{top: 380, textAlign: 'left'}} pop={pop(lt(9))}>
          <div style={{fontSize: 80, color: '#e0a82e', textAlign: 'center', marginBottom: 14}}>WAITLIST</div>
          {Array.from({length: 7}, (_, i) => (
            <div key={i} style={{display: 'flex', justifyContent: 'space-between', fontSize: 40, padding: '10px 6px', borderTop: i ? '2px solid #2f3646' : 'none', color: i === 0 && t >= lt(10) ? '#fff' : '#7b8496'}}>
              <span>{i + 1}&nbsp;&nbsp;{i === 0 && t >= lt(10) ? 'YOUR IDEA HERE' : '. . . . . . .'}</span><span>{i === 0 && t >= lt(10) ? '@you' : ''}</span>
            </div>
          ))}
        </Card>
      )}
      {word && !end && (
        <div style={{position: 'absolute', top: 1360, left: 40, right: 40, textAlign: 'center', fontSize: 104, fontWeight: 900, color: yellow.test(word[0]) ? '#ffd23a' : '#fff', WebkitTextStroke: '12px #111', paintOrder: 'stroke fill', transform: `scale(${interpolate(t - word[1], [0, 0.07], [1.15, 1], CL)})`}}>{word[0]}</div>
      )}
      {end && (
        <AbsoluteFill style={{background: '#000a', justifyContent: 'center', alignItems: 'center', color: '#fff', fontWeight: 900, textAlign: 'center'}}>
          <div style={{fontSize: 64, color: '#e0a82e'}}>PIPTON NEEDS YOU</div>
          <div style={{fontSize: 150, WebkitTextStroke: '12px #111', paintOrder: 'stroke fill', transform: `scale(${interpolate(t - lt(11), [0, 0.2], [1.4, 1], CL)})`}}>MOVE IN</div>
          <div style={{marginTop: 40, fontSize: 64, background: t - lt(11) > 1.0 ? '#3a3f4b' : '#2f8cff', borderRadius: 40, padding: '18px 60px'}}>{t - lt(11) > 1.0 ? 'Following' : 'Follow'}</div>
        </AbsoluteFill>
      )}
      {audio && <Audio src={staticFile(audio)} />}
    </AbsoluteFill>
  );
};

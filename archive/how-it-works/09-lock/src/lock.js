// Pin-tumbler lock cut in half (cut face at z = 0, looking from +z), its key, a padlock and a camera.
import * as THREE from 'three';

const M = (g, m, p = [0, 0, 0], r = [0, 0, 0]) => { const o = new THREE.Mesh(g, m); o.position.set(...p); o.rotation.set(...r); return o; };
const sh = o => { o.traverse(c => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } }); return o; };
export const PX = [-0.7, -0.35, 0, 0.35, 0.7];        // pin positions along x
export const LK = [0.30, 0.22, 0.36, 0.26, 0.32];      // key-pin lengths
export const SHEAR = 0.34;                             // top of the plug
export const RIGHT = LK.map(l => SHEAR - l);           // key heights that line every split up with the shear line
export const WRONG = RIGHT.map((h, i) => h + [0, 0, 0.09, 0, -0.04][i]);
const D = 0.5, Z0 = -D;                                // extrude depth, back face

function rectShape(x0, y0, x1, y1) { const s = new THREE.Shape(); s.moveTo(x0, y0); s.lineTo(x1, y0); s.lineTo(x1, y1); s.lineTo(x0, y1); s.closePath(); return s; }
function rectHole(x0, y0, x1, y1) { const s = new THREE.Path(); s.moveTo(x0, y0); s.lineTo(x0, y1); s.lineTo(x1, y1); s.lineTo(x1, y0); s.closePath(); return s; }
const ext = s => { const g = new THREE.ExtrudeGeometry(s, { depth: D, bevelEnabled: false }); g.translate(0, 0, Z0); return g; };

// key profile: height of the key's top edge at x (key frame: tip at x = 1.0)
export function keyProfile(cuts) {
  return x => {
    if (x > 1.05 || x < -1.3) return -0.4;
    if (x > 0.85) return lerp(cuts[4], -0.15, (x - 0.85) / 0.2);
    for (let i = 0; i < PX.length - 1; i++) if (x >= PX[i] && x <= PX[i + 1]) { const k = (x - PX[i]) / (PX[i + 1] - PX[i]); const mid = Math.max(cuts[i], cuts[i + 1]) + 0.07; return k < 0.5 ? lerp(cuts[i], mid, k * 2) : lerp(mid, cuts[i + 1], (k - 0.5) * 2); }
    return x < PX[0] ? Math.max(cuts[0], 0.12) : cuts[4];
  };
}
const lerp = (a, b, k) => a + (b - a) * k;

export function key(cuts, color = 0xe0b24a) {
  const prof = keyProfile(cuts), s = new THREE.Shape();
  s.moveTo(-1.3, -0.2); s.lineTo(1.05, -0.2);
  for (let i = 0; i <= 80; i++) { const x = 1.05 - i * 2.35 / 80; s.lineTo(x, Math.max(-0.15, prof(x))); }
  s.lineTo(-1.3, 0.2); s.lineTo(-1.6, 0.2); s.lineTo(-1.6, -0.2); s.closePath();
  const g = new THREE.Group();
  const m = new THREE.MeshPhysicalMaterial({ color, metalness: 1, roughness: 0.25 });
  const blade = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: 0.08, bevelEnabled: false }), m); blade.position.z = -0.29; g.add(blade);
  const bow = M(new THREE.TorusGeometry(0.32, 0.1, 16, 48), m, [-1.95, 0, -0.25]); g.add(bow);
  g.prof = prof;
  return sh(g);
}

export function lockCut() {
  const g = new THREE.Group();
  const brass = new THREE.MeshPhysicalMaterial({ color: 0xc9a046, metalness: 1, roughness: 0.3 });
  const plugM = new THREE.MeshPhysicalMaterial({ color: 0xb8bec6, metalness: 1, roughness: 0.3, emissive: 0xF08A5D, emissiveIntensity: 0 });
  // housing: top block with pin channels, bottom strip
  const top = rectShape(-1.2, SHEAR + 0.02, 1.2, 1.15); PX.forEach(x => top.holes.push(rectHole(x - 0.07, SHEAR + 0.03, x + 0.07, 1.0)));
  g.add(new THREE.Mesh(ext(top), brass));
  g.add(new THREE.Mesh(ext(rectShape(-1.2, -0.5, 1.2, -SHEAR - 0.02)), brass));
  // plug (rotates about x): band with pin holes and a keyway
  const plug = new THREE.Group(); g.add(plug);
  const up = rectShape(-1.15, 0.15, 1.1, SHEAR); PX.forEach(x => up.holes.push(rectHole(x - 0.07, 0.15 + 0.001, x + 0.07, SHEAR - 0.001))); // the gap below 0.15 is the keyway
  plug.add(new THREE.Mesh(ext(up), plugM));
  plug.add(new THREE.Mesh(ext(rectShape(-1.15, -SHEAR, 1.1, -0.24)), plugM));
  // pins: key pin (red-brass), driver pin (steel), spring
  const kpM = new THREE.MeshPhysicalMaterial({ color: 0xd9733a, metalness: 0.9, roughness: 0.3, emissive: 0xff2a2a, emissiveIntensity: 0 });
  const dpM = new THREE.MeshPhysicalMaterial({ color: 0xdfe4ea, metalness: 1, roughness: 0.2 });
  const spM = new THREE.MeshStandardMaterial({ color: 0x9aa0a8, metalness: 0.8, roughness: 0.3 });
  const pins = PX.map((x, i) => {
    const kp = M(new THREE.CylinderGeometry(0.055, 0.055, LK[i], 24), kpM.clone(), [x, 0, -0.25]);
    kp.add(M(new THREE.ConeGeometry(0.055, 0.05, 24), kp.material, [0, -LK[i] / 2 - 0.02, 0], [Math.PI, 0, 0]));
    const dp = M(new THREE.CylinderGeometry(0.055, 0.055, 0.3, 24), dpM, [x, 0, -0.25]);
    const pts = []; for (let k = 0; k <= 120; k++) { const a = k / 120 * Math.PI * 2 * 7; pts.push(new THREE.Vector3(Math.cos(a) * 0.045, k / 120, Math.sin(a) * 0.045)); }
    const sp = M(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 240, 0.008, 6), spM, [x, 0, -0.25]);
    g.add(kp); g.add(dp); g.add(sp);
    return { kp, dp, sp, L: LK[i] };
  });
  // shear line glow
  const shear = M(new THREE.BoxGeometry(2.5, 0.012, 0.01), new THREE.MeshBasicMaterial({ color: 0x58ffa0, transparent: true, opacity: 0, toneMapped: false }), [0, SHEAR, 0.01]); g.add(shear);
  // set: plug angle, key heights under each pin (null = no key, pins resting), drop (0..1 pins falling in)
  g.set = ({ angle = 0, heights = null, drop = 1, keyX = 0, prof = null, glowPin = -1, glow = 0, shearK = 0, plugGlow = 0 }) => {
    plug.rotation.x = angle;
    pins.forEach((p, i) => {
      let base = heights ? heights[i] : -0.1;                      // bottom of the key pin
      if (prof) base = Math.max(-0.1, prof(PX[i] - keyX));
      base += (1 - drop) * 0.6;
      p.kp.position.y = base + p.L / 2;
      p.dp.position.y = base + p.L + 0.15;
      const s0 = base + p.L + 0.3; p.sp.position.y = s0; p.sp.scale.y = Math.max(0.05, 1.0 - s0);
      p.kp.material.emissiveIntensity = i === glowPin ? glow : 0;
      // pins ride with the plug when it turns (only the key pins sit fully inside it)
      p.kp.position.z = -0.25; p.kp.rotation.x = 0;
      if (angle) { p.kp.position.applyAxisAngle(new THREE.Vector3(1, 0, 0), angle); p.kp.rotation.x = angle; } // key pins turn with the plug
    });
    shear.material.opacity = shearK;
    plugM.emissiveIntensity = plugGlow;
  };
  g.pins = pins; g.plug = plug;
  g.set({});
  return sh(g);
}

export function padlock() {
  const g = new THREE.Group();
  const brass = new THREE.MeshPhysicalMaterial({ color: 0xe0b24a, metalness: 1, roughness: 0.25 }), steel = new THREE.MeshPhysicalMaterial({ color: 0xc9ced6, metalness: 1, roughness: 0.2 });
  g.add(M(new THREE.BoxGeometry(0.7, 0.6, 0.25), brass));
  g.add(M(new THREE.CircleGeometry(0.06, 24), new THREE.MeshBasicMaterial({ color: 0x15171b }), [0, -0.1, 0.126]));
  const shackle = new THREE.Group(); g.add(shackle);
  shackle.add(M(new THREE.TorusGeometry(0.22, 0.045, 16, 48, Math.PI), steel, [0, 0.38, 0]));
  for (const x of [-0.22, 0.22]) shackle.add(M(new THREE.CylinderGeometry(0.045, 0.045, 0.16, 16), steel, [x, 0.3, 0]));
  g.shackle = shackle;
  return sh(g);
}

export function camera3d() {
  const g = new THREE.Group();
  const body = new THREE.MeshPhysicalMaterial({ color: 0x1c1e22, roughness: 0.4, clearcoat: 0.5 }), steel = new THREE.MeshPhysicalMaterial({ color: 0xc9ced6, metalness: 1, roughness: 0.25 });
  g.add(M(new THREE.BoxGeometry(1.2, 0.75, 0.45), body));
  g.add(M(new THREE.BoxGeometry(0.45, 0.2, 0.35), body, [-0.15, 0.45, 0]));
  g.add(M(new THREE.CylinderGeometry(0.3, 0.3, 0.5, 48), steel, [0.05, -0.02, 0.45], [Math.PI / 2, 0, 0]));
  g.add(M(new THREE.CylinderGeometry(0.26, 0.26, 0.52, 48), body, [0.05, -0.02, 0.46], [Math.PI / 2, 0, 0]));
  g.add(M(new THREE.CircleGeometry(0.22, 48), new THREE.MeshPhysicalMaterial({ color: 0x223a7a, roughness: 0, metalness: 0.5, clearcoat: 1 }), [0.05, -0.02, 0.721]));
  g.add(M(new THREE.CylinderGeometry(0.06, 0.06, 0.06, 24), new THREE.MeshStandardMaterial({ color: 0xe0392f }), [0.4, 0.4, 0.05]));
  return sh(g);
}

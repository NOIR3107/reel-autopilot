// Phone, clock faces, signal shells and a finger, for the GPS + touchscreen reels.
import * as THREE from 'three';
import { glowSprite } from './props.js';

const sh = o => { o.traverse(c => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } }); return o; };
const M = (g, m, p = [0, 0, 0], r = [0, 0, 0]) => { const o = new THREE.Mesh(g, m); o.position.set(...p); o.rotation.set(...r); return o; };

function rbox(w, h, d, r) {
  const s = new THREE.Shape(); s.moveTo(-w / 2 + r, -h / 2); s.lineTo(w / 2 - r, -h / 2); s.quadraticCurveTo(w / 2, -h / 2, w / 2, -h / 2 + r); s.lineTo(w / 2, h / 2 - r);
  s.quadraticCurveTo(w / 2, h / 2, w / 2 - r, h / 2); s.lineTo(-w / 2 + r, h / 2); s.quadraticCurveTo(-w / 2, h / 2, -w / 2, h / 2 - r); s.lineTo(-w / 2, -h / 2 + r); s.quadraticCurveTo(-w / 2, -h / 2, -w / 2 + r, -h / 2);
  const g = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: true, bevelSize: 0.01, bevelThickness: 0.01, bevelSegments: 3 }); g.translate(0, 0, -d / 2); return g;
}

// phone standing up, screen toward +z. map screen drawn on a canvas
export function phone(draw) {
  const g = new THREE.Group();
  g.add(new THREE.Mesh(rbox(0.75, 1.55, 0.08, 0.1), new THREE.MeshPhysicalMaterial({ color: 0x1c1e22, metalness: 0.6, roughness: 0.3, clearcoat: 1 })));
  const cv = document.createElement('canvas'); cv.width = 360; cv.height = 760;
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  const scr = M(new THREE.PlaneGeometry(0.69, 1.46), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }), [0, 0, 0.052]); g.add(scr);
  g.redraw = (t) => { const c = cv.getContext('2d'); (draw || mapScreen)(c, cv.width, cv.height, t); tex.needsUpdate = true; };
  g.redraw(0);
  return sh(g);
}
// a simple map with roads and a pulsing blue dot
export function mapScreen(c, W, H, t, acc = 1) {
  c.fillStyle = '#e9e6df'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#cfe3c4'; c.fillRect(30, 90, 120, 160); c.fillRect(220, 460, 110, 190);
  c.fillStyle = '#b9d6f2'; c.beginPath(); c.ellipse(260, 160, 80, 50, 0.3, 0, 7); c.fill();
  c.strokeStyle = '#ffffff'; c.lineWidth = 18; c.lineCap = 'round';
  for (const [a, b, d, e] of [[0, 330, 360, 300], [120, 0, 170, 760], [0, 560, 360, 610], [250, 300, 300, 760]]) { c.beginPath(); c.moveTo(a, b); c.lineTo(d, e); c.stroke(); }
  c.strokeStyle = '#f2c94c'; c.lineWidth = 10; c.beginPath(); c.moveTo(0, 330); c.lineTo(360, 300); c.stroke();
  const x = 180, y = 400, r = 70 * acc + 10;
  c.fillStyle = 'rgba(43,59,229,0.18)'; c.beginPath(); c.arc(x, y, r * (1 + 0.15 * Math.sin(t * 4)), 0, 7); c.fill();
  c.fillStyle = '#ffffff'; c.beginPath(); c.arc(x, y, 20, 0, 7); c.fill();
  c.fillStyle = '#2b3be5'; c.beginPath(); c.arc(x, y, 14, 0, 7); c.fill();
  c.fillStyle = '#111'; c.font = '600 22px Inter'; c.fillText('You are here', 112, 460);
}

// a clock face facing +z; set(sec) moves the hand
export function clockFace(color = 0xf4f1e8) {
  const g = new THREE.Group();
  g.add(M(new THREE.CylinderGeometry(0.4, 0.4, 0.06, 64), new THREE.MeshPhysicalMaterial({ color: 0xe0b24a, metalness: 1, roughness: 0.25 }), [0, 0, 0], [Math.PI / 2, 0, 0]));
  g.add(M(new THREE.CircleGeometry(0.35, 64), new THREE.MeshStandardMaterial({ color }), [0, 0, 0.031]));
  for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; g.add(M(new THREE.BoxGeometry(0.02, 0.06, 0.01), new THREE.MeshBasicMaterial({ color: 0x15171b }), [Math.sin(a) * 0.29, Math.cos(a) * 0.29, 0.035], [0, 0, -a])); }
  const hand = new THREE.Group(); hand.position.z = 0.04; g.add(hand);
  hand.add(M(new THREE.BoxGeometry(0.018, 0.28, 0.01), new THREE.MeshBasicMaterial({ color: 0xe0392f }), [0, 0.12, 0]));
  g.add(M(new THREE.CircleGeometry(0.03, 24), new THREE.MeshBasicMaterial({ color: 0x15171b }), [0, 0, 0.045]));
  g.set = s => { hand.rotation.z = -s / 60 * Math.PI * 2; };
  return sh(g);
}

// translucent sphere shell (distance from a satellite)
export function shell(color = 0x58a6ff) {
  const g = new THREE.Group();
  const m = new THREE.Mesh(new THREE.SphereGeometry(1, 64, 48), new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.12, depthWrite: false, side: THREE.DoubleSide, toneMapped: false }));
  const w = new THREE.Mesh(new THREE.SphereGeometry(1.002, 24, 16), new THREE.MeshBasicMaterial({ color, wireframe: true, transparent: true, opacity: 0.22, toneMapped: false }));
  g.add(m); g.add(w); g.mats = [m.material, w.material];
  g.fade = k => { m.material.opacity = 0.12 * k; w.material.opacity = 0.22 * k; g.visible = k > 0.001; };
  return g;
}

export function finger() {
  const g = new THREE.Group();
  const skin = new THREE.MeshPhysicalMaterial({ color: 0xd9a07a, roughness: 0.55, sheen: 0.4 });
  g.add(M(new THREE.CapsuleGeometry(0.11, 0.9, 12, 32), skin, [0, 0.55, 0]));
  g.add(M(new THREE.SphereGeometry(0.075, 24, 16), new THREE.MeshPhysicalMaterial({ color: 0xf0c8b0, roughness: 0.3, clearcoat: 0.6 }), [0, 0.12, 0.07]));
  return sh(g);
}
export { glowSprite };

// Touchscreen layers lying flat (screen up, +y): display, sensor grid with charge dots, cover glass. Plus a toilet.
import * as THREE from 'three';
import { glowSprite } from './props.js';

const sh = o => { o.traverse(c => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } }); return o; };
const M = (g, m, p = [0, 0, 0], r = [0, 0, 0]) => { const o = new THREE.Mesh(g, m); o.position.set(...p); o.rotation.set(...r); return o; };
export const ROWS = 14, COLS = 8, PW = 1.4, PL = 2.9; // phone width (x), length (z)
export const cellX = c => -PW / 2 + 0.12 + c * (PW - 0.24) / (COLS - 1);
export const cellZ = r => -PL / 2 + 0.15 + r * (PL - 0.3) / (ROWS - 1);

export function touchStack() {
  const g = new THREE.Group();
  // body + display
  const body = M(new THREE.BoxGeometry(PW + 0.08, 0.12, PL + 0.08), new THREE.MeshPhysicalMaterial({ color: 0x1c1e22, metalness: 0.6, roughness: 0.3, clearcoat: 1 }), [0, 0.06, 0]); g.add(body);
  const cv = document.createElement('canvas'); cv.width = 280; cv.height = 580;
  const c = cv.getContext('2d'); const gr = c.createLinearGradient(0, 0, 280, 580); gr.addColorStop(0, '#2b3be5'); gr.addColorStop(1, '#0b0c1a'); c.fillStyle = gr; c.fillRect(0, 0, 280, 580);
  c.fillStyle = 'rgba(255,255,255,.9)'; c.font = '600 54px Inter'; c.fillText('9:41', 90, 120);
  for (let i = 0; i < 12; i++) { c.fillStyle = ['#F08A5D', '#58a6ff', '#58ffa0', '#ffd28a'][i % 4]; c.beginPath(); c.roundRect(30 + (i % 4) * 60, 220 + Math.floor(i / 4) * 70, 44, 44, 10); c.fill(); }
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  const display = M(new THREE.PlaneGeometry(PW, PL), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }), [0, 0.125, 0], [-Math.PI / 2, 0, 0]); g.add(display);
  // sensor grid layer
  const grid = new THREE.Group(); g.add(grid);
  const film = M(new THREE.BoxGeometry(PW, 0.006, PL), new THREE.MeshPhysicalMaterial({ color: 0xcfe8ff, transparent: true, opacity: 0.15, roughness: 0.1 }), [0, 0, 0]); grid.add(film);
  const rowM = [], colM = [];
  for (let r = 0; r < ROWS; r++) { const m = new THREE.MeshBasicMaterial({ color: 0x58a6ff, transparent: true, opacity: 0.55, toneMapped: false }); grid.add(M(new THREE.BoxGeometry(PW - 0.06, 0.006, 0.012), m, [0, 0.006, cellZ(r)])); rowM.push(m); }
  for (let cc = 0; cc < COLS; cc++) { const m = new THREE.MeshBasicMaterial({ color: 0xF08A5D, transparent: true, opacity: 0.55, toneMapped: false }); grid.add(M(new THREE.BoxGeometry(0.012, 0.006, PL - 0.06), m, [cellX(cc), 0.012, 0])); colM.push(m); }
  const dots = []; for (let r = 0; r < ROWS; r++) for (let cc = 0; cc < COLS; cc++) { const s = glowSprite(0xbfe0ff, 0.09); s.position.set(cellX(cc), 0.03, cellZ(r)); grid.add(s); dots.push(s); }
  // cover glass
  const glass = M(new THREE.BoxGeometry(PW + 0.04, 0.03, PL + 0.04), new THREE.MeshBasicMaterial({ color: 0xdfefff, transparent: true, opacity: 0.07, depthWrite: false }), [0, 0, 0]); g.add(glass);
  glass.add(new THREE.LineSegments(new THREE.EdgesGeometry(glass.geometry), new THREE.LineBasicMaterial({ color: 0xcfe8ff, transparent: true, opacity: 0.6 })));
  g.explode = k => { grid.position.y = 0.14 + k * 0.45; glass.position.y = 0.16 + k * 0.95; };
  g.explode(0);
  g.parts = { grid, glass, display, rowM, colM, dots };
  return sh(g);
}

export function toilet() {
  const g = new THREE.Group();
  const cer = new THREE.MeshPhysicalMaterial({ color: 0xf6f7f9, roughness: 0.15, clearcoat: 1 });
  const pts = []; for (let i = 0; i <= 20; i++) { const y = i / 20 * 0.42; pts.push(new THREE.Vector2(0.17 + 0.12 * Math.sin(i / 20 * Math.PI * 0.6) + (i > 16 ? 0.02 : 0), y)); }
  const bowl = new THREE.Mesh(new THREE.LatheGeometry(pts, 48), cer); bowl.scale.set(1, 1, 1.25); g.add(bowl);
  { const rim = M(new THREE.TorusGeometry(0.27, 0.035, 16, 48), cer, [0, 0.44, 0], [Math.PI / 2, 0, 0]); rim.scale.set(1, 1.25, 1); g.add(rim); }
  g.add(M(new THREE.CylinderGeometry(0.15, 0.2, 0.25, 32), cer, [0, 0.12, -0.05]));
  g.add(M(new THREE.BoxGeometry(0.55, 0.42, 0.2), cer, [0, 0.6, -0.36]));
  g.add(M(new THREE.BoxGeometry(0.58, 0.04, 0.22), cer, [0, 0.83, -0.36]));
  g.add(M(new THREE.BoxGeometry(0.2, 0.2, 0.2), cer, [0, 0.36, -0.3]));
  g.add(M(new THREE.BoxGeometry(0.1, 0.02, 0.04), new THREE.MeshStandardMaterial({ color: 0xb8bec6, metalness: 0.9, roughness: 0.2 }), [0.18, 0.74, -0.25]));
  { const w = M(new THREE.CircleGeometry(0.2, 48), new THREE.MeshPhysicalMaterial({ color: 0x8fd0ff, roughness: 0, transparent: true, opacity: 0.7 }), [0, 0.3, 0.02], [-Math.PI / 2, 0, 0]); w.scale.set(1, 1.2, 1); g.add(w); }
  return sh(g);
}

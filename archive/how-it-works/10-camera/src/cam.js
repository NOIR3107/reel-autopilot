// Camera cutaway (x-ray body, lens elements, shutter, sensor) and a close-up pixel grid with colour filters.
import * as THREE from 'three';
import { glowSprite } from './props.js';

const M = (g, m, p = [0, 0, 0], r = [0, 0, 0]) => { const o = new THREE.Mesh(g, m); o.position.set(...p); o.rotation.set(...r); return o; };
const V = (x, y, z = 0) => new THREE.Vector3(x, y, z);

// the picture: a simple landscape. flip = draw it upside down
export function scene2d(c, W, H, flip = false, mosaic = 0) {
  c.save(); if (flip) { c.translate(W, H); c.rotate(Math.PI); }
  const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#5fb0ff'); g.addColorStop(1, '#cfe9ff'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  c.fillStyle = '#ffd24a'; c.beginPath(); c.arc(W * 0.75, H * 0.25, H * 0.1, 0, 7); c.fill();
  c.fillStyle = '#3fa35b'; c.beginPath(); c.moveTo(0, H * 0.7); c.quadraticCurveTo(W * 0.3, H * 0.45, W * 0.6, H * 0.68); c.quadraticCurveTo(W * 0.8, H * 0.58, W, H * 0.66); c.lineTo(W, H); c.lineTo(0, H); c.fill();
  c.fillStyle = '#e0392f'; c.fillRect(W * 0.18, H * 0.52, W * 0.14, H * 0.14); c.fillStyle = '#7a2a1a'; c.beginPath(); c.moveTo(W * 0.16, H * 0.53); c.lineTo(W * 0.25, H * 0.43); c.lineTo(W * 0.34, H * 0.53); c.fill();
  c.restore();
  if (mosaic > 0) { const n = Math.round(lerp(4, 40, 1 - mosaic)); const d = c.getImageData(0, 0, W, H); const cw = W / n, ch = H / n;
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const px = Math.floor((i + 0.5) * cw), py = Math.floor((j + 0.5) * ch), k = (py * W + px) * 4; c.fillStyle = `rgb(${d.data[k]},${d.data[k + 1]},${d.data[k + 2]})`; c.fillRect(i * cw, j * ch, cw + 1, ch + 1); } }
}
const lerp = (a, b, k) => a + (b - a) * k;
export function picture(w = 1.6, h = 1.0, flip = false) {
  const cv = document.createElement('canvas'); cv.width = 480; cv.height = 300;
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false, transparent: true }));
  m.draw = (mosaic = 0) => { scene2d(cv.getContext('2d'), 480, 300, flip, mosaic); tex.needsUpdate = true; };
  m.draw(0);
  return m;
}

// camera body along x (lens at +x), x-ray shell, lens elements, shutter curtains, sensor
export function camCut() {
  const g = new THREE.Group();
  const shell = new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.08, depthWrite: false, side: THREE.DoubleSide });
  const edge = new THREE.LineBasicMaterial({ color: 0xdfe6ee, transparent: true, opacity: 0.5 });
  const add = (geo, p, r) => { const m = M(geo, shell, p, r); g.add(m); const l = new THREE.LineSegments(new THREE.EdgesGeometry(geo, 25), edge); l.position.copy(m.position); l.rotation.copy(m.rotation); g.add(l); };
  add(new THREE.BoxGeometry(1.4, 1.0, 0.7), [-0.3, 0, 0]);
  add(new THREE.CylinderGeometry(0.38, 0.38, 0.9, 48, 1, true), [0.85, 0, 0], [0, 0, Math.PI / 2]);
  const glass = new THREE.MeshPhysicalMaterial({ color: 0xbfe0ff, roughness: 0, transmission: 0.6, transparent: true, opacity: 0.55, clearcoat: 1, thickness: 0.3 });
  for (const [x, s] of [[1.2, 0.34], [0.95, 0.3], [0.7, 0.32]]) { const l = M(new THREE.SphereGeometry(1, 48, 24), glass, [x, 0, 0]); l.scale.set(0.07, s, s); g.add(l); }
  // sensor + its image
  const sensor = M(new THREE.BoxGeometry(0.03, 0.5, 0.62), new THREE.MeshStandardMaterial({ color: 0x2b2f3a, metalness: 0.6, roughness: 0.3 }), [-0.85, 0, 0]); g.add(sensor);
  const img = picture(0.6, 0.38, true); img.rotation.y = Math.PI / 2; img.position.set(-0.83, 0, 0); g.add(img);
  // shutter curtains just in front of the sensor
  const cm = new THREE.MeshStandardMaterial({ color: 0x15171b, roughness: 0.5, side: THREE.DoubleSide });
  const cA = M(new THREE.PlaneGeometry(0.66, 0.3), cm, [-0.78, 0.15, 0], [0, Math.PI / 2, 0]), cB = M(new THREE.PlaneGeometry(0.66, 0.3), cm, [-0.78, -0.15, 0], [0, Math.PI / 2, 0]); g.add(cA); g.add(cB);
  g.parts = { img, cA, cB, sensor };
  g.shutter = k => { cA.position.y = 0.15 + k * 0.3; cB.position.y = -0.15 - k * 0.3; }; // k = 1 open
  g.shutter(1);
  return g;
}

// close-up sensor patch: n x n pixel wells with electrons and colour filters (Bayer RGGB)
export function pixelGrid(n = 8, pitch = 0.34) {
  const g = new THREE.Group();
  const wellM = new THREE.MeshPhysicalMaterial({ color: 0x9aa3b2, metalness: 0.7, roughness: 0.3 });
  const fill = [], caps = [], cells = [];
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    const x = (i - (n - 1) / 2) * pitch, z = (j - (n - 1) / 2) * pitch;
    const well = new THREE.Group(); well.position.set(x, 0, z); g.add(well);
    well.add(M(new THREE.CylinderGeometry(pitch * 0.42, pitch * 0.42, 0.4, 24, 1, true), wellM, [0, 0.2, 0]));
    well.add(M(new THREE.CircleGeometry(pitch * 0.42, 24), wellM, [0, 0.0, 0], [-Math.PI / 2, 0, 0]));
    const e = M(new THREE.CylinderGeometry(pitch * 0.38, pitch * 0.38, 1, 24), new THREE.MeshStandardMaterial({ color: 0x58a6ff, emissive: 0x2f7cff, emissiveIntensity: 0.6, transparent: true, opacity: 0.85 }), [0, 0, 0]); well.add(e); fill.push(e);
    const col = (i % 2 === 0 && j % 2 === 0) ? 0xff3b3b : (i % 2 === 1 && j % 2 === 1) ? 0x3b6bff : 0x3bd46a;
    const cap = M(new THREE.CylinderGeometry(pitch * 0.47, pitch * 0.47, 0.05, 24), new THREE.MeshPhysicalMaterial({ color: col, transparent: true, opacity: 0.8, roughness: 0.1, clearcoat: 1, emissive: col, emissiveIntensity: 0 }), [0, 0.45, 0]); well.add(cap); caps.push(cap);
    cells.push({ i, j, x, z, kind: col === 0xff3b3b ? 'R' : col === 0x3b6bff ? 'B' : 'G' });
  }
  g.set = ({ level = () => 0, capsK = 0, greenGlow = 0 }) => {
    cells.forEach((c, k) => { const L = Math.max(0.001, level(c)); fill[k].scale.y = L * 0.38; fill[k].position.y = L * 0.19; fill[k].visible = L > 0.01;
      caps[k].visible = capsK > 0; caps[k].scale.setScalar(Math.max(0.001, capsK)); caps[k].material.emissiveIntensity = c.kind === 'G' ? greenGlow : 0; });
  };
  g.cells = cells; g.set({});
  return g;
}
export { glowSprite };

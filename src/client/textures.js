// Petites textures dessinées au chargement pour les effets : halo, pétale, empreinte.
import * as THREE from 'three';
const cv = (w, h = w) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const tex = (c, srgb = true, rep = true) => { const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; };
export function halo() { const [c, g] = cv(128); const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, '#fff'); r.addColorStop(.25, 'rgba(255,255,255,.6)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); return tex(c, true, false); }
export function empreinte() { const [c, g] = cv(64, 128); g.fillStyle = '#ff4b45'; g.beginPath(); g.ellipse(32, 38, 17, 28, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(32, 100, 13, 18, 0, 0, 7); g.fill(); g.clearRect(0, 70, 64, 7); for (let y = 16; y < 64; y += 10) g.clearRect(18, y, 28, 3); return tex(c, true, false); }
export function petaleTex() { const [c, g] = cv(64); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(32, 62); g.bezierCurveTo(-6, 34, 14, -4, 30, 8); g.lineTo(32, 13); g.lineTo(34, 8); g.bezierCurveTo(50, -4, 70, 34, 32, 62); g.fill(); return tex(c, true, false); }

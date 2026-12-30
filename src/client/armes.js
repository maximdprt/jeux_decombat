import { buildModel } from './weapon-model.js';
import { BASE } from './base.js';
// Armes 3D et bras à la première personne.
import * as THREE from 'three';
import { loadGLB, loadTex, loadHero } from './rig.js';
const cache = new Map(); let infoP;
export const armInfo = () => infoP ||= fetch(BASE + 'assets/armes/armes.json').then(r => r.json());
export async function loadWeapon(id) {
  if (!cache.has(id)) cache.set(id, (async () => {
    const [g, map, I] = await Promise.all([id.startsWith("Couteaux_") ? loadGLB(`${BASE}assets/armes/${id}.glb`) : null, loadTex(`${BASE}assets/armes/${id}.webp`), armInfo()]);
    let geo; g?.scene.traverse(o => { if (o.isMesh) geo = o.geometry; });
    const mat = new THREE.MeshStandardMaterial({ map, roughness: .42, metalness: .25, emissive: 0xffffff, emissiveMap: map, emissiveIntensity: .12 });
    // les zones lumineuses et saturées des skins émettent leur propre lumière
    mat.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      { vec3 c=diffuseColor.rgb; float mx=max(c.r,max(c.g,c.b)),mn=min(c.r,min(c.g,c.b)); totalEmissiveRadiance+=c*smoothstep(.35,.95,mx)*smoothstep(.35,.85,(mx-mn)/max(mx,.001))*.38; }`); };
    if (g) return { geo, mat, info: I[id] };
    const { pieces, bore } = buildModel(id, mat, I[id]);
    return { geo: pieces[0].geometry, mat: pieces[0].materials, action: pieces[1], info: { ...I[id], muzzle: [0, bore, I[id].muzzle[2]] } };
  })());
  return cache.get(id);
}
import { armeV2, disponibles } from './armes-v2.js';
export async function makeWeapon(id, loin = false) { if ((await disponibles()).armes.includes(id)) return armeV2(id, loin); const w = await loadWeapon(id); const m = new THREE.Mesh(w.geo, w.mat); if (w.action) { const piece = new THREE.Mesh(w.action.geometry, w.action.materials); m.add(piece); } m.castShadow = true; m.userData = { id, muzzle: new THREE.Vector3(...w.info.muzzle), len: w.info.len }; return m; }

// ---- bras FPS : la manche reprend l'avant-bras peint du personnage
const SL = { // coude, poignet (%, vue de face), demi-largeur %, rayon coude/poignet m, main, bracelet
  Lumen: [[31, 29], [27, 42], 5.2, .098, .072, 0x5a3626, 0xf0b9c8], Nacre: [[32, 32], [30, 44], 2.6, .066, .043, 0x3b2a22, 0xd9a53c], Iris: [[31, 33], [27.6, 43], 2.2, .058, .042, 0x23262b, 0xb9c3c9],
  Sirocco: [[28.6, 31], [25, 42], 2.6, .06, .042, 0x2f2b28, 0xe08a24], Sonar: [[33, 34], [28.6, 45], 2.4, .06, .043, 0x1c1526, 0x8c4be0], Rivet: [[27, 30], [23.4, 42], 3.3, .076, .05, 0x2f2621, 0xc8622a],
  Prisme: [[32, 31], [29, 43], 2.9, .066, .05, 0x1e222b, 0xc3ccd8], Mue: [[66, 32], [68, 43], 2.4, .06, .044, 0x1d1a1c, 0xe0453f], Sourdine: [[31, 31], [29, 43], 3.2, .082, .048, 0xe6e6e2, 0x6fc3a4], Trame: [[30, 33], [27, 44], 2.5, .06, .044, 0x1d2a17, 0xb89a3e] };
let hands;
export function loadHands() { return hands ||= Promise.all(['main_prise', 'main_ouverte', 'main_doigt', 'main_poing', 'main_cadre'].map(async n => { let g; (await loadGLB(`${BASE}assets/armes/${n}.glb`)).scene.traverse(o => { if (o.isMesh) g = o.geometry; }); return [n, g]; })).then(a => Object.fromEntries(a)); }
function sleeve(cfg) {
  const [E, W, hw, r0, r1] = cfg, N = 14, M = 24, pos = [], uv = [], idx = [], ax = [W[0] - E[0], (W[1] - E[1]) * 1.5], l = Math.hypot(...ax), px = [ax[1] / l, -ax[0] / l / 1.5];
  for (let i = 0; i <= N; i++) { const t = i / N, r = r0 + (r1 - r0) * t + Math.sin(t * 9) * .0025; for (let j = 0; j <= M; j++) { const a = j / M * Math.PI * 2, u = Math.cos(a) * .82; pos.push(Math.cos(a) * r, Math.sin(a) * r, .59 - .54 * t); uv.push((E[0] + ax[0] * t + px[0] * hw * u) / 200, (E[1] + (W[1] - E[1]) * t + px[1] * hw * u) / 200); if (i < N && j < M) { const p = i * (M + 1) + j; idx.push(p, p + M + 1, p + 1, p + 1, p + M + 1, p + M + 2); } } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
export class Arm {
  constructor(name, def, H, left) {
    const c = SL[name]; this.root = new THREE.Group(); this.g = new THREE.Group(); this.root.add(this.g); if (left) this.g.scale.x = -1; this.H = H;

    const mk = (col, r = .7, m = .05) => new THREE.MeshStandardMaterial({ color: col, roughness: r, metalness: m, side: THREE.DoubleSide });
    this.hand = new THREE.Mesh(H.main_prise, mk(c[5], .62)); this.g.add(this.hand);
    const sm = new THREE.MeshStandardMaterial({ map: def.map, roughness: .8, emissive: 0xffffff, emissiveMap: def.map, emissiveIntensity: .12, side: THREE.DoubleSide }); this.g.add(new THREE.Mesh(sleeve(c), sm));
    const cuff = new THREE.Mesh(new THREE.TorusGeometry(c[4] * .97, .0075, 8, 24), mk(c[6], .35, .5)); cuff.position.z = .055; this.g.add(cuff);
    const add = (geo, m, x, y, z, rx = 0, ry = 0, rz = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); this.g.add(o); return o; };
    add(new THREE.CylinderGeometry(c[4]*1.04, c[4]*.78, .033, 28), mk(0x191b21), 0,0,.043, Math.PI/2);
    const seam = mk(c[6],.42,.3);
    add(new THREE.TorusGeometry(c[4]*.8,.0024,6,24), seam,0,0,.028);
    if (!['Nacre','Lumen'].includes(name)) {
      const pad = new THREE.SphereGeometry(1,10,8);
      for (let j=0;j<4;j++) {
        const joint = add(pad,seam,.012,.03-j*.02,-.087);
        joint.scale.set(.011,.009,.014);
      }
    }
    if (name === 'Nacre') { const f = new THREE.ConeGeometry(.026, .15, 4); f.scale(1, 1, .22); for (let i = 0; i < 9; i++) add(f, mk(i % 2 ? 0xd8c4a0 : 0x9d7a45, .45, .2), .045 + (i % 3) * .004, .035 - (i % 3) * .035, .13 + i * .03, -1.35, 0, -.5); }
    if (name === 'Lumen') { const f = new THREE.SphereGeometry(.034, 10, 6); { const p = f.attributes.position; for (let i = 0; i < p.count; i++) { const z = p.getZ(i) / .034; p.setXYZ(i, p.getX(i) * (1 - z * .55), p.getY(i) * .16 + z * z * .008, z * .06); } f.computeVertexNormals(); } for (let i = 0; i < 7; i++) add(f, mk(i % 2 ? 0xf3b6c6 : 0xe88aa5, .8), Math.cos(i) * .085, Math.sin(i) * .085, .12 + i * .035, 0, 0, i + Math.PI / 2); }
    if (name === 'Rivet') for (let i = 0; i < 3; i++) add(new THREE.CylinderGeometry(.036, .042, .022, 6), mk(0x3c3733, .9), .03, .066, .14 + i * .085, 0, i, 0);
    if (name === 'Sourdine') for (let i = 0; i < 4; i++) add(new THREE.OctahedronGeometry(.03), mk(0x9fe0c4, .15, .3), .02 * (i % 2 ? 1 : -1), .055, .11 + i * .045, 0, i, 0);
    if (name === 'Mue') { const f = new THREE.SphereGeometry(.018, 8, 5); f.scale(1, .4, 1.2); for (let i = 0; i < 18; i++) { const a = (i % 6) / 6 * Math.PI + .2; add(f, mk(i % 2 ? 0xd8433c : 0xf0dcd2, .35), Math.cos(a) * .05, Math.sin(a) * .05, .09 + Math.floor(i / 6) * .03, 0, 0, a - Math.PI / 2); } }
    if (name === 'Sirocco' || name === 'Rivet') { const w = add(new THREE.BoxGeometry(.045, .016, .05), mk(0xffa63a, .3), 0, .052, .075); w.material.emissive.set(0xff8a1e); w.material.emissiveIntensity = .8; this.watch = w; }
    this.g.traverse(o => { if (o.isMesh) { o.castShadow = false; o.frustumCulled = false; } });
  }
  pose(n) { this.hand.geometry = this.H[n]; }
}
export const sleeveCfg = SL;
export async function makeArms(name) { const [d, H] = await Promise.all([loadHero(name), loadHands()]); return { R: new Arm(name, d, H, false), L: new Arm(name, d, H, true) }; }

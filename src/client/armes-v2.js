import { BASE } from './base.js';
// Armes v2 : GLB à pièces nommées (corps, culasse, pompe, chargeur) et repères (mire, bouche, soutien, detente).
import * as THREE from 'three';
import { loadGLB, loadTex } from './rig.js';
const U = BASE + 'assets/v2/', cache = new Map(), mats = new Map(); let liste;
export const disponibles = () => liste ||= fetch(U + 'manifeste.json').then(r => r.json()).catch(() => ({ armes: [] }));
export function matiere(id) {
  if (!mats.has(id)) mats.set(id, Promise.all([loadTex(`${U}${id}_c.webp`), loadTex(`${U}${id}_orm.webp`, false), loadTex(`${U}${id}_n.webp`, false), loadTex(`${U}${id}_e.webp`)]).then(([c, o, n, e]) => {
    for (const t of [c, o, n]) t.anisotropy = 8;
    return new THREE.MeshStandardMaterial({ name: id, map: c, aoMap: o, roughnessMap: o, metalnessMap: o, normalMap: n, emissiveMap: e, emissive: 0xffffff, emissiveIntensity: 1.1, metalness: 1, roughness: 1, envMapIntensity: 1.15 });
  }));
  return mats.get(id);
}
async function charger(id, loin) { const k = id + (loin ? '_l' : ''); if (!cache.has(k)) cache.set(k, Promise.all([loadGLB(`${U}${k}.glb`), matiere(id)]).then(([g, m]) => { g.scene.traverse(o => { if (o.isMesh) o.material = m; }); return g.scene; })); return cache.get(k); }
export async function armeV2(id, loin = false) {
  const src = await charger(id, loin), g = new THREE.Group(), w = src.clone(true), P = {}, R = {};
  g.add(w); w.traverse(o => { if (o.isMesh) { P[o.name] = o; o.userData.repos = o.position.clone(); o.castShadow = true; } else if (o !== w) R[o.name] = o.position.clone(); });
  g.userData = { id, v2: true, pieces: P, reperes: R, muzzle: R.bouche || new THREE.Vector3(0, 0, -.4), len: 1 };
  return g;
}

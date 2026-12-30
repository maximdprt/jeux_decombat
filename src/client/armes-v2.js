import { BASE } from './base.js';
// Armes v2 : un GLB par arme (modèle proche, modèle allégé, textures) à pièces nommées (corps, culasse, pompe, chargeur)
// et repères (mire, bouche, soutien, detente).
import * as THREE from 'three';
import { loadGLB } from './rig.js';
const cache = new Map();
function charger(id) {
  if (!cache.has(id)) {
    const p = loadGLB(`${BASE}assets/v2/${id}.glb`).then(g => {
      g.scene.traverse(o => { if (!o.isMesh) return; const m = o.material; m.envMapIntensity = 1.15; m.emissiveIntensity = 1.1; for (const t of [m.map, m.normalMap, m.roughnessMap]) if (t) t.anisotropy = 8; });
      return g.scene;
    });
    p.catch(() => cache.delete(id)); cache.set(id, p);
  }
  return cache.get(id);
}
export async function armeV2(id, loin = false) {
  const src = await charger(id), g = new THREE.Group(), P = {}, R = {};
  for (const c of src.children) {
    if (c.name === (loin ? 'loin' : 'pres')) { const w = c.clone(true); g.add(w); for (const o of w.children) { P[o.name.replace(/_\d+$/, '')] = o; o.userData.repos = o.position.clone(); o.castShadow = true; } }
    else if (!c.children.length) R[c.name] = c.position.clone();
  }
  g.userData = { id, pieces: P, reperes: R, muzzle: R.bouche || new THREE.Vector3(0, 0, -.4) };
  return g;
}

import { BASE } from './base.js';
// Bras à la première personne : main anatomique, 15 phalanges, poignet et avant-bras indépendants.
import * as THREE from 'three';
import { loadGLB, loadTex } from './rig.js';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion();
const DOIGTS = ['thumb', 'index', 'middle', 'ring', 'pinky'];
// Flexion en radians : [base, milieu, bout, écart]. Pouce : [opposition, flexion 2, flexion 3, écart].
export const POSES = {
  repos: { thumb: [.15, .1, .1, 0], index: [.12, .15, .1, 0], middle: [.18, .22, .14, 0], ring: [.24, .28, .16, 0], pinky: [.3, .3, .2, 0] },
  ouverte: { thumb: [-.3, -.05, -.05, -.25], index: [-.12, .02, .02, .12], middle: [-.1, .04, .03, 0], ring: [-.08, .06, .04, -.1], pinky: [-.06, .1, .06, -.24] },
  libre: { thumb: [-.1, .12, .1, -.1], index: [.05, .2, .14, .06], middle: [.12, .28, .18, 0], ring: [.2, .34, .2, -.04], pinky: [.26, .38, .22, -.12] },
  poing: { thumb: [.55, .6, .6, .75], index: [1.25, 1.5, .85, 0], middle: [1.32, 1.55, .9, 0], ring: [1.36, 1.55, .9, 0], pinky: [1.4, 1.5, .9, 0] },
  doigt: { thumb: [.5, .6, .5, .7], index: [.04, .06, .04, 0], middle: [1.3, 1.5, .9, 0], ring: [1.35, 1.5, .9, 0], pinky: [1.4, 1.5, .9, 0] },
  cadre: { thumb: [-.45, -.1, -.12, -.35], index: [-.02, .02, .02, 0], middle: [1.28, 1.5, .9, 0], ring: [1.34, 1.5, .9, 0], pinky: [1.4, 1.5, .9, 0] },
  pistolet: { thumb: [.28, .2, .15, .05], index: [.42, .62, .3, 0], middle: [.95, 1.15, .6, 0], ring: [1.0, 1.15, .62, 0], pinky: [1.05, 1.12, .62, 0] },
  soutien: { thumb: [.15, .15, .1, .1], index: [.62, .72, .42, 0], middle: [.68, .75, .45, 0], ring: [.72, .78, .45, 0], pinky: [.78, .8, .45, 0] },
};
let P;
const charger = () => P ||= Promise.all([loadGLB(BASE + 'assets/v2/bras_Lumen.glb'), fetch(BASE + 'assets/v2/doigts.json').then(r => r.json()), loadTex(BASE + 'assets/v2/bras_Lumen_c.webp'), loadTex(BASE + 'assets/v2/bras_Lumen_orm.webp', false), loadTex(BASE + 'assets/v2/bras_Lumen_n.webp', false)]).then(([g, J, c, o, n]) => {
  for (const t of [c, o, n]) { t.anisotropy = 8; }
  const base = { map: c, roughnessMap: o, metalnessMap: o, aoMap: o, normalMap: n, metalness: 0, roughness: 1 };
  const peau = new THREE.MeshPhysicalMaterial({ ...base, sheen: .35, sheenColor: new THREE.Color(0x8a3a22), sheenRoughness: .5, specularIntensity: .75 });
  const tissu = new THREE.MeshPhysicalMaterial({ ...base, sheen: .5, sheenColor: new THREE.Color(0xffe8ee), sheenRoughness: .7, side: THREE.DoubleSide });
  const A = {}; for (const [k, [d, a]] of Object.entries(J)) { const D = V(...d).normalize(), pouce = k.startsWith('thumb'); // axe : le bout va vers la paume (-X)
    const n = pouce ? V(-.52, -.80, -.28) : V(-1, 0, 0); n.addScaledVector(D, -n.dot(D)).normalize(); A[k] = { flex: V().crossVectors(D, n).normalize(), ecart: pouce ? V(0, 0, 1) : V(1, 0, 0) }; }
  return { g: g.scene, peau, tissu, A };
});
export class BrasV2 {
  static async creer(gauche) { const d = await charger(); return new BrasV2(d, gauche); }
  constructor(d, gauche) {
    this.root = new THREE.Group(); this.root.add(this.sc = SkeletonUtils.clone(d.g)); this.gauche = gauche; if (gauche) this.root.scale.x = -1; this.A = d.A; this.b = {};
    this.sc.traverse(o => { if (o.isBone) this.b[o.name] = o; if (o.isSkinnedMesh) { o.material = d[o.name] || d.peau; o.frustumCulled = false; o.castShadow = o.receiveShadow = false; } });
    this.LA = this.b.avant.position.z; this.cur = {}; this.p = V(); this.q = Q(); this.coude = V(.1, -.3, .3); this.pose('repos', 1);
  }
  // mélange exponentiel vers une pose nommée ou un objet ; k = 1 : immédiat
  pose(n, k = 1) { const T = typeof n === 'string' ? POSES[n] || POSES.repos : n; const q = Q(), e = Q(); for (const d of DOIGTS) { const c = this.cur[d] ||= [0, 0, 0, 0], t = T[d]; for (let i = 0; i < 4; i++) c[i] += (t[i] - c[i]) * k; for (let i = 0; i < 3; i++) { const nm = d + '_0' + (i + 1), a = this.A[nm]; q.setFromAxisAngle(a.flex, c[i]); if (!i && c[3]) q.premultiply(e.setFromAxisAngle(a.ecart, c[3])); this.b[nm].quaternion.copy(q); } } }
  // place le poignet (repère parent), l'avant-bras part vers le coude ; la main garde sa propre orientation
  placer(p, q, coude) {
    const s = this.gauche ? -1 : 1; // on raisonne en miroir dans le repère de la main droite
    const P = V(p.x * s, p.y, p.z), C = V(coude.x * s, coude.y, coude.z), H = this.gauche ? new THREE.Quaternion(q.x, -q.y, -q.z, q.w) : q.clone();
    const dir = C.sub(P).normalize(), z = V(0, 0, 1).applyQuaternion(H), F = Q().setFromUnitVectors(z, dir).multiply(H); // coude suivant la main sans torsion ajoutée
    const a = this.b.avant, m = this.b.main; a.position.copy(P).addScaledVector(dir, this.LA); a.quaternion.copy(F); m.quaternion.copy(F).invert().multiply(H);
  }
}

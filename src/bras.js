// Bras de la première personne : maillage souple, poignet placé librement, avant-bras qui part vers le corps.
import * as T from 'three';
const V = (x, y, z) => new T.Vector3(x, y, z), R = Math.PI / 180, TYPES = { float32: Float32Array, int8: Int8Array, uint8: Uint8Array, uint16: Uint16Array, uint32: Uint32Array };
export const adresse = n => globalThis.__fichiers?.[n.split('/').pop()] ?? n;
export async function lireBin(n) {
  let b; for (let i = 0; ; i++) try { const r = await fetch(adresse(n)); if (!r.ok) throw new Error(n + ' ' + r.status); b = await r.arrayBuffer(); break; } catch (e) { if (i > 4) throw e; await new Promise(f => setTimeout(f, 400 * 2 ** i)); }
  const l = new DataView(b).getUint32(0, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, l))), t = {}; for (const [k, ty, o, c] of h.t) t[k] = new TYPES[ty](b, 4 + l + o, c); return { h, t };
}
const charge = new T.TextureLoader();
export async function texture(n, couleur) { for (let i = 0; ; i++) try { const t = await charge.loadAsync(adresse(n)); t.flipY = true; t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; if (couleur) t.colorSpace = T.SRGBColorSpace; return t; } catch (e) { if (i > 4) throw e; await new Promise(f => setTimeout(f, 400 * 2 ** i)); } }
export async function matiere(base, opt = {}) { const [map, normalMap, r] = await Promise.all([texture(base + '_c.webp', true), texture(base + '_n.webp'), texture(base + '_r.webp')]); return new T.MeshStandardMaterial({ map, normalMap, roughnessMap: r, metalnessMap: opt.metal === false ? null : r, metalness: opt.metal === false ? 0 : 1, roughness: 1, ...opt.m }); }
export function geometrie(t, s) { const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(t['p' + s], 3)); g.setAttribute('normal', new T.BufferAttribute(t['n' + s], 3, true)); g.setAttribute('uv', new T.BufferAttribute(t['u' + s], 2)); g.setIndex(new T.BufferAttribute(t['f' + s], 1)); return g; }

/** repère du poignet : dos de la main, direction des doigts, et le point « pt » de la main posé en « monde » */
export function cadre(dos, doigts, pt, monde) { const z = V(...doigts).normalize().negate(), y = V(...dos); y.addScaledVector(z, -y.dot(z)).normalize(); const x = y.clone().cross(z), m = new T.Matrix4().makeBasis(x, y, z); return m.setPosition(V(...monde).sub(V(...pt).applyMatrix4(m))); }

export class Bras {
  constructor(cote, d, mat) {
    const os = d.h.os[cote]; this.s = cote === 'D' ? 1 : -1; this.os = {}; this.p = {}; this.racine = new T.Group(); const L = [];
    os.forEach(([n, p, pa], i) => { const b = new T.Bone(); b.name = n; this.p[n] = V(...p); this.os[n] = b; L.push(b); if (i < 3) { b.position.copy(this.p[n]); this.racine.add(b); } else { b.position.copy(this.p[n]).sub(V(...os[pa][1])); L[pa].add(b); } });
    const g = geometrie(d.t, cote); g.setAttribute('skinIndex', new T.BufferAttribute(d.t['i' + cote], 4)); g.setAttribute('skinWeight', new T.BufferAttribute(d.t['w' + cote], 4, true));
    this.maille = new T.SkinnedMesh(g, mat); this.maille.frustumCulled = false; this.racine.updateMatrixWorld(true); this.maille.bind(new T.Skeleton(L, os.map(([, p]) => new T.Matrix4().makeTranslation(-p[0], -p[1], -p[2]))), new T.Matrix4()); this.racine.add(this.maille);
    // sangle du poignet et sa languette ocre
    const noir = new T.MeshStandardMaterial({ color: 0x0d0d0e, roughness: .85 }), ocre = new T.MeshStandardMaterial({ color: 0x9a5a16, roughness: .9 });
    const l = new T.Mesh(new T.BoxGeometry(.015, .0028, .024), ocre); l.position.set(-.013 * this.s, .0268, -.026); l.rotation.set(-.20, 0, .10 * this.s); this.os.main.add(l); void noir;
    this.lf = this.p.coude.length(); this.lb = this.p.epaule.distanceTo(this.p.coude); this.q = {}; this.cible = {};
  }
  /** courbures en degrés, doigt par doigt, et pouce [écart, opposition, torsion, pli1, pli2] */
  pose({ i = [8, 12, 8], m = [10, 14, 8], a = [14, 18, 10], o = [18, 22, 12], ouvre = 0, p = [0, 0, 0, 8, 8] }) {
    const r = {}, B = V(0, -1, 0); for (const [n, c, e] of [['index', i, -1], ['majeur', m, 0], ['annulaire', a, .7], ['auriculaire', o, 1.4]]) for (let k = 0; k < 3; k++) { const d = this.p[n + (k + 1)].clone().sub(this.p[n + k]).normalize(), q = new T.Quaternion().setFromAxisAngle(d.cross(B).normalize(), c[k] * R); if (!k) q.premultiply(new T.Quaternion().setFromAxisAngle(V(0, 1, 0), -e * ouvre * this.s * R)); r[n + k] = q; }
    r.pouce0 = new T.Quaternion().setFromEuler(new T.Euler(p[2] * R, p[0] * R * this.s, p[1] * R * this.s, 'YXZ')); const v = V(this.s, -.35, -.25).normalize(); for (const k of [1, 2]) { const d = (k === 1 ? this.p.pouce2.clone().sub(this.p.pouce1) : this.p.pouce2.clone().sub(this.p.pouce1)).normalize(); r['pouce' + k] = new T.Quaternion().setFromAxisAngle(d.cross(v).normalize(), p[2 + k] * R); } return r;
  }
  doigts(rot, k = 1) { for (const n in this.os) if (/\d$/.test(n)) { const q = rot[n]; if (q) this.os[n].quaternion.slerp(q, k); else this.os[n].quaternion.slerp(Q0, k); } }
  /** M : poignet ; coude, epaule : points du corps vers lesquels le bras repart (repère de la caméra) */
  placer(M, coude, epaule) {
    const o = this.os, m = o.main; M.decompose(m.position, m.quaternion, S1); const W = m.position;
    d1.copy(coude).sub(W).normalize(); d2.copy(this.p.coude).normalize().applyQuaternion(m.quaternion); o.coude.quaternion.setFromUnitVectors(d2, d1).multiply(m.quaternion); o.coude.position.copy(W).addScaledVector(d1, this.lf);
    d2.copy(this.p.epaule).sub(this.p.coude).normalize().applyQuaternion(o.coude.quaternion); d1.copy(epaule).sub(o.coude.position).normalize(); o.epaule.quaternion.setFromUnitVectors(d2, d1).multiply(o.coude.quaternion); o.epaule.position.copy(o.coude.position).addScaledVector(d1, this.lb);
  }
}
const S1 = new T.Vector3(), d1 = new T.Vector3(), d2 = new T.Vector3(), Q0 = new T.Quaternion();

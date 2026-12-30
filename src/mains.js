// Bras à la première personne. Main humaine articulée (25 os, licence MIT, voir public/mains/LICENCE.txt),
// avant-bras et manche fabriqués ici, coude et épaule calculés pour que le bras suive vraiment la main.
import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { lien, tenace } from './perso.js';
const DOIGTS = { pouce: ['thumb-metacarpal', 'thumb-phalanx-proximal', 'thumb-phalanx-distal', 'thumb-tip'] };
for (const [f, e] of [['index', 'index'], ['majeur', 'middle'], ['annulaire', 'ring'], ['auri', 'pinky']]) DOIGTS[f] = ['metacarpal', 'phalanx-proximal', 'phalanx-intermediate', 'phalanx-distal', 'tip'].map(x => `${e}-finger-${x}`);
const R = Math.PI / 180, X = new T.Vector3(1, 0, 0), Y = new T.Vector3(0, 1, 0), Z = new T.Vector3(0, 0, 1);
/** flexions en degrés : [écart, base, milieu, bout] ; pouce : [écart, opposition, base, bout] */
export const POSES = {
  poignee: { pouce: [18, 34, 22, 34], index: [3, 22, 30, 14], majeur: [0, 64, 78, 40], annulaire: [0, 68, 80, 42], auri: [-2, 70, 80, 44] },
  detente: { pouce: [18, 34, 22, 34], index: [3, 30, 52, 24], majeur: [0, 64, 78, 40], annulaire: [0, 68, 80, 42], auri: [-2, 70, 80, 44] },
  gardemain: { pouce: [30, 8, 6, 8], index: [4, 40, 46, 26], majeur: [1, 46, 50, 30], annulaire: [-1, 50, 52, 32], auri: [-4, 52, 54, 34] },
  poing: { pouce: [16, 46, 40, 46], index: [1, 66, 88, 48], majeur: [0, 72, 92, 52], annulaire: [0, 74, 92, 52], auri: [-1, 74, 90, 52] },
  ouverte: { pouce: [26, 8, 10, 12], index: [6, 16, 20, 12], majeur: [1, 22, 26, 16], annulaire: [-4, 28, 30, 18], auri: [-10, 32, 32, 20] },
  tendue: { pouce: [40, -6, 0, 4], index: [10, 2, 6, 4], majeur: [2, 3, 6, 4], annulaire: [-6, 5, 8, 5], auri: [-15, 8, 10, 6] },
  pointe: { pouce: [14, 44, 34, 40], index: [2, 2, 6, 4], majeur: [0, 6, 10, 6], annulaire: [0, 72, 88, 50], auri: [0, 74, 88, 50] },
  cadre: { pouce: [58, -18, 0, 0], index: [2, 4, 4, 3], majeur: [0, 64, 80, 46], annulaire: [0, 70, 86, 48], auri: [0, 72, 86, 48] },
  serre: { pouce: [24, 30, 26, 24], index: [8, 34, 44, 24], majeur: [2, 38, 46, 26], annulaire: [-4, 44, 48, 28], auri: [-10, 48, 50, 30] },
  chargeur: { pouce: [30, 26, 12, 14], index: [3, 34, 40, 20], majeur: [0, 38, 44, 24], annulaire: [-1, 42, 46, 26], auri: [-3, 46, 48, 28] },
};
// tenue de chaque personnage, d'après sa planche
const sombre = 0x1b1b1d;
export const TENUES = {
  rivet: { gant: 0x232120, accent: 0xc46a22, peau: 0xb98463, bras: 'nu', manche: 0x26221f, retrousse: 1 }, iris: { gant: 0x1d1f23, accent: 0x9aa7ad, mitaine: 1, peau: 0xe3bfa8, manche: 0x15464b, accentM: 0x9fb0b3 },
  lumen: { peau: 0x5b3826, manche: 0xe9b9c0, accentM: 0xf6e8e4, large: 1 }, mue: { gant: 0x19191b, accent: 0xb93a2c, manche: 0xb23a30, accentM: 0xe9c9bd, ecailles: 1 }, nacre: { peau: 0x9a6a4a, manche: 0xd8c39d, accentM: 0xb98a3a, ecailles: 1 },
  prisme: { gant: 0x1b1d24, accent: 0xaeb4c0, manche: 0x20327e, accentM: 0xb9c0cc }, sirocco: { gant: 0x232122, accent: 0xe0741e, mitaine: 1, peau: 0x6d432b, bras: 'nu' }, sonar: { gant: 0x1c1822, accent: 0x8a4fd0, manche: 0x2a2033, accentM: 0xd08a3a },
  sourdine: { gant: 0xdedfde, accent: 0x8fc4b4, manche: 0xe6e6e4, accentM: 0x8fc4b4 }, trame: { gant: 0x1d2219, accent: 0x7fae2c, manche: 0x39551f, accentM: 0xb79a45, ecailles: 1 },
};
let glb, tex;
export async function preparerMains() {
  if (glb) return; const l = new GLTFLoader(), f = async n => (await tenace(async () => { const r = await fetch(globalThis.__fichiers?.[n] ?? 'mains/' + n); if (!r.ok) throw new Error(n); return l.parseAsync(await r.arrayBuffer(), ''); })).scene;
  const t = async n => { const x = await tenace(() => new T.TextureLoader().loadAsync(lien(n))); x.wrapS = x.wrapT = T.RepeatWrapping; x.colorSpace = T.SRGBColorSpace; x.anisotropy = 8; return x; };
  const [G, D, cuir, toile] = await Promise.all([f('left.glb'), f('right.glb'), t('cuir.webp'), t('toile.webp')]); tex = { cuir, toile }; glb = { G, D };
}
/** arrondit le maillage : chaque arête est coupée et le nouveau point suit la courbure */
function affiner(g) {
  const p = g.attributes.position, n = g.attributes.normal, ji = g.attributes.skinIndex, jw = g.attributes.skinWeight, id = g.index.array, P = [...p.array], N = [...n.array], J = [...ji.array], W = []; for (let i = 0; i < p.count; i++) W.push(jw.getX(i), jw.getY(i), jw.getZ(i), jw.getW(i));
  const cle = new Map(), I = [], a = new T.Vector3(), b = new T.Vector3(), na = new T.Vector3(), nb = new T.Vector3(), m = new T.Vector3(), q = new T.Vector3();
  const mil = (i, j) => { const k = i < j ? i * 1e5 + j : j * 1e5 + i; if (cle.has(k)) return cle.get(k); a.fromArray(P, i * 3); b.fromArray(P, j * 3); na.fromArray(N, i * 3); nb.fromArray(N, j * 3); m.copy(a).add(b).multiplyScalar(.5); q.copy(m).addScaledVector(na, -(m.dot(na) - a.dot(na))).add(m.clone().addScaledVector(nb, -(m.dot(nb) - b.dot(nb)))).multiplyScalar(.5); m.lerp(q, .72); na.add(nb).normalize(); const w = {}; for (const v of [i, j]) for (let c = 0; c < 4; c++) w[J[v * 4 + c]] = (w[J[v * 4 + c]] ?? 0) + W[v * 4 + c]; const s = Object.entries(w).sort((x, y) => y[1] - x[1]).slice(0, 4), t = s.reduce((x, y) => x + y[1], 0) || 1; const r = P.length / 3; P.push(m.x, m.y, m.z); N.push(na.x, na.y, na.z); for (let c = 0; c < 4; c++) { J.push(+(s[c]?.[0] ?? 0)); W.push((s[c]?.[1] ?? 0) / t); } cle.set(k, r); return r; };
  for (let i = 0; i < id.length; i += 3) { const [x, y, z] = [id[i], id[i + 1], id[i + 2]], u = mil(x, y), v = mil(y, z), w = mil(z, x); I.push(x, u, w, u, y, v, w, v, z, u, v, w); }
  const r = new T.BufferGeometry(); r.setAttribute('position', new T.Float32BufferAttribute(P, 3)); r.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); r.setAttribute('skinIndex', new T.Uint16BufferAttribute(J, 4)); r.setAttribute('skinWeight', new T.Float32BufferAttribute(W, 4)); r.setIndex(I); return r;
}
/** matière projetée sans couture, en repère de repos : sert au cuir, à la peau et au tissu */
function matiere(couleur, genre, o = {}) {
  const m = new T.MeshStandardMaterial({ color: couleur, roughness: genre === 'peau' ? .56 : genre === 'cuir' ? .5 : .88, envMapIntensity: genre === 'peau' ? .8 : 1 });
  m.onBeforeCompile = s => {
    s.uniforms.tx = { value: genre === 'toile' ? tex.toile : tex.cuir }; s.uniforms.gonfle = { value: o.gonfle ?? 0 }; s.uniforms.nu = { value: new T.Color(o.peau ?? 0) };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float gonfle;varying vec3 vL,vNR;attribute float bout;varying float vB;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvL=position;vNR=normal;vB=bout;transformed+=normal*gonfle*(1.-bout);');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
uniform sampler2D tx;uniform vec3 nu;varying vec3 vL,vNR;varying float vB;
float tri(float e){vec3 w=pow(abs(vNR),vec3(5.));w/=w.x+w.y+w.z+1e-5;return dot(texture2D(tx,vL.zy*e).rgb*w.x+texture2D(tx,vL.xz*e).rgb*w.y+texture2D(tx,vL.xy*e).rgb*w.z,vec3(.33));}`)
      .replace('#include <map_fragment>', genre === 'toile' ? 'float tg=tri(11.),hh=tg;diffuseColor.rgb*=.45+tg*2.1;' : genre === 'cuir' ? `float tg=tri(14.),hh=tg;diffuseColor.rgb*=.30+tg*8.5;${o.mitaine ? 'float nb=smoothstep(.45,.55,vB);diffuseColor.rgb=mix(diffuseColor.rgb,nu*(.86+tri(38.)*1.2),nb);diffuseColor.rgb*=1.-.55*smoothstep(.12,.0,abs(vB-.5));' : ''}`
        : 'float tg=tri(38.),t2=tri(5.),t3=tri(1.7),hh=tg*1.6+t2*.6;diffuseColor.rgb*=.50+tg*4.2+(t3-.05)*3.;diffuseColor.gb*=1.-(t2-.05)*2.2;')
      .replace('#include <normal_fragment_maps>', `{float h=hh*${genre === 'toile' ? '.0022' : genre === 'cuir' ? '.0046' : '.0014'};vec3 sx=dFdx(-vViewPosition),sy=dFdy(-vViewPosition);vec3 r1=cross(sy,normal),r2=cross(normal,sx);float dt=dot(sx,r1);vec3 gr=sign(dt)*(dFdx(h)*r1+dFdy(h)*r2);vec3 nn=abs(dt)*normal-gr;float ln=dot(nn,nn);if(ln>1e-24&&ln<1e24)normal=nn/sqrt(ln);}`)
      .replace('#include <lights_fragment_end>', genre === 'peau' || o.mitaine ? '#include <lights_fragment_end>\nreflectedLight.directDiffuse+=diffuseColor.rgb*vec3(.05,.012,.006);' : '#include <lights_fragment_end>');
  }; m.customProgramCacheKey = () => genre + (o.mitaine ? 'm' : ''); return m;
}
/** tube le long de +z, avec plis ; f(t, angle) rend le rayon */
function tube(f, L, nz = 48, na = 36, z0 = 0) {
  const P = [], I = []; for (let i = 0; i <= nz; i++) for (let k = 0; k <= na; k++) { const t = i / nz, a = k / na * Math.PI * 2, r = f(t, a); P.push(Math.cos(a) * r[0], Math.sin(a) * r[1], z0 + t * L + (r[2] ?? 0)); } const w = na + 1; for (let i = 0; i < nz; i++) for (let k = 0; k < na; k++) { const a = i * w + k; I.push(a, a + 1, a + w, a + 1, a + w + 1, a + w); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); const n = g.attributes.normal; for (let i = 0; i <= nz; i++) { const a = i * w, b = a + na, x = n.getX(a) + n.getX(b), y = n.getY(a) + n.getY(b), z = n.getZ(a) + n.getZ(b), l = Math.hypot(x, y, z) || 1; n.setXYZ(a, x / l, y / l, z / l); n.setXYZ(b, x / l, y / l, z / l); } g.setAttribute('bout', new T.Float32BufferAttribute(new Float32Array(n.count), 1)); return g;
}
const plis = (t, a, k) => k * (.55 * Math.sin(t * 19 + 1.9 * Math.sin(a + .6) + a) + .45 * Math.sin(t * 37 - 1.5 * a + 2 * Math.sin(t * 9)) + .30 * Math.sin(3 * a + t * 13));

export class Bras {
  constructor(cote, nom) {
    const S = this.S = TENUES[nom] ?? TENUES.rivet; this.cote = cote; this.s = cote === 'D' ? 1 : -1; this.racine = new T.Group(); this.visible = true; const src = glb[cote]; let mesh; src.updateMatrixWorld(true); src.traverse(o => { if (o.isSkinnedMesh) mesh = o; });
    // os remis en chaîne : poignet, puis phalanges
    this.os = {}; const mon = {}; for (const b of mesh.skeleton.bones) mon[b.name] = b.matrixWorld.clone(); const inv = mon.wrist.clone().invert(); const cree = (n, par) => { const o = new T.Bone(); o.name = n; mon[par ?? 'wrist'].clone().invert().multiply(mon[n]).decompose(o.position, o.quaternion, o.scale); o.userData.q = o.quaternion.clone(); this.os[n] = o; return o; };
    const w = new T.Bone(); w.name = 'wrist'; this.os.wrist = w; this.racine.add(w); for (const L of Object.values(DOIGTS)) { let p = 'wrist'; for (const n of L) { this.os[p].add(cree(n, p)); p = n; } }
    const g = affiner(mesh.geometry), bones = mesh.skeleton.bones.map(b => this.os[b.name]); g.applyMatrix4(inv.clone().multiply(mesh.matrixWorld)); const no = bones.map(b => b.name), bt = new Float32Array(g.attributes.position.count), rep = {}; for (const n of no) rep[n] = new T.Vector3().setFromMatrixPosition(inv.clone().multiply(mon[n]));
    if (S.mitaine) { const v = new T.Vector3(); for (let i = 0; i < bt.length; i++) { v.fromBufferAttribute(g.attributes.position, i); let b = 0; for (const [f, L] of Object.entries(DOIGTS)) { const [A, B] = f === 'pouce' ? [rep[L[1]], rep[L[2]]] : [rep[L[2]], rep[L[3]]]; const d = B.clone().sub(A), t = v.clone().sub(A).dot(d) / d.lengthSq(), pr = v.distanceTo(A.clone().addScaledVector(d, t)); if (pr < .017) b = Math.max(b, Math.min(1, Math.max(0, (t - .12) * 3.2))); } bt[i] = b; } } g.setAttribute('bout', new T.BufferAttribute(bt, 1));
    this.racine.updateMatrixWorld(true); const mat = S.gant ? matiere(S.gant, 'cuir', { gonfle: .0013, mitaine: S.mitaine, peau: S.peau }) : matiere(S.peau, 'peau'); this.main = new T.SkinnedMesh(g, mat); this.main.frustumCulled = false; this.racine.add(this.main); this.racine.updateMatrixWorld(true);
    this.main.bind(new T.Skeleton(bones, no.map(n => (n === 'wrist' ? new T.Matrix4() : inv.clone().multiply(mon[n])).invert())), new T.Matrix4()); this.main.castShadow = this.main.receiveShadow = true;
    // ongles sur la peau nue, coques sur les gants
    const ong = new T.MeshStandardMaterial({ color: new T.Color(S.peau ?? 0).lerp(new T.Color(0xffd9cc), .42), roughness: .28 }), coq = new T.MeshStandardMaterial({ color: new T.Color(S.gant ?? 0).multiplyScalar(1.35), roughness: .42 }), acc = matiere(S.accent ?? 0, 'toile');
    for (const [f, L] of Object.entries(DOIGTS)) { const d = L.at(-2), e = rep[L.at(-1)].distanceTo(rep[d]); if (!S.gant || S.mitaine) { const n = new T.Mesh(new T.SphereGeometry(1, 18, 10), ong); n.scale.set(f === 'pouce' ? .0062 : .0050, .0014, f === 'pouce' ? .0080 : .0064); n.position.set(0, f === 'pouce' ? .0072 : .0058, -e * (f === 'pouce' ? .62 : .60)); n.rotation.x = -.16; this.os[d].add(n); }
      if (S.gant && f !== 'pouce') { const c = new T.Mesh(new T.SphereGeometry(1, 18, 12), coq); c.scale.set(.0098, .0034, .0112); c.position.set(0, .0098, .0010); this.os[L[1]].add(c); const c2 = new T.Mesh(c.geometry, coq); c2.scale.set(.0066, .0028, .0098); c2.position.set(0, .0088, -.018); this.os[L[1]].add(c2); c.castShadow = c2.castShadow = true; } }
    // avant-bras et haut du bras, le long de +z
    this.avant = new T.Group(); this.haut = new T.Group(); const nu = S.bras === 'nu', ajout = (gr, geo, m) => { const o = new T.Mesh(geo, m); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; gr.add(o); return o; };
    const peauM = S.peau ? matiere(S.peau, 'peau') : null, man = S.manche ? matiere(S.manche, 'toile') : null, acM = matiere(S.accentM ?? S.accent ?? 0x888888, 'toile'), mus = (t, a) => { const m = Math.sin(Math.min(1, t * 1.15) * Math.PI) * .010, r = .0255 + .0150 * t ** .8 + m; return [r * 1.10, r * (.82 + .16 * t)]; };
    if (nu || !S.gant) ajout(this.avant, tube(mus, .255, 40, 32, S.gant ? .012 : -.012), peauM);
    if (S.gant) { ajout(this.avant, tube((t, a) => [.0362 + .0016 * Math.sin(t * Math.PI), .0318 + .0016 * Math.sin(t * Math.PI)], .046, 14, 32, -.010), matiere(new T.Color(S.gant).multiplyScalar(.8), 'cuir')); ajout(this.avant, tube(() => [.0382, .0336], .013, 4, 32, .010), acM === null ? man : matiere(S.accent, 'toile')); }
    if (!nu) { const l = S.large; ajout(this.avant, tube((t, a) => { const b = l ? .058 - .016 * t + .012 * Math.max(0, .3 - t) : .0385 + .021 * t, k = plis(t, a, l ? .0050 : .0026) * Math.min(1, t * 6); const ec = S.ecailles ? .0013 * Math.abs(Math.sin(t * 46 + 0) * Math.sin(a * 9 + Math.floor(t * 46 / Math.PI) * 1.57)) : 0; return [b + k + ec, (b + k + ec) * .92 + (l && Math.sin(a) < 0 ? -Math.sin(a) * .022 * (1 - t) : 0)]; }, .28, 90, 60, l ? .018 : .026), man); ajout(this.avant, tube(() => l ? [.0640, .0600] : [.0402, .0372], .010, 4, 44, l ? .014 : .024), acM); if (l) { const g2 = tube((t, a) => { const b = .062 - .01 * t; return [b, b * .94]; }, .05, 4, 40, .02); ajout(this.avant, g2, acM).material.side = T.DoubleSide; } }
    if (S.retrousse) ajout(this.avant, tube((t, a) => { const b = .055 + .006 * Math.sin(t * 9) + plis(t, a, .0030); return [b, b * .92]; }, .13, 40, 48, .175), man);
    ajout(this.haut, tube((t, a) => { const b = (nu && !S.retrousse ? .047 + .012 * Math.sin(t * Math.PI) : .058 + .008 * t + plis(t, a, .004)); return [b, b]; }, .30, 30, 36, -.02), nu && !S.retrousse ? peauM : man);
    this.p = {}; this.poser('ouverte', 1);
  }
  poser(n, k = 1) { const c = POSES[n]; for (const f in DOIGTS) { const a = this.p[f] ??= [...c[f]]; for (let i = 0; i < 4; i++) a[i] += (c[f][i] - a[i]) * k; } }
  /** e : épaule dans le repère de la vue ; place doigts, avant-bras et bras */
  maj(parent, e, pole) {
    const s = this.s, q = new T.Quaternion(), tourne = (n, x, y, z) => { const o = this.os[n]; o.quaternion.copy(o.userData.q).multiply(q.setFromEuler(new T.Euler(x * R, y * R, z * R, 'YXZ'))); };
    for (const f in DOIGTS) { const L = DOIGTS[f], a = this.p[f]; if (f === 'pouce') { tourne(L[0], -a[1] * .55, -s * a[0] * -.5, s * a[1] * .5); tourne(L[1], -a[2], 0, 0); tourne(L[2], -a[3], 0, 0); } else { tourne(L[1], -a[1], s * a[0], 0); tourne(L[2], -a[2], 0, 0); tourne(L[3], -a[3], 0, 0); } }
    this.racine.updateWorldMatrix(true, true); const inv = parent.matrixWorld.clone().invert(), P = new T.Vector3().setFromMatrixPosition(this.racine.matrixWorld).applyMatrix4(inv), qm = this.racine.getWorldQuaternion(new T.Quaternion()).premultiply(parent.getWorldQuaternion(new T.Quaternion()).invert());
    const l1 = .262, l2 = .29, D = P.clone().sub(e); let L = D.length(); D.divideScalar(L || 1); const ep = e.clone(); if (L > (l1 + l2) * .985) { ep.copy(P).addScaledVector(D, -(l1 + l2) * .985); L = (l1 + l2) * .985; } const co = (l2 * l2 + L * L - l1 * l1) / (2 * l2 * L), an = Math.acos(Math.max(-1, Math.min(1, co))), pl = pole.clone().addScaledVector(D, -pole.dot(D)).normalize(), C = ep.clone().addScaledVector(D, Math.cos(an) * l2).addScaledVector(pl, Math.sin(an) * l2);
    if (this.avant.parent !== parent) parent.add(this.avant, this.haut); const vers = (g, a, b, haut) => { const z = b.clone().sub(a).normalize(), x = haut.clone().cross(z).normalize(), y = z.clone().cross(x); g.position.copy(a); g.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, z)); };
    vers(this.avant, P, C, Y.clone().applyQuaternion(qm)); vers(this.haut, C, ep, Y); this.avant.visible = this.haut.visible = this.racine.visible && this.visible;
  }
  liberer() { for (const o of [this.racine, this.avant, this.haut]) o.removeFromParent(); }
}

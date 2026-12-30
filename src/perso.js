// Personnages : volume sculpté depuis les planches, peau projetée depuis ces mêmes images, gestes calculés.
import * as T from 'three';
import { lireBin, texture, geometrie } from './bras.js';
/** dans la version en un seul fichier, les données sont déjà dans la page */
export const lien = n => globalThis.__fichiers?.[n] ?? `perso/${n}`;
/** relance un chargement raté au lieu d'abandonner la partie */
export async function tenace(f, essais = 5) { for (let i = 0; ; i++) try { return await f(); } catch (e) { if (i >= essais - 1) throw e; await new Promise(r => setTimeout(r, 400 * 2 ** i)); } }
const prendre = (n, t) => tenace(async () => { const r = await fetch(lien(n)); if (!r.ok) throw new Error(n + ' ' + r.status); return r[t](); });
const TY = { f4: Float32Array, u4: Uint32Array, u2: Uint16Array, u1: Uint8Array, i1: Int8Array };
export async function chargerBin(nom) {
  const [j, b] = await Promise.all([prendre(nom + '.json', 'json'), prendre(nom + '.bin', 'arrayBuffer')]);
  const a = {}; for (const [k, d] of Object.entries(j.attributs)) a[k] = { t: new TY[d.t](b, d.debut, d.n), pas: d.pas }; return { a, os: j.os, j };
}
/** personnages refaits en volume complet (outils/blender) ; les autres gardent l'ancienne méthode */
/** liseré qui détache l'adversaire du décor : corail d'origine, jaune ou violet pour les daltoniens (nouvelle direction artistique seulement) */
export const CONTOUR = { c: { value: new T.Color(0xff405c) }, f: { value: 0 } }; export const ECLAT = { value: 0 }; const LISERES = { corail: 0xff405c, jaune: 0xffe23d, violet: 0xb02bff };
export const reglerContour = n => { CONTOUR.c.value.set(LISERES[n] ?? LISERES.corail); CONTOUR.f.value = 1; };
const liserer = s => { s.uniforms.lisC = CONTOUR.c; s.uniforms.lisF = CONTOUR.f; s.uniforms.ecl = ECLAT; s.fragmentShader = s.fragmentShader.replace('void main() {', 'uniform vec3 lisC;uniform float lisF;uniform float ecl;\nvoid main() {').replace('#include <opaque_fragment>', 'if(lisF>0.){float li=1.-abs(dot(normalize(nonPerturbedNormal),normalize(vViewPosition)));float lo=smoothstep(3.,16.,length(vViewPosition));li=smoothstep(mix(.74,.42,lo),mix(.98,.86,lo),li);outgoingLight=mix(outgoingLight,lisC*1.15,li*mix(.55,.92,lo));outgoingLight=mix(outgoingLight,vec3(1.,.96,.90),ecl);}\n#include <opaque_fragment>'); };
const VOLUME = new Set(['rivet']), VOLUME_DA = new Set(['iris', 'rivet', 'nacre', 'mue', 'lumen', 'prisme', 'sirocco', 'sonar', 'sourdine', 'trame']);
async function chargerVolume(nom, sfx = '_3d') {
  const [{ h, t }, map, r, nm] = await Promise.all([lireBin(`perso/${nom}${sfx}.bin`), texture(`perso/${nom}${sfx}_c.webp`, true), texture(`perso/${nom}${sfx}_r.webp`), sfx ? texture(`perso/${nom}${sfx}_n.webp`) : null]);
  const g = geometrie(t, '0'); g.setAttribute('skinIndex', new T.BufferAttribute(t.i0, 4)); g.setAttribute('skinWeight', new T.BufferAttribute(t.w0, 4, true)); g.computeBoundingSphere();
  const m = new T.MeshStandardMaterial({ map, roughnessMap: r, bumpMap: r, bumpScale: .8, roughness: 1, metalness: 0, ...nm && { normalMap: nm, normalScale: new T.Vector2(1.25, 1.25), bumpMap: null } }), voile = m.userData.voile = { value: 0 };
  m.onBeforeCompile = s => { s.uniforms.voile = voile; s.fragmentShader = s.fragmentShader.replace('void main() {', 'uniform float voile;\nvoid main() {\nif(voile>.001&&fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))))<voile)discard;'); liserer(s); };
  return { g, m, os: h.os, taille: h.taille };
}
export async function chargerPerso(nom, da) {
  if (da && VOLUME_DA.has(nom)) return chargerVolume(nom, '_da');
  if (VOLUME.has(nom)) return chargerVolume(nom);
  const [{ a, os, j }, tex] = await Promise.all([chargerBin(nom), tenace(() => new T.TextureLoader().loadAsync(lien(nom + '.webp')))]);
  tex.colorSpace = T.SRGBColorSpace; tex.anisotropy = 8;
  const g = new T.BufferGeometry(), n = a.pos.t.length / 3, P = new Float32Array(n * 3), { lo, hi, uv: U } = j; for (let i = 0; i < n * 3; i++) P[i] = lo[i % 3] + a.pos.t[i] / 65535 * (hi[i % 3] - lo[i % 3]);
  const u1 = new Float32Array(n * 2), u2 = new Float32Array(n * 2), u3 = new Float32Array(n * 2); for (let i = 0; i < n; i++) { const x = P[i * 3] / U.ech, y = 1 - (U.sol - P[i * 3 + 1] / U.ech) / U.h, z = U.cz - P[i * 3 + 2] / U.ech; u1[i * 2] = (U.cx + x) / U.l; u2[i * 2] = (U.od + U.cxb - x) / U.l; u3[i * 2] = (U.op + z) / U.l; u1[i * 2 + 1] = u2[i * 2 + 1] = u3[i * 2 + 1] = y; }
  const at = (k, v, s, no) => g.setAttribute(k, new T.BufferAttribute(v, s, no)); at('position', P, 3); at('normal', a.nor.t, 3, true); at('norRepos', a.nor.t, 3, true); at('uv', u1, 2); at('uvb', u2, 2); at('uvs', u3, 2); at('vue', a.vue.t, 1, true); at('skinIndex', a.ji.t, 4); at('skinWeight', a.jw.t, 4, true); g.setIndex(new T.BufferAttribute(a.idx.t, 1));
  const m = new T.MeshStandardMaterial({ map: tex, roughness: .78, metalness: 0, envMapIntensity: .9 });
  const voile = m.userData.voile = { value: 0 };
  m.onBeforeCompile = s => {
    s.uniforms.voile = voile;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 uvb;attribute vec2 uvs;attribute float vue;attribute vec3 norRepos;varying vec2 vB;varying vec2 vS;varying vec3 vP;').replace('#include <begin_vertex>', `#include <begin_vertex>
 vB=uvb;vS=uvs; float f=pow(max(norRepos.z+.10,0.),3.),d=pow(max(-norRepos.z+.10,0.),3.),c=pow(abs(norRepos.x),3.)*1.6*vue; vP=vec3(f,d,c)/(f+d+c+1e-5);`);
    s.fragmentShader = s.fragmentShader.replace('#include <map_pars_fragment>', `#include <map_pars_fragment>
uniform float voile;varying vec2 vB;varying vec2 vS;varying vec3 vP;
vec3 peau(){vec3 w=pow(max(vP,vec3(0.)),vec3(2.5));w/=w.x+w.y+w.z+1e-5;return texture2D(map,vMapUv).rgb*w.x+texture2D(map,vB).rgb*w.y+texture2D(map,vS).rgb*w.z;}
float relief(vec3 c){return dot(c,vec3(.3,.6,.1));}`)
      .replace('#include <map_fragment>', 'if(voile>.001&&fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))))<voile)discard; vec3 pe=peau(); diffuseColor.rgb*=pe*1.12;')
      .replace('#include <roughnessmap_fragment>', 'float lu=relief(pe); float roughnessFactor=roughness-smoothstep(.02,.22,max(pe.r-pe.g,0.))*.22;')
      .replace('#include <normal_fragment_maps>', `{float h=relief(pe)*.009;vec3 sx=dFdx(-vViewPosition),sy=dFdy(-vViewPosition);vec3 r1=cross(sy,normal),r2=cross(normal,sx);float dt=dot(sx,r1);vec3 gr=sign(dt)*(dFdx(h)*r1+dFdy(h)*r2);vec3 nn=abs(dt)*normal-gr;float ln=dot(nn,nn);if(ln>1e-24&&ln<1e24)normal=nn/sqrt(ln);}`);
    liserer(s);
  };
  return { g, m, os, taille: j.taille };
}

const X = new T.Vector3(1, 0, 0), Y = new T.Vector3(0, 1, 0), Z = new T.Vector3(0, 0, 1);
const a = new T.Vector3(), b = new T.Vector3(), c = new T.Vector3(), d = new T.Vector3(), q1 = new T.Quaternion(), q2 = new T.Quaternion(), m1 = new T.Matrix4(), m2 = new T.Matrix4();
function base(m, dir, pole) { const y = dir.clone().normalize(), x = pole.clone().cross(y).normalize(), z = x.clone().cross(y); return m.makeBasis(x, y, z); }
const lisse = (v, c, k, dt) => v + (c - v) * (1 - Math.exp(-k * dt));

export class Perso {
  constructor(tpl, fusil, lame) {
    this.groupe = new T.Group(); this.os = {}; const noms = Object.keys(tpl.os), bones = noms.map(n => { const o = new T.Bone(); o.name = n; this.os[n] = o; return o; });
    this.repos = {}; for (const n of noms) { const { parent, p } = tpl.os[n]; this.repos[n] = new T.Vector3(...p); if (parent) { const q = tpl.os[parent].p; this.os[n].position.set(p[0] - q[0], p[1] - q[1], p[2] - q[2]); this.os[parent].add(this.os[n]); } else this.os[n].position.set(...p); }
    this.pivot = new T.Group(); this.pivot.add(this.os.bassin); this.groupe.add(this.pivot); this.groupe.updateMatrixWorld(true);
    this.mesh = new T.SkinnedMesh(tpl.g, tpl.m); this.mesh.bind(new T.Skeleton(bones)); this.mesh.castShadow = this.mesh.receiveShadow = true; this.mesh.frustumCulled = false; this.pivot.add(this.mesh); this.mat = tpl.m;
    this.radio = new T.SkinnedMesh(tpl.g, new T.MeshBasicMaterial({ color: new T.Color(3, .5, .2), transparent: true, opacity: .5, depthFunc: T.GreaterDepth, depthWrite: false })); this.radio.bind(this.mesh.skeleton, this.mesh.bindMatrix); this.radio.frustumCulled = false; this.radio.visible = false; this.radio.renderOrder = 8; this.pivot.add(this.radio);
    this.hBassin = tpl.os.bassin.p[1]; this.zBassin = tpl.os.bassin.p[2];
    this.porte = new T.Group(); this.os.buste.add(this.porte); if (fusil) { this.fusil = fusil; this.porte.add(fusil); }
    if (lame) { this.lame = lame; lame.position.set(0, -.095, .030); lame.rotation.set(0, Math.PI / 2, 0); lame.rotation.order = 'YXZ'; this.os.mainD.add(lame); lame.visible = false; }
    this.phase = Math.random(); this.k = { vx: 0, vz: 0, bas: 0, glisse: 0, air: 0, vise: 0, recul: 0, touche: 0, main: 0, coup: 0 }; this.mort = 0; this.t = Math.random() * 9;
  }
  /** plie un membre à deux os pour que son bout arrive sur la cible (repère du groupe) */
  membre(h, m, bout, cible, pole) {
    const inv = m2.copy(this.groupe.matrixWorld).invert(), H = this.os[h], M = this.os[m]; H.parent.updateWorldMatrix(true, false);
    const A = a.setFromMatrixPosition(H.parent.matrixWorld).clone(); A.copy(H.position).applyMatrix4(H.parent.matrixWorld).applyMatrix4(inv);
    const r0 = this.repos[h], r1 = this.repos[m], r2 = this.repos[bout], l1 = r1.distanceTo(r0), l2 = r2.distanceTo(r1);
    const D = cible.clone().sub(A); let L = Math.min(D.length(), (l1 + l2) * .995); D.normalize(); const co = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), ang = Math.acos(Math.max(-1, Math.min(1, co)));
    const p = pole.clone().addScaledVector(D, -pole.dot(D)).normalize(), E = A.clone().addScaledVector(D, Math.cos(ang) * l1).addScaledVector(p, Math.sin(ang) * l1), F = A.clone().addScaledVector(D, L);
    const oriente = (os, d0, d1, p0) => { base(m1, d0, p0); q1.setFromRotationMatrix(m1); base(m1, d1, p); q2.setFromRotationMatrix(m1).multiply(q1.invert()); const w = this.groupe.getWorldQuaternion(new T.Quaternion()).multiply(q2); os.quaternion.copy(os.parent.getWorldQuaternion(new T.Quaternion()).invert().multiply(w)); os.updateWorldMatrix(false, false); };
    const p0 = h.startsWith('cuisse') ? Z : new T.Vector3(h.endsWith('D') ? -.5 : .5, 0, -1).normalize();
    oriente(H, r1.clone().sub(r0), E.clone().sub(A), p0); oriente(M, r2.clone().sub(r1), F.clone().sub(E), p0);
  }
  /** e : vitesse locale (vx droite du perso, vz avant), sol, bas, glisse, vise, hauteur du regard */
  maj(dt, e) {
    const k = this.k, o = this.os; this.t += dt; k.vx = lisse(k.vx, e.vx, 9, dt); k.vz = lisse(k.vz, e.vz, 9, dt); k.bas = lisse(k.bas, e.bas ? 1 : 0, 11, dt); k.glisse = lisse(k.glisse, e.glisse ? 1 : 0, 13, dt); k.air = lisse(k.air, e.sol ? 0 : 1, 12, dt); k.vise = lisse(k.vise, e.vise ? 1 : 0, 9, dt); k.recul = lisse(k.recul, 0, 16, dt); k.touche = lisse(k.touche, 0, 9, dt);
    this.mort = e.mort ? Math.min(1, this.mort + dt * 1.7) : 0;
    const v = Math.hypot(k.vx, k.vz), cad = v < .2 ? 0 : .95 + v * .115, cyc = cad ? v / cad : 0; this.phase = (this.phase + cad * dt) % 1; const m = Math.min(1, v / 1.2), course = Math.min(1, Math.max(0, (v - 3.5) / 3.5));
    const dx = v > .05 ? k.vx / v : 0, dz = v > .05 ? k.vz / v : 1, ph = this.phase * Math.PI * 2;
    const chute = this.mort ? 1 - (1 - this.mort) ** 2.5 : 0;
    const hb = this.hBassin - .045 - k.bas * .30 - k.glisse * .22 - Math.abs(Math.cos(ph)) * .055 * m * (1 - k.glisse) - k.air * .02 + Math.sin(this.t * 1.7) * .004;
    this.pivot.rotation.set(-chute * 1.45, 0, chute * .18); this.pivot.position.set(0, chute * .16, chute * -.05);
    o.bassin.position.set(Math.sin(ph) * .018 * m, hb, this.zBassin);
    o.bassin.rotation.set(.05 + course * .16 * dz - k.glisse * .55 + k.bas * .12, Math.sin(ph) * .13 * m * dz, Math.cos(ph) * .03 * m - dx * .05 * m);
    const bx = o.bassin.rotation.x, by = o.bassin.rotation.y; o.ventre.rotation.set(.03 + course * .05 + k.bas * .12 + k.glisse * .22, -by * .8 - .10, 0);
    o.buste.rotation.set(-bx * .75 + e.regard * -.35 + Math.sin(this.t * 1.7) * .008 + k.touche * -.18 + k.bas * .05, -by * .7 - .14, k.touche * .10); o.tete.rotation.set(-.02 - e.regard * .5 - bx * .2 + k.touche * -.15 + k.vise * .04, .22, -k.vise * .06);
    this.groupe.updateMatrixWorld(true);
    // jambes : le pied d'appui reste planté pendant que le corps avance
    for (const [s, dec] of [['D', 0], ['G', .5]]) {
      const cote = s === 'D' ? -1 : 1, f = (this.phase + dec) % 1, app = .60 - course * .22, pas = Math.min(cyc * app, 1.05) * m; let av, y, pied;
      if (f < app) { const u = f / app; av = .5 - u; y = 0; pied = u > .7 ? (u - .7) * 2.0 * m : u < .15 ? -(.15 - u) * 2 * m : 0; } else { const u = (f - app) / (1 - app), w = u * u * (3 - 2 * u); av = -.5 + w; y = Math.sin(u * Math.PI) * (.10 + course * .26) * m; pied = Math.sin((1 - u) * Math.PI * .9) * .8 * (.3 + course) * m; }
      const r = this.repos['pied' + s], cible = c.set(r.x * (.86 + k.bas * .3) + dx * av * pas, r.y + y, r.z + dz * av * pas - (1 - m) * cote * .13 + k.bas * cote * -.10).clone();
      if (k.air > .01) cible.lerp(d.set(r.x * .8, r.y + .22 + (s === 'D' ? .16 : 0), r.z + (s === 'D' ? .16 : -.30)), k.air);
      if (k.glisse > .01) cible.lerp(d.set(r.x * .7, r.y + (s === 'D' ? .06 : .02), r.z + (s === 'D' ? .84 : .36)), k.glisse);
      if (chute) cible.lerp(d.set(r.x * 1.3, r.y + .04, r.z + (s === 'D' ? .12 : .02)), chute);
      this.membre('cuisse' + s, 'tibia' + s, 'pied' + s, cible.applyMatrix4(chute ? m1.makeRotationFromEuler(this.pivot.rotation).setPosition(this.pivot.position) : m1.identity()), d.set(cote * (.16 + k.bas * .35), chute ? .8 : 0, 1).clone());
      const F = o['pied' + s]; F.quaternion.copy(F.parent.getWorldQuaternion(q1).invert().multiply(this.pivot.getWorldQuaternion(q2))).multiply(q1.setFromAxisAngle(X, (pied + k.air * .5 - k.glisse * .7) * (1 - chute)));
    }
    // fusil : à l'épaule en visée, en travers du torse en course, puis les mains vont le chercher
    const basse = Math.min(1, course * (1 - k.vise)) * (1 - k.glisse * .6), P = this.porte;
    P.position.set(-.135 + basse * .06, .055 - basse * .10 + Math.sin(ph * 2) * .012 * m, .36 - basse * .05 - k.recul * .05);
    P.rotation.set(-e.regard * .65 + .02 - basse * .38 - k.recul * .06, Math.PI + .24 + basse * .42, basse * .12, 'YXZ');
    k.main = lisse(k.main, e.arme === 'couteau' ? 1 : 0, 11, dt); k.coup = Math.max(0, k.coup - dt * 2.3); const C = k.main;
    if (this.lame) this.lame.visible = C > .5 && this.mort < .8;
    if (C > .5) { P.position.set(.03, .04, -.21); P.rotation.set(-1.05, 0, 0, 'YXZ'); P.rotation.y = -Math.PI / 2; }                    // le fusil passe dans le dos
    this.mat.userData.voile.value = lisse(this.mat.userData.voile.value, e.voile ? .965 : 0, 7, dt); const cachee = this.mat.userData.voile.value > .4; this.mesh.castShadow = !cachee; if (cachee && this.lame) this.lame.visible = false; if (this.fusil) this.fusil.visible = this.mort < .55 && !cachee; P.updateWorldMatrix(true, true);
    const inv = new T.Matrix4().copy(this.groupe.matrixWorld).invert(), pt = (x, y, z) => new T.Vector3(x, y, z).applyMatrix4(P.matrixWorld).applyMatrix4(inv);
    const mou = this.mort > .4 ? (this.mort - .4) / .6 : 0;
    for (const [s, x, y, z, px] of [["D", .045, -.115, .155, -.75], ["G", -.075, -.105, -.13, .55]]) { let cib = pt(x, y, z);
      if (C > .02) { const cote = s === 'D' ? -1 : 1, sw = Math.sin(ph + (s === 'D' ? 0 : Math.PI)) * m * (.12 + course * .16), co = s === 'D' ? Math.sin(Math.min(1, (1 - k.coup) * 1.6) * Math.PI) * (k.coup > 0 ? 1 : 0) : 0, B = o.buste;
        const libre = new T.Vector3(cote * (.27 - course * .05) + co * .34, -.10 + course * .06 + Math.abs(sw) * .25 + co * .20, .30 + sw + co * .26 - k.glisse * .1).applyMatrix4(B.matrixWorld).applyMatrix4(inv); cib.lerp(libre, C > .5 ? 1 : C * 2); } if (mou) cib.lerp(new T.Vector3(this.repos['main' + s].x * 1.7, .95, .1).applyMatrix4(m1.makeRotationFromEuler(this.pivot.rotation)), mou); this.membre('bras' + s, 'avantbras' + s, 'main' + s, cib, new T.Vector3(px, -1, -.25)); o['main' + s].rotation.set(s === 'G' ? -.5 : -.25, 0, s === 'G' ? .5 : -.2); }
  }
}

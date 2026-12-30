import { BASE } from './base.js';
// Vue à la première personne v2 : arme, mains articulées, visée alignée sur la mire, recharges décomposées.
import * as THREE from 'three';
import { BrasV2, POSES } from './bras.js';
import { armeV2 } from './armes-v2.js';
import { ARMES } from '../sim/data.js';
import { son } from './son.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion(), H = Math.hypot, cl = (v, a, b) => Math.max(a, Math.min(b, v)), sm = x => { x = cl(x, 0, 1); return x * x * (3 - 2 * x); }, seg = (x, a, b) => sm((x - a) / (b - a)), pulse = x => Math.sin(Math.PI * cl(x, 0, 1)), eul = (x, y, z) => Q().setFromEuler(new THREE.Euler(x, y, z, 'YXZ'));
let P; const prises = () => P ||= fetch(BASE + 'assets/v2/prises.json').then(r => r.json());
// Tenue reprise du prototype REYN de Celestin : arme serrée contre l'épaule, canon tourné vers le centre, tout bouge sur des ressorts.
const HIP = { Fusil: [.15, -.12, -.275], Pompe: [.15, -.122, -.285], Sniper: [.155, -.135, -.285], Pistolet: [.115, -.112, -.37] }, HIPR = [.03, .165, -.05], VISE = { Fusil: .30, Pompe: .30, Sniper: .10, Pistolet: .36 };
const HIP_ID = { Sniper_Magma: [.02, -.05, .02], Sniper_Nebuleuse: [.03, -.07, .02] }; // crosses très hautes : arme plus basse
const FORCE = { Fusil: 1, Pompe: 2.3, Sniper: 2.5, Pistolet: 1.25 };
class Ressort { constructor(k, a) { this.x = this.v = 0; this.k = k; this.a = a; } maj(c, dt) { const n = Math.max(1, Math.ceil(dt * 240)); for (let i = 0; i < n; i++) { this.v += ((c - this.x) * this.k - this.v * this.a) * dt / n; this.x += this.v * dt / n; } return this.x; } }
const mix = (a, b, t) => a + (b - a) * t;
function cles(T, t) { if (t <= T[0][0]) return T[0].slice(1); for (let n = 1; n < T.length; n++) if (t < T[n][0]) { const k = sm((t - T[n - 1][0]) / (T[n][0] - T[n - 1][0])); return T[n].slice(1).map((v, i) => mix(T[n - 1][i + 1], v, k)); } return T.at(-1).slice(1); }
const plus = (e, t, n = 1) => { for (let i = 0; i < 6; i++) e[i] += t[i] * n; }, vers = (e, t, n) => { for (let i = 0; i < 6; i++) e[i] += (t[i] - e[i]) * n; };
// Couteau : temps, puis décalage et rotation de la main (droite, gauche)
const CK = {
  D0: [.142, -.118, -.345, .1, -.38, -.18], G0: [-.158, -.138, -.325, .16, -.3, .3],
  aller: [[[0, 0, 0, 0, 0, 0, 0], [.17, .06, .075, .06, .1, -.75, -.45], [.3, -.115, .055, -.125, .05, .35, -.1], [.42, -.255, -.02, -.075, 0, 1.05, .25], [.6, -.225, -.055, .01, 0, .85, .3], [1, 0, 0, 0, 0, 0, 0]], [[0, 0, 0, 0, 0, 0, 0], [.25, -.045, -.03, .06, -.2, .1, .2], [.6, -.03, -.02, .04, -.1, .1, .1], [1, 0, 0, 0, 0, 0, 0]]],
  retour: [[[0, -.1, 0, 0, 0, .5, .1], [.16, -.235, .08, .03, .15, 1.1, .75], [.3, -.06, .03, -.14, -.05, .1, .45], [.42, .085, -.07, -.09, -.35, -.65, 0], [.6, .075, -.095, 0, -.3, -.5, -.1], [1, 0, 0, 0, 0, 0, 0]], [[0, 0, 0, 0, 0, 0, 0], [.3, .02, .025, .03, .1, -.1, -.2], [1, 0, 0, 0, 0, 0, 0]]],
  lourd: [[[0, 0, 0, 0, 0, 0, 0], [.28, .035, .085, .14, .25, -.55, -.35], [.38, .035, .09, .15, .28, -.58, -.38], [.46, -.105, .07, -.215, -.02, -.98, -.08], [.6, -.105, .062, -.2, -.05, -.98, -.02], [.74, -.045, .015, -.02, .05, -.35, -.1], [1, 0, 0, 0, 0, 0, 0]], [[0, 0, 0, 0, 0, 0, 0], [.3, .07, .05, -.05, .15, -.3, -.3], [.46, -.05, -.03, .09, -.2, .2, .3], [.7, -.02, -.01, .04, -.1, .1, .1], [1, 0, 0, 0, 0, 0, 0]]],
  sortir: [[[0, .1, -.24, .1, -.9, .9, 1.3], [.3, -.012, -.01, .015, .25, .55, .95], [.46, -.018, .012, .012, .3, .4, .85], [.6, .012, .022, -.028, -.12, -.24, -.5], [.76, .004, .006, -.01, .03, -.05, -.1], [1, 0, 0, 0, 0, 0, 0]], [[0, -.1, -.24, .1, -.5, .3, .3], [.35, -.05, -.1, .05, -.2, .2, .2], [.6, .035, .02, .01, .1, -.2, -.25], [1, 0, 0, 0, 0, 0, 0]]],
  inspecter: [[[0, 0, 0, 0, 0, 0, 0], [.13, -.075, .07, .01, .1, .32, .22], [.34, -.07, .076, .005, .16, .2, .34], [.47, -.05, .075, -.01, .85, -.3, -.62], [.62, -.045, .08, -.015, .95, -.42, -.55], [.74, -.05, .06, .03, .1, .45, .75], [.86, -.03, .05, 0, -.05, -.1, -.3], [1, 0, 0, 0, 0, 0, 0]], [[0, 0, 0, 0, 0, 0, 0], [.2, -.03, -.05, .03, -.1, 0, .1], [.85, -.03, -.05, .03, -.1, 0, .1], [1, 0, 0, 0, 0, 0, 0]]],
};
const CQ = eul(...CK_D0R()).invert().multiply(eul(.30, .62, -.10)); // orientation de repos du couteau, puis tout ce que fait la main
function CK_D0R() { return [.1, -.38, -.18]; }
const R90 = Q().setFromAxisAngle(V(0, 0, 1), Math.PI / 2), R90i = R90.clone().invert();
const PMAIN = { main_ouverte: 'ouverte', main_poing: 'poing', main_doigt: 'doigt', main_cadre: 'cadre', main_prise: 'soutien' };
export const GESTES = { // position, rotation, pose ; droite puis gauche (repère caméra)
  avant: [[.24, -.16, -.5], [.5, .5, .2], 'main_ouverte', [-.2, -.09, -.52], [1.0, -.25, -.15], 'main_ouverte'], paume: [[.3, -.32, -.42], [.5, .5, 0], 'main_poing', [-.1, -.07, -.54], [1.15, -.15, -.1], 'main_ouverte'], poignet: [[.075, -.115, -.47], [.55, .95, .5], 'main_doigt', [-.10, -.17, -.52], [.5, -.75, .2], 'main_poing'], cadre: [[.135, -.02, -.5], [.5, .55, -.1], 'main_cadre', [-.135, -.13, -.5], [.35, -.55, 2.9], 'main_cadre'], bras: [[.12, -.24, -.4], [.4, .8, .6], 'main_prise', [-.06, -.12, -.62], [.13, -.16, 0], 'main_poing'], jet: [[.2, .02, -.5], [.5, .3, 0], 'main_ouverte', [-.3, -.3, -.4], [.6, -.5, 0], 'main_poing'], sol: [[.2, -.2, -.5], [.75, .35, .9], 'main_ouverte', [-.2, -.2, -.5], [.75, -.35, -.9], 'main_ouverte'], pointe: [[.13, -.13, -.58], [.32, .22, 0], 'main_doigt', [-.32, -.4, -.36], [.6, -.5, 0], 'main_poing'] };
export class Vue {
  static async creer(noms, fab) {
    const v = new Vue(), [R, L, pr, ...ar] = await Promise.all([BrasV2.creer(false), BrasV2.creer(true), prises(), ...noms.map(n => armeV2(n))]);
    v.R = R; v.L = L; v.pr = pr; v.armes = ar; v.g = new THREE.Group(); v.W = new THREE.Group(); v.g.add(v.W, R.root, L.root);
    ar.forEach((a, i) => { a.visible = !i; a.traverse(o => { if (o.isMesh) { o.castShadow = false; o.frustumCulled = false; } }); v.W.add(a); });
    v.cart = new THREE.Mesh(new THREE.CapsuleGeometry(.0095, .035, 4, 14).rotateX(Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0xff6f9f, metalness: .2, roughness: .35 })); v.cart.visible = false; v.g.add(v.cart);
    v.obj = {}; for (const [k, s] of [['fleur', .36], ['pierre', .3], ['triangle', .5]]) { const o = v.obj[k] = fab(k); o.scale.setScalar(s); o.visible = false; v.g.add(o); }
    v.plumes = Array.from({ length: 5 }, (_, i) => { const p = fab('plume'); p.scale.setScalar(.62); p.position.set(.055, 0, .04 + i * .05); p.rotation.set(-1.25, 0, -1.57); L.b.avant.add(p); p.position.z -= L.LA; p.visible = false; return p; });
    Object.assign(v, { gw: 0, ru: 0, gl: 0, mu: 0, vi: 0, vc: 0, ai: 0, pret: false, nt: 0 });
    v.r = { x: new Ressort(120, 15), y: new Ressort(120, 15), rx: new Ressort(110, 13), ry: new Ressort(110, 13), rz: new Ressort(90, 12), rec: new Ressort(330, 24), recR: new Ressort(260, 19), recT: new Ressort(200, 14), chute: new Ressort(150, 15) };
    v.rD = Array.from({ length: 6 }, () => new Ressort(420, 34)); v.rG = Array.from({ length: 6 }, () => new Ressort(230, 25)); return v;
  }
  ent(q, w) { return { p: V(...q.p).applyMatrix4(w), q: Q().setFromRotationMatrix(w).multiply(new THREE.Quaternion(...q.q)) }; }
  maj(J, dt, t) {
    const me = J.moi, m = J.mv, sp = H(m.vx, m.vz), n = J.nomArme(J.slotP), arme = this.armes[J.slotP], U = arme.userData, pr = this.pr[U.id], pc = U.pieces, z = sm(J.zoom), K = 1 - Math.exp(-dt * 10), W = this.W, lisse = (k, v, r) => this[k] += (v - this[k]) * (1 - Math.exp(-dt * r));
    this.armes.forEach((a, i) => a.visible = i === J.slotP);
    // inertie : la souris et le déplacement tirent sur des ressorts
    const ch = (a, b) => Math.atan2(Math.sin(a - b), Math.cos(a - b)) * Math.min(3, .0167 / Math.max(dt, .001)) / .00138, dx = cl(-ch(J.yaw, this.yl ?? J.yaw), -40, 40) * .06, dy = cl(-ch(J.pitch, this.pl ?? J.pitch), -40, 40) * .06; this.yl = J.yaw; this.pl = J.pitch;
    const gl = m.glisse > 0, sol = m.sol && !gl, lat = m.vx * Math.cos(J.yaw) - m.vz * Math.sin(J.yaw), age = t - J.tirT, cadence = 60 / (ARMES[n].cadence || 60) / (me.h === 'Sirocco' && me.ua > 0 ? 1.25 : 1), tir = age + cadence, e = this.r; // tirT = prochain tir possible
    for (const [k, v] of J.vEv.splice(0)) { if (k === 'atterrit' && v > 3) e.chute.v -= Math.min(1.5, v * .085); if (k === 'saut') e.chute.v += .35; if (k === 'mur') e.rz.v += v * 1.2; }
    while (this.nt < J.nTirs) { this.nt++; const f = FORCE[n] || 1; e.rec.v += 1.05 * f * (1 - z * .45); e.recR.v += 1.5 * f * (1 - z * .62); e.recT.v += (Math.random() - .5) * 2.4 * f * (1 - z * .6); }
    lisse('ru', sol && sp > 5.6 && z < .1 && tir > .25 && !J.reT ? 1 : 0, 9); lisse('gl', +gl, 11); lisse('mu', m.fr || m.grimpe ? 1 : 0, 15); lisse('vi', sol ? sp : 0, 10); lisse('vc', sol ? cl((sp - 6.2) / 2.2, 0, 1) : 0, 8); lisse('ai', m.sol || m.fr || m.grimpe ? 0 : 1, 9);
    const B = J.bob, br = Math.min(1, this.vi / 6) * (1 - z * .82), c = this.ru, te = 1 - z * .8;
    const ox = e.x.maj(-lat * .0022 - dx * .01, dt), oy = e.y.maj(dy * .008 - (m.sol ? 0 : cl(m.vy, -6, 6) * .0024), dt), orx = e.rx.maj(-dy * .055, dt), ory = e.ry.maj(-dx * .06, dt), orz = e.rz.maj(-lat * .011 - dx * .05, dt), chu = e.chute.maj(0, dt), re = e.rec.maj(0, dt), rR = e.recR.maj(0, dt), rT = e.recT.maj(0, dt), resp = Math.sin(t * 1.35) * .0012 * te;
    // gestes de pouvoir
    const dg = me.dg > 0, gG = dg ? 'bras' : J.verr ? 'pointe' : J.mode0 ? (J.mode0 === 'gemme' ? 'pointe' : 'avant') : J.gest?.g, but = gG || J.ram || me.pr ? 1 : 0; this.gw += (but - this.gw) * Math.min(1, dt * (but ? 17 : 12)); const gw = J.gw = this.gw; if (gG) this.dg0 = gG;
    const mel = J.mT < 1 ? J.mT : null, ml = mel !== null ? pulse(mel) : 0, sort = J.sw > .5 ? sm((1 - J.sw) * 2) : 0, entre = J.sw > 0 && J.sw <= .5 ? 1 - J.sw * 2 : 1, insp = J.insp >= 0 ? J.insp : -1, k = J.reT ? cl(J.reT.t / J.reT.d, 0, 1) : 0, part = ARMES[n].parCartouche;
    const rec = k && n !== 'Couteaux' ? (part ? seg(k, 0, .2) * (1 - seg(k, .92, 1)) * .8 : seg(k, 0, .14) * (1 - seg(k, .84, 1))) : 0;
    if (k && !part) { if (k < .1 && !this.vide0) { this.vide0 = 1; this.vide = (J.am[n]?.c ?? 1) === 0; } } else if (!k) this.vide0 = 0;
    // verrou du sniper : la main droite manœuvre après le tir
    const bo = n === 'Sniper' && !J.reT && tir > .22 && tir < 1.18 ? (tir - .22) / .96 : 0, bw = bo ? seg(bo, 0, .2) * (1 - seg(bo, .8, 1)) : 0;
    const mi = U.reperes.mire || V(), h = 1 - z, P = V(), aD = [...CK.D0], aG = [...CK.G0], couteau = n === 'Couteaux', D0 = pr.D;
    if (!couteau) {
      const hip = HIP[n], q = HIP_ID[U.id] || [0, 0, 0], a = [mix(hip[0] + q[0], -mi.x, z), mix(hip[1] + q[1], -mi.y, z), mix(hip[2] + q[2], -VISE[n] - mi.z, z), HIPR[0] * h, HIPR[1] * h, HIPR[2] * h];
      plus(a, [-.028, -.03, .035, -.16, .62, .1], c); plus(a, [-.01, .012, 0, 0, .08, .34], this.gl * h);
      a[0] += Math.sin(B) * (.0075 + c * .016) * br + ox * te; a[1] += -Math.abs(Math.cos(B)) * (.0095 + c * .013) * br + .006 * br + oy * te + chu * .055 + resp + rR * .012 * te; a[2] += re * .62;
      a[3] += Math.cos(B * 2) * (.006 + c * .012) * br + orx * te + rR * .62 + chu * .16; a[4] += ory * te + rT * .1 + Math.sin(B) * c * .05; a[5] += Math.sin(B) * (.012 + c * .035) * br + orz * te + rT * .22;
      plus(a, [0, -.2, 0, -.55, 0, .3], this.mu); // les mains quittent la visée pour grimper
      if (rec) { plus(a, part ? [-.02, .02, 0, .1, .05, -.2] : [-.045, .05, -.02, .10, -.06, -.46], rec); if (!part) { const c1 = Math.exp(-(((k - .68) / .022) ** 2)), c2 = Math.exp(-(((k - .76) / .02) ** 2)); a[1] += c1 * .012 - c2 * .006; a[3] += c1 * .05 - c2 * .035; } }
      if (bw) { a[1] += bw * .012; a[5] -= bw * .10; }
      const tr = Math.max(1 - sm(entre), sort); plus(a, [0, -.26, .05, -.75, .35, 0], tr);
      if (insp >= 0) { const g = sm(insp / .16) * (1 - sm((insp - .84) / .16)), f = sm((insp - .42) / .16); plus(a, [mix(-.05, -.02, f), mix(.035, .02, f), -.05, .12 + Math.sin(insp * 9) * .02, mix(.55, -.35, f), mix(.85, -.75, f)], g); }
      if (mel !== null) plus(a, [.04, -.05, .05, 0, -.25, .3], ml);
      P.set(a[0], a[1] - gw * .5, a[2]); W.position.copy(P); W.rotation.set(a[3], a[4], a[5], 'YXZ');
    } else { // les deux mains vivent chacune leur vie
      const r1 = Math.sin(t * 1.3), r2 = Math.sin(t * 1.3 - .7), S = Math.sin(B), A = Math.abs(Math.cos(B)), g = Math.max(0, S), f = Math.max(0, -S), vy = cl(m.vy / 8, -1, 1);
      aD[1] += r1 * .0022; aD[5] += r1 * .012; aG[1] += r2 * .003; aG[3] += r2 * .015; for (const x of [aD, aG]) plus(x, [S * .006, -A * .01, 0, 0, 0, S * .02], br);
      plus(aD, [-.03 - g * .045, .004 + g * .042 - f * .05, .035 - S * .105, .3 + g * .42 - f * .2, .42 + g * .3, .35 - f * .25], this.vc); plus(aG, [.025 + f * .05, .01 + f * .05 - g * .055, .03 + S * .115, .3 + f * .5 - g * .2, -.22 - f * .3, -.42 + g * .25], this.vc);
      plus(aD, [-.03, .04, .02, .2, .15, .25], this.gl); plus(aG, [-.075, -.055, .055, -.35, .35, .5], this.gl);
      plus(aD, [.022, .012 - vy * .03, .015, -vy * .14, -.1, -.14], this.ai); plus(aG, [-.03, .026 - vy * .038, .01, -vy * .2, .14, .22], this.ai);
      if (this.mu > .01) { const o = m.fr ? -.6 : Math.sin(t * 11); vers(aD, [.125, -.075 + o * .085, -.36, .95, .1, -.1], this.mu); vers(aG, [-.12, -.07 - o * .095, -.37, 1.1, -.05, .1], this.mu); if (m.fr) { const u = m.fr.t / m.fr.s; for (const x of [aD, aG]) { x[1] += (.1 - u * .24) * this.mu; x[3] -= u * this.mu; } } }
      if (entre < 1) { plus(aD, cles(CK.sortir[0], entre)); plus(aG, cles(CK.sortir[1], entre)); }
      if (sort) { plus(aD, [.06, -.26, .1, -.7, .5, .5], sort); plus(aG, [-.06, -.26, .1, -.5, .2, .2], sort); }
      const cp = J.cp; let vif = entre < 1; if (cp) { const u = cp.t / cp.d, T = CK[cp.l ? 'lourd' : cp.sens > 0 ? 'aller' : 'retour']; vif ||= u < .55; plus(aD, cles(T[0], u)); plus(aG, cles(T[1], u)); }
      if (insp >= 0) { plus(aD, cles(CK.inspecter[0], insp)); plus(aG, cles(CK.inspecter[1], insp)); }
      plus(aD, [ox, oy + chu * .055, 0, orx * 1.1 + chu * .16, ory * 1.1, orz]); plus(aG, [ox * 1.25, oy * 1.25 + chu * .075, 0, orx * 1.3 + chu * .2, ory * 1.3, orz * 1.2]);
      if (this.slot0 !== J.slotP) { aD.forEach((v, i) => { this.rD[i].x = v; this.rD[i].v = 0; }); aG.forEach((v, i) => { this.rG[i].x = v; this.rG[i].v = 0; }); }
      for (const q of this.rD) { q.k = vif ? 1900 : 420; q.a = vif ? 74 : 34; }
      aD.forEach((v, i) => aD[i] = this.rD[i].maj(v, dt)); aG.forEach((v, i) => aG[i] = this.rG[i].maj(v, dt));
      W.quaternion.copy(eul(aD[3], aD[4], aD[5])).multiply(CQ);
      P.set(aD[0] + .015, aD[1] + .026 - gw * .5, aD[2] + .0).sub(V(...D0.p).applyQuaternion(W.quaternion)); W.position.copy(P);
    }
    this.slot0 = J.slotP;
    W.updateMatrix(); W.visible = gw < .72;
    // pièces mobiles
    const pos = (o, x = 0, y = 0, zz = 0) => o && o.position.set(o.userData.repos.x + x, o.userData.repos.y + y, o.userData.repos.z + zz);
    const D = this.ent(pr.D, W.matrix); let pD = pr.D.pose, pG = 'soutien', G = null;
    const pp = n === 'Pompe' ? Math.max(pulse((tir - .16) / .42)) * .075 : 0; pos(pc.pompe, 0, 0, pp);
    if (pr.G) { const q = pr.G.q, g0 = { p: [-pr.G.p[0], pr.G.p[1], pr.G.p[2] + pp], q: [q[0], -q[1], -q[2], q[3]] }; G = this.ent(g0, W.matrix); pG = pr.G.pose; }
    if (n === 'Pistolet') { const vide = (J.am[n]?.c ?? 1) === 0 && !k, lac = k && this.vide ? 1 - seg(k, .80, .86) : 0; pos(pc.culasse, 0, 0, .030 * Math.max(tir < .09 ? pulse(tir / .09) : 0, vide || lac ? Math.max(vide ? 1 : 0, lac) : 0)); }
    const melange = (a, b, w) => { a.p.lerp(b.p, w); a.q.slerp(b.q, w); };
    this.cart.visible = false; if (pc.chargeur) { pos(pc.chargeur); pc.chargeur.visible = true; }
    if (k && G) {
      const mg = U.reperes.prise_chargeur;
      if (!part && mg) { // sortir l'ancien, présenter le neuf, verrouiller, reprendre l'appui
        const a = seg(k, .06, .18), sort = seg(k, .20, .36), rentre = seg(k, .50, .68), tape = pulse((k - .70) / .10) * .012, fin = seg(k, .76, .95), bas = k < .43 ? sort : 1 - rentre, ox = -bas * .07, oy = -bas * .13 + tape, oz = bas * .05;
        pos(pc.chargeur, ox, oy, oz); pc.chargeur.visible = !(k > .37 && k < .49);
        const gp = { p: [mg.x + ox - .062, mg.y + oy - .052, mg.z + oz + .062], q: eul(.75, -.62, .55).toArray() }, cible = this.ent(gp, W.matrix); cible.q.multiply(R90i);
        if (n === 'Pistolet') cible.p.add(V(.01, -.02, -.005)); melange(G, cible, a * (1 - fin)); pG = a * (1 - fin) > .4 ? (k > .36 && k < .5 ? 'poing' : 'soutien') : pG;
        for (const [q, s] of [[.2, 'metal'], [.67, 'metal'], [.76, 'metal']]) if (this.kp < q && k >= q) son(s, null, .35, q > .5 ? 1.35 : 1.1);
      } else { // cartouche par cartouche
        const a = pulse(k), port = V(-.012, -.045, -.17).applyMatrix4(W.matrix), h0 = V(-.10, -.34, -.30), av = seg(k, .18, .62), re = seg(k, .72, 1); const p = h0.clone().lerp(port, av); melange(G, { p: p.clone().add(V(-.045, -.075, .055)), q: eul(.85, -.55, .5).multiply(R90i) }, seg(k, 0, .2) * (1 - re)); this.cart.visible = k > .16 && k < .70; this.cart.position.copy(p).add(V(0, 0, -.01)); this.cart.quaternion.copy(W.quaternion); pG = a > .3 ? 'soutien' : pG;
      }
    }
    this.kp = k;
    if (bo && U.reperes.verrou) { const lev = seg(bo, .2, .34) * (1 - seg(bo, .70, .80)), tire = seg(bo, .34, .50) * (1 - seg(bo, .54, .70)); pc.culasse.rotation.z = lev * .95; pos(pc.culasse, 0, 0, tire * .055); const v = U.reperes.verrou.clone().sub(pc.culasse.userData.repos).applyAxisAngle(V(0, 0, 1), lev * .95).add(pc.culasse.position); melange(D, this.ent({ p: [v.x + .055, v.y - .035, v.z + .085], q: eul(.35, .25, .9).toArray() }, W.matrix), bw); if (bw > .4) pD = 'soutien'; } else if (pc.culasse && n === 'Sniper') pc.culasse.rotation.z = 0;
    if (pr.tir && typeof pD === 'object') pD = { ...pD, index: tir < .11 ? pr.tir : z > .5 || age < .5 ? pr.tir.map((x, i) => x * .72 + pr.repos[i] * .28) : pr.repos };
    if (!G) { G = { p: V(aG[0] - .01, aG[1] + .01, aG[2] + .015), q: eul(aG[3], aG[4], aG[5]).multiply(R90i) }; pG = J.cp ? 'poing' : 'libre'; }
    // escalade : les deux mains prennent le mur à tour de rôle, comme dans la course au couteau
    if (this.mu > .02 && !couteau && !k) { const o = m.fr ? -.6 : Math.sin(t * 11), u = m.fr ? .1 - m.fr.t / m.fr.s * .24 : 0; melange(G, { p: V(-.14, -.12 - o * .095 + u, -.36), q: eul(1.1, -.05, .1).multiply(R90i) }, this.mu); melange(D, { p: V(.145, -.12 + o * .085 + u, -.36), q: eul(.95, .1, -.1).multiply(R90) }, this.mu); if (this.mu > .4) { pG = pD = 'ouverte'; W.visible = false; } }
    if (mel !== null && !couteau && gw < .3) { const w = Math.min(1, ml * 1.7), c = { p: V(-.05 + seg(mel, .2, .6) * .09, -.13, -.33 - seg(mel, .15, .5) * .28), q: eul(.12, -.12, .35).multiply(R90i) }; melange(G, c, w); if (w > .3) pG = 'poing'; }
    let cD = V(.27 + this.ru * .05, -.42, .12), cG = couteau ? V(aG[0] - .16, aG[1] - .30, aG[2] + .36) : V(-.20, -.44, .02); if (insp >= 0 && !couteau) cD.lerp(V(D.p.x + .12, D.p.y - .34, D.p.z + .26), pulse(insp)); if (couteau) cD.set(aD[0] + .12, aD[1] - .30, aD[2] + .36);
    for (const o of Object.values(this.obj)) o.visible = false;
    if (gw > .02) this.geste(J, me, t, dt, D, G, gw, gG, cD, cG, r => pD = r, r => pG = r);
    this.R.pose(typeof pD === 'string' ? PMAIN[pD] || pD : pD, 1 - Math.exp(-dt * 22)); this.L.pose(typeof pG === 'string' ? PMAIN[pG] || pG : pG, 1 - Math.exp(-dt * 20));
    this.R.placer(D.p, D.q, cD); this.L.placer(G.p, G.q, cG);
    const np = dg ? (J.dgP ?? me.dg) : 0; this.plumes.forEach((p, i) => p.visible = i < np && gw > .3);
    const koi = J.koi; if (koi) { koi.visible = me.ua > 0; if (me.ua > 0) { const w = t * 2.6; koi.position.set(P.x + Math.cos(w) * .17, P.y + .06 + Math.sin(w * 2) * .03, P.z - .22 + Math.sin(w) * .2); koi.rotation.set(0, -w + Math.PI, 0); } }
  }
  geste(J, me, t, dt, R, L, gw, gG, cD, cG, pD, pG) {
    const A = GESTES[this.dg0 || 'avant'] || GESTES.avant; let gR, gL;
    if (J.ram || (me.pr && !gG)) {
      const r = J.ram, k = r ? cl(r.t / r.d, 0, 1) : .5;
      if (me.pr && !r) { gR = [[.1, -.27 + Math.sin(t * 9) * .012, -.5], [.35, .3, .4], 'main_doigt']; gL = [[-.12, -.27, -.5], [.45, -.3, -.4], 'main_ouverte']; }
      else if (r.k === 'pierre') { const c = k > .62, sr = c ? .010 : 0; gR = [[.12 + (Math.random() - .5) * sr, -.40 + sm(k / .4) * .30 + (Math.random() - .5) * sr, -.46], [.75, .35, 2.4 - sm((k - .5) / .15) * 1.2], c ? 'main_poing' : 'main_prise']; gL = [[-.32, -.46, -.4], [.6, -.5, 0], 'main_poing']; const o = this.obj.pierre; o.visible = !c; o.position.set(gR[0][0] - .02, gR[0][1] + .055, gR[0][2] - .075); if (c && !r.ec) { r.ec = true; son('pierre'); } if (c && Math.random() < dt * 60) J.eclV(0x7ab8ff, gR[0]); }
      else { const mn = sm((k - .32) / .16), bo = sm((k - .5) / .2), je = sm((k - .82) / .14); gL = [[-.1 - je * .28, -.38 + sm(k / .3) * .26 - je * .2, -.44], [.7, -.35, -2.0], 'main_prise']; gR = [[.24 - mn * .28 + bo * .06, -.4 + mn * .28 + bo * .1 - je * .3, -.42 + bo * .24], [.55 + bo * .4, .4, .3], mn > .5 ? 'main_doigt' : 'main_ouverte']; const o = this.obj.fleur; o.visible = je < .85; o.position.set(gL[0][0] + .015, gL[0][1] + .06 - je * .3, gL[0][2] - .07); o.rotation.set(.7, k * 2, 0); if (bo > .9 && !r.ec) { r.ec = true; son('soin'); } }
    } else { gR = A.slice(0, 3); gL = A.slice(3); if (this.dg0 === 'jet' && J.gest) { const k = J.gest.t / J.gest.d; gR = [[.26 - k * .1, .06 - k * .1, -.3 - sm(k * 2.2) * .32], [.9 - k * .7, .3, 0], k < .3 ? 'main_prise' : 'main_ouverte']; const o = this.obj.triangle; o.visible = k < .3; o.position.set(gR[0][0], gR[0][1] + .04, gR[0][2] - .05); } }
    const B = J.bob, bs = V(Math.sin(B) * .006, -Math.abs(Math.cos(B)) * .008, 0), vit = 1 + Math.sin(t * 5) * .004;
    for (const [o, g, s, c, f] of [[R, gR, 1, cD, pD], [L, gL, -1, cG, pG]]) { const q = eul(...g[1]), p = V(...g[0]).multiplyScalar(vit).add(bs).add(V(0, 0, .085).applyQuaternion(q)); o.p.lerp(p, gw); c.lerp(p.clone().add(V(s * .06, -.12, .30).applyQuaternion(q)), gw * .85); q.multiply(s > 0 ? R90 : R90i); o.q.slerp(q, gw); if (gw > .35) f(g[2]); }
  }
  dispose() { this.g.removeFromParent(); }
}

import { BASE } from './base.js';
// Vue à la première personne v2 : arme, mains articulées, visée alignée sur la mire, recharges décomposées.
import * as THREE from 'three';
import { BrasV2, POSES } from './bras.js';
import { armeV2 } from './armes-v2.js';
import { ARMES } from '../sim/data.js';
import { son } from './son.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion(), H = Math.hypot, cl = (v, a, b) => Math.max(a, Math.min(b, v)), sm = x => { x = cl(x, 0, 1); return x * x * (3 - 2 * x); }, seg = (x, a, b) => sm((x - a) / (b - a)), pulse = x => Math.sin(Math.PI * cl(x, 0, 1)), eul = (x, y, z) => Q().setFromEuler(new THREE.Euler(x, y, z, 'YXZ'));
let P; const prises = () => P ||= fetch(BASE + 'assets/v2/prises.json').then(r => r.json());
// position de l'arme à la hanche, distance de l'œil à la mire en visée
const HIP = { Fusil: [.16, -.178, -.40], Pompe: [.165, -.175, -.40], Sniper: [.165, -.185, -.40], Pistolet: [.125, -.165, -.45], Couteaux: [.21, -.21, -.43] }, VISE = { Fusil: .27, Pompe: .30, Sniper: .10, Pistolet: .40, Couteaux: .4 };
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
    Object.assign(v, { sx: 0, sy: 0, ru: 0, vy: 0, ch: 0, roul: 0, gw: 0, pas: 0, vise: 0 }); return v;
  }
  ent(q, w) { return { p: V(...q.p).applyMatrix4(w), q: Q().setFromRotationMatrix(w).multiply(new THREE.Quaternion(...q.q)) }; }
  maj(J, dt, t) {
    const me = J.moi, m = J.mv, sp = H(m.vx, m.vz), n = J.nomArme(J.slotP), arme = this.armes[J.slotP], U = arme.userData, pr = this.pr[U.id], pc = U.pieces, z = sm(J.zoom), K = 1 - Math.exp(-dt * 10), W = this.W, lisse = (k, v, r) => this[k] += (v - this[k]) * (1 - Math.exp(-dt * r));
    this.armes.forEach((a, i) => a.visible = i === J.slotP);
    // balancement de la souris, élan, saut
    const dy = J.yaw - (this.yl ?? J.yaw), dp = J.pitch - (this.pl ?? J.pitch); this.yl = J.yaw; this.pl = J.pitch; this.sx = this.sx * Math.exp(-dt * 9) + cl(Math.atan2(Math.sin(dy), Math.cos(dy)), -.1, .1) * .5; this.sy = this.sy * Math.exp(-dt * 9) + cl(dp, -.1, .1) * .5;
    const lat = (m.vx * Math.cos(J.yaw) - m.vz * Math.sin(J.yaw)), age = t - J.tirT, gl = m.glisse > 0, cadence = 60 / (ARMES[n].cadence || 60) / (me.h === 'Sirocco' && me.ua > 0 ? 1.25 : 1); // tirT = prochain tir possible
    const tir = age + cadence, court = sp > 6.3 && m.sol && !gl && !J.reT && age > .2 && z < .1 && J.ent.a('avancer') ? 1 : 0;
    lisse('ru', court, 9); lisse('vy', m.sol ? 0 : cl(m.vy, -9, 7), 9); lisse('ch', J.att0 || 0, 22); lisse('roul', (gl ? .2 : 0) - cl(lat * .009, -.06, .06), 8);
    const B = J.bob, br = Math.min(1, sp / 7.5) * (m.sol && !gl ? 1 : .2) * (1 - z * .88), am = 1 + this.ru * .9;
    // gestes de pouvoir
    const dg = me.dg > 0, gG = dg ? 'bras' : J.verr ? 'pointe' : J.mode0 ? (J.mode0 === 'gemme' ? 'pointe' : 'avant') : J.gest?.g, but = gG || J.ram || me.pr ? 1 : 0; this.gw += (but - this.gw) * Math.min(1, dt * (but ? 17 : 12)); const gw = J.gw = this.gw; if (gG) this.dg0 = gG;
    const mel = J.mT < 1 ? J.mT : null, ml = mel !== null ? pulse(mel) : 0, sw = J.sw > 0 ? pulse(J.sw) : 0, kick = J.kick || 0, k = J.reT ? cl(J.reT.t / J.reT.d, 0, 1) : 0, part = ARMES[n].parCartouche;
    const rec = k && n !== 'Couteaux' ? (part ? seg(k, 0, .2) * (1 - seg(k, .92, 1)) * .8 : seg(k, 0, .14) * (1 - seg(k, .84, 1))) : 0;
    if (k && !part) { if (k < .1 && !this.vide0) { this.vide0 = 1; this.vide = (J.am[n]?.c ?? 1) === 0; } } else if (!k) this.vide0 = 0;
    // verrou du sniper : la main droite manœuvre après le tir
    const bo = n === 'Sniper' && !J.reT && tir > .22 && tir < 1.18 ? (tir - .22) / .96 : 0, bw = bo ? seg(bo, 0, .2) * (1 - seg(bo, .8, 1)) : 0;
    const hip = HIP[n], mi = U.reperes.mire || V(), h = 1 - z, P = V(hip[0] * h - mi.x * z, hip[1] * h - mi.y * z, hip[2] * h + (-VISE[n] - mi.z) * z);
    P.x += Math.sin(B) * .012 * br * am + this.sx * .24 * h - this.ru * .02; P.y += -Math.abs(Math.cos(B)) * .013 * br * am - this.sy * .22 * h - gw * .5 - sw * .24 - this.ru * .035 - this.ch * .16 * h - cl(this.vy, -9, 7) * .0035 * h + Math.sin(t * 1.35) * .0018 * h + rec * (part ? .02 : .045) + bw * .012; P.z += kick * .032 * (1 - z * .35) + (gl ? .03 : 0) + this.ru * .03 + rec * .03; P.x += rec * -.035;
    W.position.copy(P); W.rotation.set(kick * .055 * (1 - z * .75) - this.ru * .30 - sw * .55 + this.sy * .5 * h + this.vy * .006 * h + rec * .20 + Math.sin(B * 2) * .008 * br * am, this.ru * .62 + this.sx * .8 * h + .05 * h + rec * .18, -rec * .42 + this.roul * h + this.sx * .9 * h - .03 * h + bw * -.10, 'YXZ');
    if (n === 'Couteaux') { const e = mel === null ? 0 : seg(mel, 0, .28), f = mel === null ? 0 : seg(mel, .28, .62), g = mel === null ? 0 : seg(mel, .62, 1), a = e * (1 - g), c = f * (1 - g); W.rotation.x += .34 + a * .5 - c * 1.05; W.rotation.y += .42 - a * .55 + c * 1.5; W.rotation.z += -.25 - a * .7 + c * 1.1; W.position.x += a * .05 - c * .34; W.position.y += a * .10 - c * .06; W.position.z -= c * .16; }
    else if (mel !== null) { W.position.z += ml * .05; W.position.x += ml * .04; W.position.y -= ml * .05; W.rotation.y -= ml * .25; W.rotation.z += ml * .3; }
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
        const a = seg(k, .06, .18), sort = seg(k, .20, .36), rentre = seg(k, .50, .68), tape = pulse((k - .70) / .10) * .012, fin = seg(k, .76, .95), bas = k < .43 ? sort : 1 - rentre, ox = -bas * .07, oy = -bas * .30 + tape, oz = bas * .09;
        pos(pc.chargeur, ox, oy, oz); pc.chargeur.visible = !(k > .37 && k < .49);
        const gp = { p: [mg.x + ox - .062, mg.y + oy - .052, mg.z + oz + .062], q: eul(.75, -.62, .55).toArray() }, cible = this.ent(gp, W.matrix); cible.q.multiply(R90i);
        if (n === 'Pistolet') cible.p.add(V(.01, -.02, -.005)); melange(G, cible, a * (1 - fin)); pG = a * (1 - fin) > .4 ? (k > .36 && k < .5 ? 'poing' : 'soutien') : pG;
        for (const [q, s] of [[.2, 'metal'], [.67, 'metal']]) if (this.kp < q && k >= q) son(s, null, .35, q > .5 ? 1.35 : 1.1);
      } else { // cartouche par cartouche
        const a = pulse(k), port = V(-.012, -.055, -.115).applyMatrix4(W.matrix), h0 = V(-.10, -.34, -.30), av = seg(k, .18, .62), re = seg(k, .72, 1); const p = h0.clone().lerp(port, av); melange(G, { p: p.clone().add(V(-.045, -.075, .055)), q: eul(.85, -.55, .5).multiply(R90i) }, seg(k, 0, .2) * (1 - re)); this.cart.visible = k > .16 && k < .70; this.cart.position.copy(p).add(V(0, 0, -.01)); this.cart.quaternion.copy(W.quaternion); pG = a > .3 ? 'soutien' : pG;
      }
    }
    this.kp = k;
    if (bo && U.reperes.verrou) { const lev = seg(bo, .2, .34) * (1 - seg(bo, .70, .80)), tire = seg(bo, .34, .50) * (1 - seg(bo, .54, .70)); pc.culasse.rotation.z = lev * .95; pos(pc.culasse, 0, 0, tire * .055); const v = U.reperes.verrou.clone().sub(pc.culasse.userData.repos).applyAxisAngle(V(0, 0, 1), lev * .95).add(pc.culasse.position); melange(D, this.ent({ p: [v.x + .055, v.y - .035, v.z + .085], q: eul(.35, .25, .9).toArray() }, W.matrix), bw); if (bw > .4) pD = 'soutien'; } else if (pc.culasse && n === 'Sniper') pc.culasse.rotation.z = 0;
    if (pr.tir && typeof pD === 'object') pD = { ...pD, index: tir < .11 ? pr.tir : z > .5 || age < .5 ? pr.tir.map((x, i) => x * .72 + pr.repos[i] * .28) : pr.repos };
    if (!G) { G = { p: V(-.24 + Math.sin(B) * .01 * br, -.27 - Math.abs(Math.cos(B)) * .012 * br, -.40), q: eul(.55, -.35, .55).multiply(R90i) }; pG = 'poing'; if (mel !== null) G.p.y += ml * .05; }
    else if (this.ru > .02 && !k) { G.p.y -= this.ru * .01; }
    if (mel !== null && n !== 'Couteaux' && gw < .3) { const w = Math.min(1, ml * 1.7), c = { p: V(-.05 + seg(mel, .2, .6) * .09, -.13, -.33 - seg(mel, .15, .5) * .28), q: eul(.12, -.12, .35).multiply(R90i) }; melange(G, c, w); if (w > .3) pG = 'poing'; }
    let cD = V(.29, -.44, .02), cG = V(-.30, -.46, -.06 + (pr.G ? pr.G.p[2] * .28 : 0)); if (this.ru) { cD.x += this.ru * .05; }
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

// Vue à la première personne : le fusil a une masse, tout passe par des ressorts.
import * as T from 'three';
import { Bras, preparerMains, TENUES } from './mains.js';
import { fusil, couteau } from './arme.js';
class Ressort { constructor(k, a) { this.x = 0; this.v = 0; this.k = k; this.a = a; } maj(c, dt) { const n = Math.ceil(dt * 240); for (let i = 0; i < n; i++) { this.v += ((c - this.x) * this.k - this.v * this.a) * dt / n; this.x += this.v * dt / n; } return this.x; } }
const S = x => x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x), mix = (a, b, t) => a + (b - a) * t;
/** suite de poses [temps, x,y,z, rx,ry,rz] */
function piste(p, t) { if (t <= p[0][0]) return p[0].slice(1); for (let i = 1; i < p.length; i++) if (t < p[i][0]) { const u = S((t - p[i - 1][0]) / (p[i][0] - p[i - 1][0])); return p[i].slice(1).map((v, k) => mix(p[i - 1][k + 1], v, u)); } return p.at(-1).slice(1); }
const PRISE_D = { p: [.028, -.076, .112], r: [.30, .10, -1.42] }, PRISE_G = { p: [-.046, -.074, -.205], r: [.30, -.42, 2.62] }, PRISE_K = { p: [0, .020, .082], r: [0, 0, 0] }, PRISE_L = { p: [0, .004, .068], r: [0, 0, 0] };
export async function creerVue(env, nom = 'rivet') {
  await preparerMains();
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(52, 1, .01, 6); scene.environment = env; scene.environmentIntensity = 1.0;
  const soleil = new T.DirectionalLight(0xfff0dd, 1.5); soleil.position.set(-.5, 1, .35); scene.add(soleil, soleil.target); const cont = new T.DirectionalLight(0xffa15c, .5); cont.position.set(1, .2, -.4); scene.add(cont);
  soleil.castShadow = true; soleil.shadow.mapSize.set(1024, 1024); Object.assign(soleil.shadow.camera, { left: -.5, right: .5, top: .5, bottom: -.6, near: .1, far: 3 }); soleil.shadow.bias = -.0008; soleil.shadow.normalBias = .002;
  const corps = new T.Group(), arme = fusil(); corps.add(arme); scene.add(corps);
  const mains = { G: new T.Group() }, K = new T.Group(), Lm = new T.Group(), lame = couteau(), pivotLame = new T.Group(); corps.add(mains.G); scene.add(K, Lm); { const a = lame.userData.anneau; lame.position.copy(a).negate(); pivotLame.position.copy(a); pivotLame.add(lame); K.add(pivotLame); pivotLame.userData.p0 = pivotLame.position.clone(); }
  const bras = {}, met = (b, par, q) => { if (b.racine.parent !== par) { par.add(b.racine); b.racine.position.set(...q.p); b.racine.rotation.set(...q.r, 'YXZ'); } };
  function habiller(n) { for (const c of 'DG') { bras[c]?.liberer(); bras[c] = new Bras(c, n); } } habiller(nom);
  const EP = { D: new T.Vector3(.215, -.285, .10), G: new T.Vector3(-.215, -.285, .10) }, PO = { D: new T.Vector3(.75, -1, .15), G: new T.Vector3(-.75, -1, .15) };
  // éclair de bouche
  const feu = new T.Group(), tf = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); const g = x.createRadialGradient(64, 64, 0, 64, 64, 62); g.addColorStop(0, '#fffbe9'); g.addColorStop(.18, '#ffd58a'); g.addColorStop(.42, '#ff8a2a55'); g.addColorStop(1, '#ff600000'); x.fillStyle = g; x.beginPath(); for (let i = 0; i < 14; i++) { const a = i / 14 * 6.283, r = i % 2 ? 34 : 42 + (i * 37 % 20); x.lineTo(64 + Math.cos(a) * r, 64 + Math.sin(a) * r); } x.fill(); return new T.CanvasTexture(c); })();
  const mf = new T.MeshBasicMaterial({ map: tf, transparent: true, blending: T.AdditiveBlending, depthWrite: false, side: 2, color: new T.Color(3, 2.4, 1.8) }); for (let i = 0; i < 3; i++) { const p = new T.Mesh(new T.PlaneGeometry(.10, .10), mf); if (i) { p.scale.set(1.5, .7, 1); p.position.z = -.05; p.rotation.set(i === 1 ? Math.PI / 2 : 0, i === 2 ? Math.PI / 2 : 0, 0); } feu.add(p); } feu.position.copy(arme.userData.bouche); feu.position.z -= .02; arme.add(feu); feu.visible = false; const lf = new T.PointLight(0xffb060, 0, 1.6); lf.position.copy(feu.position); arme.add(lf);
  // réticule : placé loin devant, il reste sur la cible quel que soit le décalage de l'œil
  const cr = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); x.strokeStyle = x.fillStyle = '#ff3a1e'; x.lineWidth = 4; x.beginPath(); x.arc(64, 64, 46, 0, 7); x.stroke(); x.beginPath(); x.arc(64, 64, 4.5, 0, 7); x.fill(); for (const [a, b, d, e] of [[64, 8, 64, 24], [64, 104, 64, 120], [8, 64, 24, 64], [104, 64, 120, 64]]) { x.beginPath(); x.moveTo(a, b); x.lineTo(d, e); x.stroke(); } return new T.CanvasTexture(c); })();
  const ret = new T.Mesh(new T.PlaneGeometry(.0155, .0155), new T.MeshBasicMaterial({ map: cr, transparent: true, depthWrite: false, toneMapped: false, color: new T.Color(1.6, 1.6, 1.6) })); ret.position.set(0, arme.userData.yVisee, arme.userData.zVisee - .001); arme.add(ret);

  const r = { x: new Ressort(120, 15), y: new Ressort(120, 15), rx: new Ressort(110, 13), ry: new Ressort(110, 13), rz: new Ressort(90, 12), rec: new Ressort(330, 24), recR: new Ressort(260, 19), recT: new Ressort(200, 14), chute: new Ressort(150, 15) };
  const e = { vise: 0, course: 0, glisse: 0, mur: 0, pas: 0, t: 0, feu: 0, vit: 0, rech: -1, arme: 0, voulue: 0, sort: 0, entre: 1, coup: null, tc: 9, sens: 1, insp: -1, vc: 0 };
  const yV = arme.userData.yVisee; const chargeur = arme.userData.chargeur;
  // --- couteau : les deux mains vivent chacune leur vie
  const add = (P, Q, k = 1) => { for (let i = 0; i < 6; i++) P[i] += Q[i] * k; return P; }, vers = (P, Q, k) => { for (let i = 0; i < 6; i++) P[i] += (Q[i] - P[i]) * k; return P; };
  const dK = new Array(6).fill(0).map(() => new Ressort(420, 34)), dL = new Array(6).fill(0).map(() => new Ressort(230, 25)); let pose = false;
  function mainsCouteau(dt, j, o, u) {
    const co = u.c, m = u.m, vc = e.vc += (Math.min(1, Math.max(0, (j.vh - 6.2) / 2.2)) * (j.sol && !j.glisse ? 1 : 0) - e.vc) * (1 - Math.exp(-8 * dt));
    //          x     y      z     pitch  yaw   roulis
    const A = [.128, -.128, -.365, .34, .34, .62], B = [-.150, -.150, -.345, .30, -.30, -.18]; let tour = 0;
    // respiration, pas, inertie de la souris
    const s1 = Math.sin(e.t * 1.3), s2 = Math.sin(e.t * 1.3 - .7); A[1] += s1 * .0022; A[5] += s1 * .012; B[1] += s2 * .0030; B[3] += s2 * .015;
    const pas = Math.sin(u.p), dbl = Math.abs(Math.cos(u.p)); add(A, [pas * .006 * m, -dbl * .010 * m, 0, 0, 0, pas * .02 * m]); add(B, [pas * .006 * m, -dbl * .010 * m, 0, 0, 0, pas * .02 * m]);
    // sprint : les bras pompent, coudes ouverts, la lame reste basse et sur le côté
    const pomp = Math.sin(u.p), av = Math.max(0, pomp), ar = Math.max(0, -pomp);
    add(A, [-.030 + av * -.045, .004 + av * .042 - ar * .050, .035 - pomp * .105, .30 + av * .42 - ar * .20, .42 + av * .30, .35 - ar * .25], vc); add(B, [.025 + ar * .050, .010 + ar * .050 - av * .055, .030 + pomp * .115, .30 + ar * .50 - av * .20, -.22 - ar * .30, -.42 + av * .25], vc);
    // glissade : la gauche part vers le sol, la droite se protège
    const gl = e.glisse; add(A, [-.03, .040, .02, .20, .15, .25], gl); add(B, [-.075, -.055, .055, -.35, .35, .50], gl);
    // en l'air : les mains flottent et s'écartent
    const air = e.air = (e.air ?? 0) + ((j.sol || j.grimpette || j.enGrimpe ? 0 : 1) - (e.air ?? 0)) * (1 - Math.exp(-9 * dt)), vy = Math.max(-1, Math.min(1, j.v.y / 8)); add(A, [.022, .012 - vy * .030, .015, -vy * .14, -.10, -.14], air); add(B, [-.030, .026 - vy * .038, .010, -vy * .20, .14, .22], air);
    // escalade et rebord : une main après l'autre
    const M = u.M; if (M > .01) { const h = j.grimpette ? -.6 : Math.sin(e.t * 11); vers(A, [.125, -.075 + h * .085, -.36, .95, .10, -.10], M); vers(B, [-.120, -.070 - h * .095, -.37, 1.10, -.05, .10], M); if (j.grimpette) { const k = j.grimpette.t / j.grimpette.duree; A[1] += (.10 - k * .24) * M; B[1] += (.10 - k * .24) * M; A[3] -= k * 1.0 * M; B[3] -= k * 1.0 * M; } }
    // sortie du couteau : il monte du bas à droite, lame rentrée, puis s'ouvre d'un coup de poignet
    let vif = false; const n = e.entre;
    if (n < 1) { add(A, piste([[0, .08, -.26, .12, -.9, .5, .6], [.30, -.010, .015, .015, .30, .25, -.25], [.62, -.004, .022, .005, .22, .12, -.12], [.80, .004, -.008, 0, -.05, 0, .06], [1, 0, 0, 0, 0, 0, 0]], n)); tour = S((n - .22) / .46) * Math.PI * 2; add(B, piste([[0, -.10, -.24, .10, -.5, .3, .3], [.40, -.04, -.08, .05, -.2, .2, .2], [1, 0, 0, 0, 0, 0, 0]], n)); if (!e.clac && n > .60) { e.clac = true; o.clac?.(); } } else e.clac = false; if (n < .5) e.clac = false;
    if (u.parti) { add(A, [.06, -.26, .10, -.7, .5, .5], u.parti); add(B, [-.06, -.26, .10, -.5, .2, .2], u.parti); }
    // coups : l'épaule arme, la main fouette, le poignet finit le geste, puis tout revient en souplesse
    e.tors = 0; if (e.coup) { e.tc += dt; const t = e.tc / e.dc; vif = t < .5; if (t >= 1) e.coup = null; else if (e.coup === 'rapide') {
        if (e.sens > 0) { add(A, piste([[0, 0, 0, 0, 0, 0, 0], [.16, .085, .085, .075, .25, -.70, -.35], [.24, .020, .078, -.050, .10, -.10, -.10], [.32, -.130, .030, -.120, -.05, .70, .25], [.42, -.235, -.045, -.060, -.15, 1.25, .60], [.58, -.215, -.080, .000, -.15, 1.05, .55], [1, 0, 0, 0, 0, 0, 0]], t)); add(B, piste([[0, 0, 0, 0, 0, 0, 0], [.22, .030, .020, -.030, .1, -.1, .1], [.40, -.060, -.030, .080, -.25, .2, -.1], [1, 0, 0, 0, 0, 0, 0]], t)); e.tors = piste([[0, 0], [.16, .5], [.40, -1], [1, 0]], t)[0]; }
        else { add(A, piste([[0, -.08, 0, 0, 0, .4, .2], [.16, -.225, .070, .035, .10, 1.10, .20], [.25, -.140, .062, -.085, .10, .65, -.10], [.34, .030, .030, -.125, .15, -.10, -.75], [.44, .115, -.030, -.050, .10, -.55, -1.05], [.60, .090, -.055, .005, .05, -.40, -.70], [1, 0, 0, 0, 0, 0, 0]], t)); add(B, piste([[0, 0, 0, 0, 0, 0, 0], [.30, -.040, .020, .040, -.1, .15, -.1], [1, 0, 0, 0, 0, 0, 0]], t)); e.tors = piste([[0, 0], [.16, -.6], [.40, .9], [1, 0]], t)[0]; }
      } else { add(A, piste([[0, 0, 0, 0, 0, 0, 0], [.24, .045, .150, .120, .95, -.10, -.35], [.36, .050, .165, .130, 1.05, -.12, -.40], [.45, -.080, .010, -.190, -.45, .18, .10], [.52, -.095, -.055, -.150, -.80, .22, .20], [.66, -.070, -.060, -.060, -.45, .15, .15], [1, 0, 0, 0, 0, 0, 0]], t)); add(B, piste([[0, 0, 0, 0, 0, 0, 0], [.32, .055, .075, -.085, .35, -.2, .2], [.48, -.035, -.045, .085, -.3, .2, -.1], [1, 0, 0, 0, 0, 0, 0]], t)); e.tors = piste([[0, 0], [.34, .8], [.50, -1.2], [1, 0]], t)[0]; } }
    // inspection : on montre la lame, trois tours autour de l'index, puis retour en garde
    if (e.insp >= 0) { const t = e.insp; add(A, piste([[0, 0, 0, 0, 0, 0, 0], [.14, -.075, .055, .000, .10, .30, -.35], [.32, -.070, .060, -.005, .20, .75, -.10], [.44, -.055, .070, .000, .30, .10, -.55], [.74, -.050, .072, .000, .28, .05, -.50], [.86, -.020, .020, 0, .0, -.05, .10], [1, 0, 0, 0, 0, 0, 0]], t)); tour = S((t - .46) / .28) * Math.PI * 6; add(B, piste([[0, 0, 0, 0, 0, 0, 0], [.2, -.03, -.05, .03, -.1, 0, .1], [.85, -.03, -.05, .03, -.1, 0, .1], [1, 0, 0, 0, 0, 0, 0]], t)); if (t > .74 && !e.clac2) { e.clac2 = true; o.clac?.(); } } else e.clac2 = false;
    add(A, [u.sx, u.sy + u.ch * .055, 0, u.rx * 1.1 + u.ch * .16, u.ry * 1.1, u.rz], 1); add(B, [u.sx * 1.25, u.sy * 1.25 + u.ch * .075, 0, u.rx * 1.3 + u.ch * .2, u.ry * 1.3, u.rz * 1.2], 1);
    // les ressorts lient les poses entre elles ; ils se tendent pendant un coup pour rester secs
    if (!pose || (n < .02 && !u.parti)) { A.forEach((v, i) => { dK[i].x = v; dK[i].v = 0; }); B.forEach((v, i) => { dL[i].x = v; dL[i].v = 0; }); pose = true; } for (const r of dK) { r.k = vif || n < 1 ? 1900 : 420; r.a = vif || n < 1 ? 74 : 34; } A.forEach((v, i) => { A[i] = dK[i].maj(v, dt); }); B.forEach((v, i) => { B[i] = dL[i].maj(v, dt); });
    K.position.set(A[0], A[1], A[2]); K.rotation.set(A[3], A[4], A[5], 'YXZ'); Lm.position.set(B[0], B[1], B[2]); Lm.rotation.set(B[3], B[4], B[5], 'YXZ'); pivotLame.rotation.y = -tour; const tr = tour % (Math.PI * 2) > .05 && tour % (Math.PI * 2) < 6.2; bras.D.poser(tr ? 'pointe' : 'poing', 1 - Math.exp(-(tr ? 26 : 34) * dt)); bras.G.poser(u.M > .4 ? 'tendue' : vc > .5 ? 'serre' : air > .5 ? 'tendue' : 'ouverte', 1 - Math.exp(-9 * dt));
  }
  // gestes des capacités : [durée, mains prises, pistes]. La main gauche quitte le fusil ; à deux mains, l'arme descend.
  const GESTES = {
    lancer: { d: .62, G: [[0, -.16, -.26, -.30, .4, -.2, -.3], [.26, -.10, -.06, -.26, .95, -.10, -.2], [.44, -.06, -.02, -.50, .30, .0, -.1], [.66, -.07, -.05, -.48, .15, .0, -.1], [1, -.18, -.30, -.28, .2, -.2, -.3]], pG: [[0, 'poing'], [.34, 'tendue']] },
    paume: { d: .80, G: [[0, -.18, -.28, -.28, .2, -.2, -.2], [.26, -.10, -.05, -.42, 1.30, -.05, .0], [.70, -.09, -.04, -.45, 1.35, -.05, .0], [1, -.18, -.30, -.28, .2, -.2, -.2]], pG: [[0, 'ouverte'], [.15, 'tendue']] },
    sol: { d: .90, G: [[0, -.16, -.26, -.30, .3, -.2, -.2], [.30, -.09, -.10, -.42, .10, -.1, .1], [.55, -.07, -.21, -.46, -.55, .0, .1], [.75, -.07, -.21, -.46, -.55, .0, .1], [1, -.18, -.32, -.28, .1, -.2, -.2]], pG: [[0, 'ouverte'], [.3, 'tendue']] },
    ecraser: { d: .70, G: [[0, -.18, -.28, -.28, .2, -.2, -.2], [.22, -.08, -.04, -.46, .5, .0, -.5], [.45, -.09, -.06, -.38, .8, -.1, -1.2], [.70, -.09, -.06, -.38, .8, -.1, -1.2], [1, -.18, -.30, -.28, .2, -.2, -.2]], pG: [[0, 'tendue'], [.32, 'poing']] },
    poignet: { d: .95, deux: 1, G: [[0, -.20, -.32, -.26, .2, -.5, .0], [.28, -.035, -.115, -.36, .35, -1.05, .35], [.76, -.035, -.110, -.36, .35, -1.05, .35], [1, -.20, -.34, -.26, .2, -.5, .0]], D: [[0, .20, -.32, -.24, .2, .4, .2], [.30, .115, -.050, -.32, -.35, .95, .25], [.42, .062, -.082, -.345, -.42, 1.0, .25], [.52, .100, -.058, -.325, -.36, .95, .25], [.62, .062, -.082, -.345, -.42, 1.0, .25], [.76, .110, -.050, -.32, -.3, .9, .2], [1, .20, -.34, -.24, .2, .4, .2]], pG: [[0, 'serre'], [.2, 'poing']], pD: [[0, 'pointe']] },
    cadre: { d: 1.0, deux: 1, G: [[0, -.22, -.30, -.28, .3, -.3, .2], [.30, -.105, -.085, -.43, 1.25, -.05, .10], [.75, -.095, -.080, -.47, 1.25, -.05, .10], [1, -.20, -.32, -.28, .3, -.3, .2]], D: [[0, .22, -.24, -.28, .3, .3, .2], [.30, .105, .070, -.43, 1.25, 3.10, .05], [.75, .095, .065, -.47, 1.25, 3.10, .05], [1, .20, -.30, -.28, .3, .6, .2]], pG: [[0, 'cadre']], pD: [[0, 'cadre']] },
    plumes: { d: 5.5, deux: 1, tenu: 1, G: [[0, -.20, -.32, -.26, .2, -.3, .0], [.06, -.045, -.125, -.50, .06, .05, .15], [.95, -.045, -.125, -.50, .06, .05, .15], [1, -.20, -.34, -.26, .2, -.3, .0]], D: [[0, .20, -.32, -.22, .2, .4, .2], [.07, .055, -.165, -.27, .40, .85, -2.2], [.95, .055, -.165, -.27, .40, .85, -2.2], [1, .20, -.34, -.22, .2, .4, .2]], pG: [[0, 'serre'], [.05, 'poing']], pD: [[0, 'serre']] },
  };
  const eG = Array.from({ length: 6 }, () => new Ressort(620, 44)), eD = Array.from({ length: 6 }, () => new Ressort(620, 44)); let ge = null; const libG = new T.Group(), libD = new T.Group(); scene.add(libG, libD);
  function gestes(dt, tenu, o) {
    if (ge) { ge.t += dt / ge.g.d; if (ge.t >= 1) ge = null; }
    const g = ge?.g, t = ge?.t ?? 0, pris = (T_, liste) => { let n = liste[0][1]; for (const [u, x] of liste) if (t >= u) n = x; return n; };
    if (g?.deux) { const q = S(Math.min(1, t * g.d / .16)) * (1 - S((t - 1 + .16 / g.d) / (.16 / g.d))); corps.position.y -= q * .34; corps.rotation.x -= q * .8; K.position.y -= q * .34; Lm.position.y -= q * .34; e.occupe = q; } else e.occupe = 0;
    const suit = (gr, re, P, neuf) => { P.forEach((v, i) => { if (neuf) { re[i].x = v; re[i].v = 0; } P[i] = re[i].maj(v, dt); }); gr.position.set(P[0], P[1], P[2]); gr.rotation.set(P[3], P[4], P[5], 'YXZ'); };
    if (g) { const P = piste(g.G, t); P[1] += Math.sin(e.t * 2) * .003 + (g.tenu ? (e.reculP = (e.reculP ?? 0) * Math.exp(-11 * dt)) * .03 : 0); if (g.tenu) P[2] += (e.reculP ?? 0) * .07; suit(libG, eG, P, ge.neuf); met(bras.G, libG, { p: [0, 0, 0], r: [0, 0, 0] }); bras.G.poser(pris(t, g.pG), 1 - Math.exp(-22 * dt)); }
    else if (tenu) { met(bras.G, mains.G, PRISE_G); bras.G.poser(o.rech > .12 && o.rech < .66 ? 'chargeur' : o.rech > .7 && o.rech < .85 ? 'serre' : 'gardemain', 1 - Math.exp(-20 * dt)); } else met(bras.G, Lm, PRISE_L);
    if (g?.D) { const P = piste(g.D, t); suit(libD, eD, P, ge.neuf); met(bras.D, libD, { p: [0, 0, 0], r: [0, 0, 0] }); bras.D.poser(pris(t, g.pD), 1 - Math.exp(-22 * dt)); } else if (tenu) { met(bras.D, corps, PRISE_D); bras.D.poser(o.tire ? 'detente' : 'poignee', 1 - Math.exp(-30 * dt)); } else met(bras.D, K, PRISE_K);
    if (ge) ge.neuf = false; for (const c of 'DG') { bras[c].racine.visible = true; bras[c].maj(scene, EP[c], PO[c]); }
  }
  // les cinq plumes de Nacre, en éventail au bout du poing
  const eventail = new T.Group(); { const s = new T.Shape(); s.moveTo(0, -.10); s.bezierCurveTo(.012, -.05, .017, .05, 0, .12); s.bezierCurveTo(-.017, .05, -.012, -.05, 0, -.10); const gp = new T.ExtrudeGeometry(s, { depth: .001, bevelEnabled: true, bevelThickness: .0015, bevelSize: .0015, bevelSegments: 2 }); gp.rotateX(-Math.PI / 2); gp.translate(0, 0, -.10); const mp = new T.MeshStandardMaterial({ color: 0xe0a83c, metalness: .9, roughness: .28, emissive: 0xc07a10, emissiveIntensity: .55 }); for (let i = 0; i < 5; i++) { const f = new T.Mesh(gp, mp); f.rotation.set(.62, (2 - i) * .27, (2 - i) * -.18, 'YXZ'); eventail.add(f); } } eventail.visible = false; scene.add(eventail);
  return {
    eventail, nPlumes: 0,
    ambiance(en, nuit) { scene.environment = en; scene.environmentIntensity = nuit ? 1.5 : 1; soleil.color.set(nuit ? 0x9db4e6 : 0xfff0dd); soleil.intensity = nuit ? 1.1 : 1.5; cont.color.set(nuit ? 0xff9a55 : 0xffa15c); cont.intensity = nuit ? 1.0 : .5; },
    geste(n) { ge = { g: GESTES[n], n, t: 0, neuf: true }; e.insp = -1; }, finGeste() { if (ge?.g.tenu) ge.t = Math.max(ge.t, .95); }, get enGeste() { return ge?.n; }, get mainsPrises() { return !!ge?.g.deux; }, tirerPlume() { e.reculP = 1; },
    scene, cam, K, Lm, lame, bras, habiller, arme, e, corps,
    tirer() { r.rec.v += 1.05 * (1 - e.vise * .45); r.recR.v += 1.5 * (1 - e.vise * .62); r.recT.v += (Math.random() - .5) * 2.4 * (1 - e.vise * .6); e.feu = .045; feu.rotation.z = Math.random() * 6; feu.scale.setScalar(.75 + Math.random() * .6); },
    /** 0 : fusil, 1 : couteau */
    prendre(n) { if (n === e.voulue) return false; e.voulue = n; e.sort = 0; e.coup = null; e.insp = -1; return true; },
    get prete() { return e.arme === e.voulue && e.entre > .55; },
    frapper(l, duree) { e.coup = l ? 'lourd' : 'rapide'; e.tc = 0; e.dc = duree; e.sens *= -1; if (e.enchaine <= 0) e.sens = 1; e.enchaine = 1.1; e.insp = -1; },
    inspecter() { if (e.insp < 0 && !e.coup && e.entre >= 1) e.insp = 0; }, stopInspecter() { e.insp = -1; },
    atterrir(f) { r.chute.v -= Math.min(1.5, f * .085); }, sauter() { r.chute.v += .35; }, pousser(x) { r.rz.v += x; },
    maj(dt, j, o) {      // o : visée voulue, mouvement souris, recharge 0..1 ou -1
      e.t += dt; const L = (v, c, k) => v + (c - v) * (1 - Math.exp(-k * dt)); const surSol = j.sol && !j.glisse, vh = j.vh;
      e.vise = Math.max(0, Math.min(1, e.vise + (o.vise ? 1 : -1) * dt / .20)); const V = S(e.vise);
      e.course = L(e.course, surSol && vh > 5.6 && !o.vise && !o.tire && o.rech < 0 ? 1 : 0, 9); e.glisse = L(e.glisse, j.glisse ? 1 : 0, 11); e.mur = L(e.mur, j.grimpette || j.enGrimpe ? 1 : 0, 15); e.vit = L(e.vit, surSol ? vh : 0, 10);
      e.pas += dt * (surSol ? (.95 + vh * .115) : 0) * Math.PI * 2; const p = e.pas, m = Math.min(1, e.vit / 6) * (1 - V * .82), c = e.course;
      const loc = o.vLocale; const sx = r.x.maj(-loc.x * .0022 - o.dx * .010, dt), sy = r.y.maj(o.dy * .008 - Math.max(-6, Math.min(6, j.v.y)) * .0024 * (j.sol ? 0 : 1), dt), rx = r.rx.maj(-o.dy * .055, dt), ry = r.ry.maj(-o.dx * .060, dt), rz = r.rz.maj(-loc.x * .011 - o.dx * .05, dt), ch = r.chute.maj(0, dt), rec = r.rec.maj(0, dt), recR = r.recR.maj(0, dt), recT = r.recT.maj(0, dt);
      const F = 1 - V * .80; const resp = Math.sin(e.t * 1.35) * .0012 * F;
      // positions de base : hanche, œil, course, glissade
      let x = mix(.150, 0, V), y = mix(-.120, -yV, V), z = mix(-.275, -.215, V), a = mix(.030, 0, V), b = mix(.165, 0, V), g = mix(-.05, 0, V);
      x += c * -.028; y += c * -.030; z += c * .035; a += c * -.16; b += c * .62; g += c * .10;
      const gl = e.glisse * (1 - V); x += gl * -.01; y += gl * .012; g += gl * .34; b += gl * .08;
      x += Math.sin(p) * (.0075 + c * .016) * m + sx * F; y += -Math.abs(Math.cos(p)) * (.0095 + c * .013) * m + .006 * m + sy * F + ch * .055 + resp; g += Math.sin(p) * (.012 + c * .035) * m; a += Math.cos(p * 2) * (.006 + c * .012) * m; b += Math.sin(p) * c * .05;
      a += rx * F + recR * .62 + ch * .16; b += ry * F + recT * .10; g += rz * F + recT * .22; z += rec * .62; y += recR * .012 * F;
      const M = e.mur; y -= M * .20; a -= M * .55; g += M * .3;
      // recharge
      chargeur.position.set(0, 0, 0); chargeur.rotation.set(0, 0, 0); chargeur.visible = true; const G = mains.G; G.position.set(0, 0, 0); G.rotation.set(0, 0, 0);
      if (o.rech >= 0) { const t = o.rech, i = S(t / .10) * (1 - S((t - .86) / .14)); g += i * .42; a += i * .20; b += i * .10; y += i * .030; x -= i * .030; const cou = Math.exp(-(((t - .635) / .022) ** 2)), ver = Math.exp(-(((t - .80) / .02) ** 2)); y += cou * .012 - ver * .006; a += cou * .05 - ver * .035;
        const h = piste([[0, 0, 0, 0, 0, 0, 0], [.15, .010, -.135, .215, .25, .10, .15], [.22, .010, -.135, .215, .25, .10, .15], [.38, -.10, -.42, .34, .5, .2, .2], [.46, -.10, -.42, .34, .5, .2, .2], [.60, .010, -.162, .222, .25, .10, .15], [.64, .010, -.133, .215, .25, .10, .15], [.72, .0, -.10, .22, .2, .05, .1], [.79, .012, -.012, .262, .1, -.1, -.1], [.83, .012, -.012, .262, .1, -.1, -.1], [.96, 0, 0, 0, 0, 0, 0]], t); G.position.set(h[0], h[1], h[2]); G.rotation.set(h[3], h[4], h[5]);
        if (t > .20 && t < .64) { const q = t < .42 ? piste([[.20, 0, 0, 0, 0, 0, 0], [.27, 0, -.055, .006, 0, 0, 0], [.38, -.11, -.36, .13, .4, 0, .3]], t) : piste([[.44, -.11, -.36, .13, .4, 0, .3], [.58, 0, -.034, .004, .03, 0, 0], [.64, 0, 0, 0, 0, 0, 0]], t); chargeur.position.set(q[0], q[1], q[2]); chargeur.rotation.set(q[3], q[4], q[5]); } }
      if (e.arme !== e.voulue) { e.sort += dt / .15; if (e.sort >= 1) { e.arme = e.voulue; e.entre = 0; } } else e.entre = Math.min(1, e.entre + dt / (e.arme ? .52 : .40));
      e.enchaine = (e.enchaine ?? 0) - dt; const parti = e.arme !== e.voulue ? S(e.sort) : 0;
      if (e.insp >= 0) { e.insp += dt / (e.arme ? 3.0 : 2.6); if (e.insp >= 1 || o.tire || o.vise || o.rech >= 0) e.insp = -1; }
      const tenu = e.arme === 0; corps.visible = tenu; K.visible = Lm.visible = !tenu;
      if (tenu) { const en = 1 - S(e.entre), q = Math.max(en, parti); y -= q * .26; a -= q * .75; b += q * .35; z += q * .05;
        if (e.insp >= 0) { const t = e.insp, i = S(t / .16) * (1 - S((t - .84) / .16)), d = S((t - .42) / .16); x += i * mix(-.05, -.02, d); y += i * mix(.035, .02, d); z += i * -.05; g += i * mix(.85, -.75, d); b += i * mix(.55, -.35, d); a += i * .12 + i * Math.sin(t * 9) * .02; } }
      else mainsCouteau(dt, j, o, { p, m, c, sx, sy, rx, ry, rz, ch, resp, parti, M });
      corps.position.set(x, y, z); corps.rotation.set(a, b, g, 'YXZ'); gestes(dt, tenu, o); eventail.visible = this.nPlumes > 0 && ge?.n === 'plumes'; if (eventail.visible) { const k = S(ge.t / .06); e.reculP = Math.max(0, (e.reculP ?? 0) - dt * 6); eventail.position.set(-.045 + sx, -.085 - (1 - k) * .25 + sy, -.50 + e.reculP * .03); eventail.children.forEach((f, i) => { f.visible = i < this.nPlumes; }); }
      ret.visible = e.vise > .55; ret.material.opacity = S((e.vise - .55) / .4);
      e.feu -= dt; feu.visible = e.feu > 0; lf.intensity = feu.visible ? .35 : 0; const taille = V * .55; feu.children.forEach(o => o.material.opacity = 1 - taille);
    },
  };
}

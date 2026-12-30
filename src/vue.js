// Vue à la première personne : bras, armes et animations. Tout est en mètres, dans le repère de la caméra (x droite, y haut, -z devant).
import * as T from 'three';
import { animeCouteau, COUTEAUX } from './couteaux.js'; import { S as SON } from './son.js';
import { Bras, lireBin, matiere, geometrie, cadre, texture } from './bras.js';
const V = (x, y, z) => new T.Vector3(x, y, z), S = x => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a + (b - a) * k, cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
class Ressort { constructor(k, c) { this.k = k; this.c = c; this.x = this.v = 0; } maj(but, dt) { const n = Math.ceil(dt * 240); for (let i = 0; i < n; i++) { this.v += ((but - this.x) * this.k - this.v * this.c) * dt / n; this.x += this.v * dt / n; } return this.x; } }
/** images clés [t, ...valeurs], passage doux de l'une à l'autre */
const piste = (P, t) => { if (t <= P[0][0]) return P[0].slice(1); for (let i = 1; i < P.length; i++) if (t < P[i][0]) { const a = P[i - 1], b = P[i], k = S((t - a[0]) / (b[0] - a[0])); return a.slice(1).map((x, j) => mix(x, b[j + 1], k)); } return P.at(-1).slice(1); };
const cloche = (t, c, l) => Math.exp(-(((t - c) / l) ** 2));

const FICHES = [
  { nom: 'ar', prise: 'ar', hanche: [.092, -.138, -.225], rh: [.030, .060, -.03], vise: [.0002, -.0705, -.010], rail: -.0705, bouche: [0, 0, -.535], course: [[-.030, -.012, .02], [-.12, .78, .26]], kick: [1.15, 1.35, 2.2], sort: .15, entre: .42 },
  { nom: 'pistolet', prise: 'pi', hanche: [.075, -.205, -.370], rh: [.030, .070, -.03], vise: [0, -.1520, -.450], bouche: [0, .135, -.06], course: [[-.04, .0, .04], [-.25, .45, .16]], kick: [.95, 3.2, 2.2], sort: .11, entre: .30 },
  { nom: 'karambit', prise: 'ka', hanche: [.135, -.100, -.340], rh: [0, 0, 0], base: [[-.35, .25, -.9], [-.90, .30, -.05]], sort: .10, entre: .48 },
];
/** fusil REYN de la nouvelle direction artistique : modèle original (outils/blender/marina/fusil.py), mêmes réglages de jeu que l'AR */
const REYN = { ...FICHES[0], nom: 'reyn', prise: 're', hanche: [.118, -.142, -.245], rh: [.050, .125, -.040], bouche: [0, .012, -.545] };
/** autres armes de la nouvelle direction artistique : même prise que le fusil, réglages de jeu dans reglages.js */
const ARMES_DA = {
  fusil: REYN,
  pompe: { ...REYN, nom: 'pompe', hanche: [.112, -.128, -.215], vise: [0, -.0530, -.050], rail: null, bouche: [0, .018, -.575], kick: [2.7, 3.6, 3.4], sort: .17, entre: .50 },
  sniper: { ...REYN, nom: 'sniper', hanche: [.114, -.138, -.170], vise: [0, -.0705, -.075], rail: null, bouche: [0, .014, -.815], kick: [3.0, 3.4, 2.6], sort: .20, entre: .58 },
  pistolet: { ...FICHES[1], nom: 'pist', prise: 'pist', hanche: [.086, -.084, -.325], rh: [.035, .100, -.035], vise: [0, -.0270, -.330], rail: null, bouche: [0, .002, -.175], kick: [1.0, 3.2, 2.2] },
};
const BRAS_DA = Object.fromEntries('iris rivet nacre mue lumen prisme sirocco sonar sourdine trame'.split(' ').map(n => [n, n]));
export async function creerVue(env, da) {
  const LONGUES = ['fusil', 'pompe', 'sniper'], FICHES_ = da ? [...LONGUES.map(n => ARMES_DA[n]), ARMES_DA.pistolet, ...Object.values(COUTEAUX).map(c => ({ nom: c.f, prise: c.f, lame: true, hanche: [0, 0, 0], rh: [0, 0, 0], sort: .10, entre: .62 }))] : FICHES, sansRelief = async n => { const [map, r] = await Promise.all([texture(n + '_c.webp', true), texture(n + '_r.webp')]); return new T.MeshStandardMaterial({ map, roughnessMap: r, aoMap: null, metalness: 0, roughness: 1 }); }, peaux = {};
  const peauDe = n => peaux[n = BRAS_DA[n] ?? 'reyn'] ??= Promise.all([texture(`armes/bras_${n}_c.webp`, true), texture(`armes/bras_${n}_r.webp`)]);
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(56, 1, .01, 12); scene.environment = env; const soleil = new T.DirectionalLight(0xffe2c0, 2.4); soleil.position.set(-.7, 1.2, .5); scene.add(soleil, soleil.target);
  const [db, ma, ...fic] = await Promise.all([lireBin(da ? 'armes/bras_da.bin' : 'armes/bras.bin'), da ? Promise.all([peauDe('iris'), texture('armes/bras_da_n.webp')]).then(([[map, r], normalMap]) => new T.MeshStandardMaterial({ map, roughnessMap: r, normalMap, metalness: 0, roughness: 1 })) : matiere('armes/bras', { metal: false }), ...FICHES_.map(async f => { const d = await lireBin(`armes/${f.nom}.bin`), n = 1 + Math.max(...d.h.p.map(p => p.m)); return { d, m: await Promise.all(Array.from({ length: n }, (_, i) => da ? sansRelief(`armes/${f.nom}`) : matiere(`armes/${f.nom}${i}`))) }; })]);
  ma.normalScale.set(1.1, 1.1); const D = new Bras('D', db, ma), G = new Bras('G', db, ma), corps = new T.Group(); scene.add(corps, D.racine, G.racine); if (da) for (const B of [D, G]) for (const o of B.os.main.children) if (o.isMesh) o.visible = false;
  // --- armes
  const toutes = FICHES_.map((f, i) => {
    const g = new T.Group(), P = {}; fic[i].d.h.p.forEach((p, k) => { const geo = geometrie(fic[i].d.t, k); if (f.nom === 'ar' && k === 0) { const q = geo.attributes.position, c = new Float32Array(q.count * 3); for (let j = 0; j < q.count; j++) { const z = q.getZ(j), y = q.getY(j), v = z < -.216 && z > -.461 && y < .0185; c.set(v ? [1.75, 2.0, 1.15] : [1, 1, 1], j * 3); } geo.setAttribute('color', new T.BufferAttribute(c, 3)); } (P[p.g] ??= (() => { const x = new T.Group(); g.add(x); return x; })()).add(new T.Mesh(geo, fic[i].m[p.m])); }); if (f.nom === 'ar') { fic[i].m[0].vertexColors = true; fic[i].m[2].color.set(0x4a4744); } g.visible = false; corps.add(g); let base = null; if (f.base) { const z = V(...f.base[0]).normalize().negate(), y = V(...f.base[1]).negate(); y.addScaledVector(z, -y.dot(z)).normalize(); base = new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(y.clone().cross(z), y, z)); } return { ...f, g, P, base };
  });
  /** les trois emplacements : arme longue, pistolet, couteau */
  const armes = da ? [toutes[0], toutes[3], toutes[4]] : toutes, lamesDA = da ? animeCouteau(D, SON) : null, noms = da ? { fusil: toutes[0], pompe: toutes[1], sniper: toutes[2], ...Object.fromEntries(Object.keys(COUTEAUX).map((k, i) => [k, toutes[4 + i]])) } : {};
  for (const a of toutes) for (const [c, B] of [['D', D], ['G', G]]) { const q = db.h.prises[`${a.prise}_${c}`]; if (q) a[c] = { M: new T.Matrix4().set(...q.m.flat()), rot: Object.fromEntries(Object.entries(q.rot).map(([k, v]) => [k, new T.Quaternion(...v)])) }; }
  if (da) { const v = new T.Mesh(new T.PlaneGeometry(.040, .0325), new T.MeshBasicMaterial({ color: 0xc9d6ff, transparent: true, opacity: .13, depthWrite: false, side: 2 })); v.position.set(0, .0772, -.1115); v.renderOrder = 4; toutes[0].P.viseur.add(v); }
  // point rouge, éclair de tir
  const rond = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, '#fff'); g.addColorStop(.25, '#ff5a3a'); g.addColorStop(.45, '#ff200040'); g.addColorStop(1, '#ff000000'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new T.CanvasTexture(c); })();
  const point = new T.Mesh(new T.PlaneGeometry(1, 1), new T.MeshBasicMaterial({ map: rond, transparent: true, depthTest: false, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false })); point.renderOrder = 9; scene.add(point);
  const flamme = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); x.translate(64, 64); for (let i = 0; i < 9; i++) { x.rotate(.7 + (i * 7 % 5) * .11); const l = 34 + (i * 13 % 28), g = x.createLinearGradient(0, 0, l, 0); g.addColorStop(0, '#fff6d8'); g.addColorStop(.4, '#ffb347c0'); g.addColorStop(1, '#ff6a0000'); x.fillStyle = g; x.beginPath(); x.moveTo(0, -7); x.quadraticCurveTo(l * .5, -4, l, 0); x.quadraticCurveTo(l * .5, 4, 0, 7); x.fill(); } const g = x.createRadialGradient(0, 0, 0, 0, 0, 26); g.addColorStop(0, '#fffbe8'); g.addColorStop(1, '#ff9a2000'); x.fillStyle = g; x.beginPath(); x.arc(0, 0, 26, 0, 7); x.fill(); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; })();
  const feu = new T.Group(), mf = new T.MeshBasicMaterial({ map: flamme, transparent: true, blending: T.AdditiveBlending, depthWrite: false, side: 2, color: new T.Color(2.2, 1.9, 1.6) }); { const a = new T.Mesh(new T.PlaneGeometry(.20, .20), mf), b = new T.Mesh(new T.PlaneGeometry(.30, .12), mf); b.rotation.y = Math.PI / 2; b.position.z = -.09; const c = b.clone(); c.rotation.set(Math.PI / 2, 0, Math.PI / 2); feu.add(a, b, c); } feu.visible = false; corps.add(feu); const lf = new T.PointLight(0xffa04a, 0, 1.6); scene.add(lf);
  // plumes de Nacre
  const eventail = new T.Group(); { const s = new T.Shape(); s.moveTo(0, -.10); s.bezierCurveTo(.012, -.05, .017, .05, 0, .12); s.bezierCurveTo(-.017, .05, -.012, -.05, 0, -.10); const gp = new T.ExtrudeGeometry(s, { depth: .001, bevelEnabled: true, bevelThickness: .0015, bevelSize: .0015, bevelSegments: 2 }); gp.rotateX(-Math.PI / 2); gp.translate(0, 0, -.10); const mp = new T.MeshStandardMaterial({ color: 0xe0a83c, metalness: .9, roughness: .28, emissive: 0xc07a10, emissiveIntensity: .55 }); for (let i = 0; i < 5; i++) { const f = new T.Mesh(gp, mp); f.rotation.set(.62, (2 - i) * .27, (2 - i) * -.18, 'YXZ'); eventail.add(f); } } eventail.visible = false; scene.add(eventail);
  // --- poses de doigts
  const PO = { ouvert: { i: [2, 6, 4], m: [0, 5, 4], a: [3, 7, 5], o: [6, 9, 6], ouvre: 7, p: [22, 8, 4, 0, 0] }, relax: { i: [18, 28, 16], m: [26, 34, 18], a: [32, 40, 22], o: [36, 44, 24], ouvre: 2, p: [4, -14, -6, 14, 12] }, poing: { i: [78, 94, 56], m: [82, 96, 58], a: [84, 96, 58], o: [86, 94, 56], p: [-26, -46, -14, 42, 34] }, deux: { i: [4, 6, 4], m: [6, 8, 5], a: [80, 92, 54], o: [84, 92, 54], p: [-24, -48, -12, 44, 34] }, chargeur: { i: [34, 46, 26], m: [38, 50, 28], a: [42, 52, 30], o: [46, 54, 30], ouvre: 1, p: [2, -34, -4, 16, 12] }, cadre: { i: [0, 2, 2], m: [80, 94, 56], a: [82, 94, 56], o: [84, 92, 54], p: [40, 20, 6, -6, -4] }, pince: { i: [44, 40, 22], m: [40, 40, 22], a: [40, 44, 24], o: [44, 46, 24], p: [-6, -40, -8, 22, 18] } };
  const pose = { D: {}, G: {} }; for (const n in PO) { pose.D[n] = D.pose(PO[n]); pose.G[n] = G.pose(PO[n]); }
  const k6 = (p, dos, doigts) => cadre(dos, doigts, [0, 0, 0], p), decomp = M => { const a = V(), q = new T.Quaternion(), s = V(); M.decompose(a, q, s); return { p: a, q }; };
  // main gauche : prise du chargeur, dans le repère de chaque arme
  const mag = [decomp(cadre([-1, -.25, .15], [.18, .42, -1], [0, -.022, -.085], [-.018, -.150, -.163])), decomp(cadre([-.35, -1, .25], [.35, .30, -1], [0, -.024, -.080], [0, -.004, .112]))], arr = decomp(cadre([-1, -.15, .25], [.15, .45, -1], [0, -.022, -.095], [-.026, -.030, -.115])), glis = decomp(cadre([-.15, 1, .1], [.75, -.1, -1], [0, -.016, -.10], [0, .158, .085]));
  for (const a of toutes) for (const c of 'DG') if (a[c]) Object.assign(a[c], decomp(a[c].M)); if (da) lamesDA.choisir('karambit', toutes[4].D);
  const VERROU = decomp(cadre([.45, .88, .1], [-.55, -.25, -1], [-.020, -.030, -.118], [.046, .0135, .036])), PORT = decomp(cadre([-.55, -.80, .1], [.55, .35, -1], [.010, -.020, -.120], [-.004, -.050, -.120]));
  const GESTES = {   // images clés de la main gauche : [t, position, dos, doigts, pose]
    lancer: { d: .62, c: [[0, [-.22, -.34, -.25], [-.6, .7, .2], [.2, .5, -1], 'poing'], [.30, [-.20, -.02, -.24], [-.5, .4, .9], [0, 1, .15], 'poing'], [.52, [-.06, -.06, -.52], [-.1, .8, -.3], [.05, .2, -1], 'ouvert'], [.75, [-.07, -.12, -.48], [-.1, .8, -.3], [.05, .1, -1], 'relax'], [1, [-.22, -.36, -.25], [-.6, .7, .2], [.2, .3, -1], 'relax']] },
    paume: { d: .80, c: [[0, [-.22, -.36, -.22], [-.4, .5, .8], [0, .6, -1], 'relax'], [.28, [-.13, -.10, -.36], [-.1, .1, 1], [.05, 1, .15], 'ouvert'], [.42, [-.11, -.08, -.47], [-.1, .05, 1], [.05, 1, .12], 'ouvert'], [.74, [-.12, -.09, -.46], [-.1, .05, 1], [.05, 1, .12], 'ouvert'], [1, [-.22, -.38, -.22], [-.4, .5, .8], [0, .6, -1], 'relax']] },
    sol: { d: .85, c: [[0, [-.20, -.34, -.24], [-.3, 1, .1], [.1, .2, -1], 'relax'], [.32, [-.13, -.09, -.38], [0, 1, .2], [.1, .25, -1], 'ouvert'], [.52, [-.12, -.24, -.48], [0, 1, -.1], [.1, -.3, -1], 'ouvert'], [.76, [-.12, -.23, -.47], [0, 1, -.1], [.1, -.25, -1], 'ouvert'], [1, [-.20, -.38, -.24], [-.3, 1, .1], [.1, .2, -1], 'relax']] },
    ecraser: { d: .62, c: [[0, [-.20, -.36, -.24], [-.4, -.6, .4], [.2, .5, -1], 'ouvert'], [.34, [-.10, -.12, -.44], [-.2, -1, .3], [.15, .25, -1], 'ouvert'], [.50, [-.10, -.11, -.42], [-.2, -1, .3], [.15, .25, -1], 'poing'], [.76, [-.10, -.12, -.42], [-.2, -1, .3], [.15, .25, -1], 'poing'], [1, [-.20, -.38, -.24], [-.4, -.6, .4], [.2, .5, -1], 'relax']] },
    poignet: { d: .95, deux: true, c: [[0, [-.20, -.34, -.22], [-.6, .8, .3], [.6, .3, -1], 'deux'], [.26, [-.075, -.105, -.335], [-.15, .9, .45], [1, -.05, -.45], 'deux'], [.40, [-.060, -.118, -.335], [-.15, .9, .45], [1, -.08, -.45], 'deux'], [.74, [-.060, -.117, -.335], [-.15, .9, .45], [1, -.08, -.45], 'deux'], [1, [-.20, -.38, -.22], [-.6, .8, .3], [.6, .3, -1], 'relax']], D: [[0, [.20, -.36, -.22], [.4, .9, .1], [-.5, .3, -1], 'poing'], [.24, [.115, -.150, -.300], [.15, 1, .25], [-.75, .15, -1], 'poing'], [.76, [.115, -.150, -.300], [.15, 1, .25], [-.75, .15, -1], 'poing'], [1, [.20, -.38, -.22], [.4, .9, .1], [-.5, .3, -1], 'poing']] },
    cadre: { d: 1.0, deux: true, c: [[0, [-.20, -.34, -.24], [-.4, .3, 1], [0, 1, -.3], 'cadre'], [.26, [-.105, -.125, -.38], [-.1, 0, 1], [.05, 1, 0], 'cadre'], [.74, [-.125, -.120, -.44], [-.1, 0, 1], [.05, 1, 0], 'cadre'], [1, [-.20, -.38, -.24], [-.4, .3, 1], [0, 1, -.3], 'cadre']], D: [[0, [.24, -.30, -.24], [.2, .3, 1], [-.8, .3, -.3], 'cadre'], [.26, [.165, .045, -.38], [.05, .15, 1], [-1, .06, -.05], 'cadre'], [.74, [.180, .050, -.43], [.05, .15, 1], [-1, .06, -.05], 'cadre'], [1, [.24, -.38, -.24], [.2, .3, 1], [-.8, .3, -.3], 'relax']] },
    plumes: { d: 5.6, deux: true, tenu: true, c: [[0, [-.16, -.34, -.24], [-.1, 1, .2], [.1, .2, -1], 'poing'], [.05, [-.045, -.125, -.44], [-.12, 1, .1], [.06, .12, -1], 'pince'], [.95, [-.045, -.125, -.44], [-.12, 1, .1], [.06, .12, -1], 'pince'], [1, [-.16, -.38, -.24], [-.1, 1, .2], [.1, .2, -1], 'relax']], D: [[0, [.18, -.36, -.22], [.5, .2, .4], [-.7, .3, -1], 'relax'], [.05, [.105, -.205, -.265], [.45, -.75, .3], [-1, .25, -.55], 'chargeur'], [.95, [.105, -.205, -.265], [.45, -.75, .3], [-1, .25, -.55], 'chargeur'], [1, [.18, -.38, -.22], [.5, .2, .4], [-.7, .3, -1], 'relax']] },
  };
  for (const g of Object.values(GESTES)) for (const k of ['c', 'D']) if (g[k]) g[k] = g[k].map(([t, p, a, b, n]) => ({ t, ...decomp(k6(p, a, b)), n }));
  const lire = (L, t) => { let i = 1; while (i < L.length - 1 && t > L[i].t) i++; const a = L[i - 1], b = L[i], k = S((t - a.t) / (b.t - a.t)); return { p: a.p.clone().lerp(b.p, k), q: a.q.clone().slerp(b.q, k), n: k > .4 ? b.n : a.n }; };
  const e = { t: 0, vise: 0, course: 0, glisse: 0, mur: 0, vit: 0, pas: 0, arme: 0, voulue: 0, entre: 1, sort: 0, coup: null, tc: 0, dc: 1, sens: 1, enchaine: 0, insp: -1, meca: 0, dMeca: .2, lMeca: .6, tors: 0, feu: 0, recul: 0, reculP: 0, air: 0 }; let ge = null;
  const r = { x: new Ressort(150, 17), y: new Ressort(150, 17), rx: new Ressort(140, 15), ry: new Ressort(140, 15), rz: new Ressort(110, 13), chute: new Ressort(150, 15), rec: new Ressort(330, 24), recR: new Ressort(250, 21), recT: new Ressort(240, 18) };
  const Mw = new T.Matrix4(), M1 = new T.Matrix4(), q1 = new T.Quaternion(), p1 = V(), un = V(1, 1, 1), eu = new T.Euler(), libreG = decomp(k6([-.20, -.235, -.34], [-.35, 1, .1], [.25, .25, -1])), cache = { p: V(-.22, -.46, -.18), q: new T.Quaternion() };
  const etatG = { p: V(-.2, -.4, -.2), q: new T.Quaternion() }, COUDE = { D: V(.30, -.40, .08), G: V(-.32, -.42, -.02) }, EPA = { D: V(.24, -.20, .34), G: V(-.24, -.20, .30) };
  // rebords et murs : où vont les mains quand on s'accroche (repère caméra)
  const accroche = decomp(k6([-.17, -.07, -.40], [-.1, 1, .35], [.12, .55, -1]));
  return {
    eventail, nPlumes: 0, scene, cam, bras: { D, G }, armes, corps, e, FICHES,
    ambiance(en, nuit) { scene.environment = en; scene.environmentIntensity = nuit ? 1.5 : 1.0; soleil.color.set(nuit ? 0x9db4e6 : 0xffe0bd); soleil.intensity = nuit ? 1.1 : 2.4; }, habiller(n) { if (da) peauDe(n).then(([map, r]) => { ma.map = map; ma.roughnessMap = r; }); },
    /** la lumière du décor, ramenée dans le repère de la caméra */
    lumiere(cam3, dir, teinte, soleilla, dt) { const q = cam3.quaternion.clone().conjugate(); soleil.position.copy(dir).applyQuaternion(q); soleil.color.copy(teinte); e.lum = (e.lum ?? 1) + ((soleilla ? 1 : 0) - (e.lum ?? 1)) * (1 - Math.exp(-9 * dt)); soleil.intensity = 4.2 * e.lum; scene.environmentRotation.setFromQuaternion(q); scene.environmentIntensity = .95; },
    geste(n) { ge = { g: GESTES[n], n, t: 0 }; e.insp = -1; }, finGeste() { if (ge?.g.tenu) ge.t = Math.max(ge.t, .95); else if (ge) ge = null; }, /** équipement choisi : 'fusil', 'pompe', 'sniper', ou un couteau */
    equiper(n) { const a = noms[n]; if (!a) return; const k = a.lame ? 2 : 0; if (armes[k] === a) return; armes[k].g.visible = false; armes[k] = a; e.meca = 0; if (a.lame) lamesDA.choisir(n, a.D); if (e.arme === k) e.entre = 0; },
    modele(n) { return noms[n]; }, get lunette() { return armes[0] === noms.sniper && e.arme === 0 && e.vise > .82 && e.voulue === 0; }, get enGeste() { return ge?.n; }, get mainsPrises() { return !!ge?.g.deux; }, tirerPlume() { e.reculP = 1; },
    tirer(vide) { const k = armes[e.arme].kick ?? [1, 1, 1]; r.rec.v += k[0] * (1 - e.vise * .45); r.recR.v += k[1] * (1 - e.vise * .62); r.recT.v += (Math.random() - .5) * k[2] * (1 - e.vise * .6); e.feu = .045; e.recul = 1; e.vide = vide; feu.rotation.z = Math.random() * 6; feu.scale.setScalar(.75 + Math.random() * .6); },
    /** 0 : AR, 1 : pistolet, 2 : karambit */
    prendre(n) { if (n === e.voulue) return false; e.voulue = n; e.sort = 0; e.coup = null; e.insp = -1; return true; }, get prete() { return e.arme === e.voulue && e.entre > .6; },
    frapper(l, duree) { e.coup = l ? 'lourd' : 'rapide'; e.tc = 0; e.dc = duree; e.sens *= -1; if (e.enchaine <= 0) e.sens = 1; e.enchaine = 1.1; e.insp = -1; }, mecanique(d, l) { e.meca = 1; e.dMeca = d; e.lMeca = l; }, inspecter() { if (e.insp < 0 && !e.coup && e.entre >= 1) e.insp = 0; }, stopInspecter() { e.insp = -1; },
    atterrir(f) { r.chute.v -= Math.min(1.5, f * .085); }, sauter() { r.chute.v += .35; }, pousser(x) { r.rz.v += x; },
    /** o : visée voulue, tir, mouvement de souris, recharge 0..1 ou -1, vitesse locale */
    maj(dt, j, o) {
      e.t += dt; const L = (v, c, k) => v + (c - v) * (1 - Math.exp(-k * dt)), sol = j.sol && !j.glisse, vh = j.vh, A = armes[e.arme], cout = e.arme === 2;
      e.vise = cl(e.vise + (o.vise ? 1 : -1) * dt / (e.arme === 1 ? .15 : .22)); const Vz = cout ? 0 : S(e.vise);
      e.course = L(e.course, sol && vh > 5.4 && !o.vise && !o.tire && o.rech < 0 && !e.coup ? 1 : 0, 10); e.glisse = L(e.glisse, j.glisse ? 1 : 0, 11); e.mur = L(e.mur, j.grimpette || j.enGrimpe ? 1 : 0, 16); e.vit = L(e.vit, sol ? vh : 0, 10); e.air = L(e.air, j.sol ? 0 : 1, 8);
      e.pas += dt * (sol ? .95 + vh * .13 : 0) * Math.PI * 2; const p = e.pas, m = Math.min(1, e.vit / 6) * (1 - Vz * .86), c = e.course * (1 - Vz), F = 1 - Vz * .82, v = o.vLocale;
      const sx = r.x.maj(-v.x * .0020 - o.dx * .0085, dt), sy = r.y.maj(o.dy * .0070 - cl(j.v.y, -6, 6) * .0022 * (j.sol ? 0 : 1), dt), rx = r.rx.maj(-o.dy * .050, dt), ry = r.ry.maj(-o.dx * .055, dt), rz = r.rz.maj(-v.x * .010 - o.dx * .045, dt), ch = r.chute.maj(0, dt), rec = r.rec.maj(0, dt), recR = r.recR.maj(0, dt), recT = r.recT.maj(0, dt), resp = Math.sin(e.t * 1.5) * .0011 * F;
      const h = A.hanche, w = A.vise ?? h, rh = A.rh; let x = mix(h[0], w[0], Vz), y = mix(h[1], w[1], Vz), z = mix(h[2], w[2], Vz), a = rh[0] * (1 - Vz), b = rh[1] * (1 - Vz), g = rh[2] * (1 - Vz);
      if (A.course) { const [cp, cr] = A.course; x += c * cp[0]; y += c * cp[1]; z += c * cp[2]; a += c * cr[0]; b += c * cr[1]; g += c * cr[2]; }
      const gl = e.glisse * (1 - Vz); x -= gl * .012; y += gl * .012; g += gl * .30; b += gl * .08;
      x += Math.sin(p) * (.006 + c * .016) * m + sx * F; y += -Math.abs(Math.cos(p)) * (.0075 + c * .013) * m + .005 * m + sy * F + ch * .055 + resp + e.air * .006 * F; g += Math.sin(p) * (.010 + c * .035) * m; a += Math.cos(p * 2) * (.005 + c * .012) * m; b += Math.sin(p) * c * .05;
      a += rx * F + recR * mix(.55, .22, Vz) + ch * .16; b += ry * F + recT * .09; g += rz * F + recT * .20; z += rec * .60; y += recR * .010 * F; y -= e.mur * .22; a -= e.mur * .55; g += e.mur * .3;
      // changement d'arme
      if (e.arme !== e.voulue) { e.sort += dt / A.sort; if (e.sort >= 1) { e.arme = e.voulue; e.entre = 0; } } else e.entre = Math.min(1, e.entre + dt / A.entre);
      const parti = e.arme !== e.voulue ? S(e.sort) : 0, arrive = 1 - S(e.entre), q = Math.max(arrive, parti); e.enchaine -= dt;
      if (e.insp >= 0 && cout && da) { e.sInsp = e.insp === 0 ? 0 : e.sInsp + dt; e.insp = .5; if (o.tire || o.vise || e.coup) e.insp = -1; } else if (e.insp >= 0) { e.insp += dt / 2.8; if (e.insp >= 1 || o.tire || o.vise || o.rech >= 0) e.insp = -1; }
      for (const u of toutes) u.g.visible = u === A && !(this.lunette); let mG = null, dG = null, kG = 0, dD = A.D.rot, dDk = 0; const P = A.P; e.tors = L(e.tors, 0, 9);
      if (P.chargeur) { P.chargeur.position.set(0, 0, 0); P.chargeur.rotation.set(0, 0, 0); P.chargeur.visible = true; } e.recul = Math.max(0, e.recul - dt * (e.arme === 1 ? 11 : 16));
      if (P.culasse) { const k = e.vide && o.rech < 0 ? 1 : Math.sin(Math.min(1, e.recul) * Math.PI) ** .8; P.culasse.position.z = k * .030; P.marteau.position.y = 0; }
      if (e.meca > 0) { const av = e.meca; e.meca = Math.max(0, e.meca - dt / e.lMeca); void av; }
      if (!cout && (P.pompe || P.verrou)) {
        const t = e.meca > 0 ? 1 - e.meca : 0, k = S((t - e.dMeca) / .16) * (1 - S((t - e.dMeca - .22) / .18)); let kk = k; if (P.pompe && o.rech > .82) kk = Math.max(k, S((o.rech - .84) / .04) * (1 - S((o.rech - .90) / .05)));
        if (P.pompe) { P.pompe.position.z = kk * .078; a += kk * .055; y -= kk * .006; g += kk * .05; mG = { p: A.G.p.clone().add(V(0, 0, kk * .078)), q: A.G.q }; kG = kk > .001 ? 1 : 0; dG = A.G.rot; }
        else { const l = e.meca > 0 ? S((t - e.dMeca + .16) / .14) * (1 - S((t - e.dMeca - .42) / .16)) : 0; P.verrou.position.set(0, 0, k * .058); P.verrou.rotation.z = S(l * 1.6) * .75 * (l > 0 ? 1 : 0); dDk = l; a += l * .05; g -= l * .10; }
      }
      if (!cout) {
        y -= q * .30; a -= q * .85; b += q * .35; g += q * .15;
        if (e.insp >= 0) { const t = e.insp, i = S(t / .16) * (1 - S((t - .84) / .16)), d = S((t - .44) / .14); x += i * mix(-.06, -.03, d); y += i * mix(.055, .03, d); z -= i * .04; g += i * mix(.95, -.85, d); b += i * mix(.60, -.40, d); a += i * (.14 + Math.sin(t * 9) * .02); }
        if (o.rech >= 0 && P.pompe) {   // pompe : on glisse les cartouches une à une, puis un coup de pompe
          const t = o.rech, i = S(t / .10) * (1 - S((t - .80) / .10)); g -= i * .55; a += i * .30; b += i * .16; y += i * .075; x -= i * .03; const n = o.coups ?? 4, u = Math.min(.999, Math.max(0, (t - .10) / .68)) * n, f = u % 1, va = S(f / .45) * (1 - S((f - .62) / .38)); if (t > .06 && t < .82) { mG = { p: PORT.p.clone().add(V(-.03 * (1 - va), -.085 * (1 - va), .05 * (1 - va))), q: PORT.q }; kG = S((t - .06) / .06) * (1 - S((t - .78) / .05)); dG = pose.G.pince; y += Math.exp(-(((f - .52) / .06) ** 2)) * .008; } e.vide = false;
        } else if (o.rech >= 0) {          // recharge : la main va au chargeur, le sort, en remet un, puis réarme
          const t = o.rech, i = S(t / .10) * (1 - S((t - .88) / .12)), ar = e.arme === 0; g -= i * (ar ? .42 : .30); a += i * (ar ? .26 : .34); b += i * (ar ? .22 : .10); y += i * (ar ? .105 : .075); x -= i * (ar ? .045 : .035); z -= i * (ar ? .05 : .02); const choc = cloche(t, ar ? .60 : .58, .022), tire = cloche(t, .80, .03); y += choc * .014; a += choc * .06 - tire * .04; z += tire * .012;
          const H = mag[e.arme], bas = ar ? V(-.10, -.34, .10) : V(-.08, -.26, .06); let s = 0; if (t < .24) { mG = H; kG = S((t - .03) / .13); s = S((t - .17) / .07) * .25; } else if (t < .42) { mG = H; kG = 1; s = .25 + S((t - .24) / .12) * .75; } else if (t < .62) { mG = H; kG = 1; s = 1 - S((t - .42) / .175); } else { mG = ar ? arr : glis; kG = S((t - .62) / .10) * (1 - S((t - .86) / .13)); }
          dG = pose.G[t < .64 ? 'chargeur' : 'pince']; const dec = bas.clone().multiplyScalar(s); if (t < .62) { P.chargeur.position.copy(dec); P.chargeur.rotation.set(s * .5, 0, s * .4); if (s > .97) P.chargeur.visible = false; mG = { p: H.p.clone().add(dec), q: H.q }; } else { if (P.culasse) P.culasse.position.z = .030 * S((t - .70) / .05) * (1 - S((t - .80) / .02)); mG = { p: mG.p.clone().add(V(ar ? .012 : 0, 0, (ar ? 0 : .030) * S((t - .72) / .06) * (1 - S((t - .81) / .03)))), q: mG.q }; } e.vide = false;
        }
      } else {
        const TC = P.corps ?? { rotation: {} }; y -= q * .28; z += q * .10; a -= q * .5;
        if (e.entre < 1 && !parti) { const t = e.entre, tour = 1 - S((t - .15) / .60); TC.rotation.x = tour * Math.PI * 2; y -= Math.sin(t * Math.PI) * -.02; } else TC.rotation.x = 0;     // tour autour de l'index à la sortie
        const cx = Math.sin(p); x += c * (cx * .02 - .01); y += c * (Math.abs(cx) * -.02 - .01); z += c * cx * .07; a += c * (cx * .22 - .1);
        if (e.insp >= 0) { const t = e.insp, i = S(t / .14) * (1 - S((t - .86) / .14)); x += i * -.09; y += i * .06; z -= i * .03; g += i * .65; b += i * -.55; a += i * .1; TC.rotation.x = -(S((t - .22) / .22) + S((t - .52) / .24)) * Math.PI * 2; }
        if (e.coup) {
          e.tc += dt / e.dc; const t = e.tc, s = e.sens;
          if (e.coup === 'rapide') { const k = piste(s > 0 ? [[0, 0, 0, 0, 0, 0, 0], [.16, .07, .05, .05, .15, -.45, -.35], [.36, -.20, -.035, -.17, -.15, .95, .55], [.52, -.27, -.07, -.10, -.2, 1.25, .75], [1, 0, 0, 0, 0, 0, 0]] : [[0, 0, 0, 0, 0, 0, 0], [.16, -.20, .02, .02, .1, 1.15, .75], [.36, -.05, .03, -.19, -.05, -.10, -.35], [.52, .08, .00, -.10, 0, -.75, -.6], [1, 0, 0, 0, 0, 0, 0]], t); x += k[0]; y += k[1]; z += k[2]; a += k[3]; b += k[4]; g += k[5]; if (t > .14 && t < .5) e.tors = L(e.tors, s, 26); }
          else { const k = piste([[0, 0, 0, 0, 0, 0, 0], [.32, .02, .17, .10, .75, -.1, -.25], [.40, .02, .185, .11, .8, -.1, -.25], [.52, -.13, -.05, -.21, -.95, .35, .25], [.64, -.15, -.12, -.17, -1.15, .4, .3], [1, 0, 0, 0, 0, 0, 0]], t); x += k[0]; y += k[1]; z += k[2]; a += k[3]; b += k[4]; g += k[5]; if (t > .4 && t < .62) e.tors = L(e.tors, -1.5, 24); }
          if (t >= 1) e.coup = null;
        }
        const sw = Math.sin(p + Math.PI); mG = { p: libreG.p.clone().add(V(sx + c * (sw * -.02 + .02) + (e.coup ? -.03 : 0), sy + ch * .05 - q * .2 - e.mur * .3 + resp - Math.abs(sw) * c * .02, c * sw * .08)), q: libreG.q }; kG = 1; dG = pose.G.relax;
      }
      if (cout && da) { x = Math.sin(p) * (.006 + c * .020) * m + sx; y = -Math.abs(Math.cos(p)) * (.0075 + c * .014) * m + .005 * m + sy + ch * .055 + resp + e.air * .006 + gl * .012 - e.mur * .22 - q * .26; z = Math.sin(p) * c * .045 + q * .06; a = Math.cos(p * 2) * (.005 + c * .02) * m + rx + ch * .16 - q * .5 - e.mur * .5; b = ry; g = Math.sin(p) * (.012 + c * .05) * m + rz + gl * .22; }
      corps.position.set(x, y, z); corps.rotation.set(a, b, g, 'YXZ'); if (A.base) corps.quaternion.multiply(A.base); corps.updateMatrixWorld(true); Mw.compose(corps.position, corps.quaternion, un);
      // geste de capacité
      let gG = null, gD = null, enG = 0; if (ge) { ge.t += dt / ge.g.d; if (ge.t >= 1) ge = null; else { const t = ge.t; gG = lire(ge.g.c, t); if (ge.g.D) gD = lire(ge.g.D, t); const br = ge.g.tenu ? .04 : .16; enG = S(t / br) * (1 - S((t - 1 + br) / br)); if (gD) { corps.position.y -= enG * .5; corps.position.z += enG * .12; corps.updateMatrixWorld(true); Mw.compose(corps.position, corps.quaternion, un); } } }
      // main droite
      M1.multiplyMatrices(Mw, A.D.M); if (gD) { M1.decompose(p1, q1, un.clone()); p1.lerp(gD.p, enG); q1.slerp(gD.q, enG); M1.compose(p1, q1, un); dD = pose.D[gD.n]; }
      if (dDk > 0 && !gD) { M1.decompose(p1, q1, V()); p1.lerp(VERROU.p.clone().add(V(0, 0, P.verrou.position.z)).applyMatrix4(Mw), dDk); q1.slerp(corps.quaternion.clone().multiply(VERROU.q), dDk); M1.compose(p1, q1, un); if (dDk > .35) dD = pose.D.pince; }
      const ac = e.mur; if (ac > .01 && !gD) { M1.decompose(p1, q1, V()); p1.lerp(V(-accroche.p.x, accroche.p.y - (j.enGrimpe ? Math.max(0, Math.sin(e.t * 11)) * .12 : 0), accroche.p.z), S(ac * 1.2 - .2) * (cout ? 0 : 0)); M1.compose(p1, q1, un); }
      const bc = e.arme === 1 ? .16 + Vz * .26 : 0;
      if (cout && da && !gD) { if (lamesDA.maj(dt, { x, y, z, a, b, g, course: c, coup: e.coup, tc: e.tc, sens: e.sens, insp: e.insp >= 0 ? e.sInsp : -1, entre: e.arme !== e.voulue ? 1 : e.entre, coude: COUDE.D, epaule: EPA.D }, corps, P)) e.insp = -1; }
      else D.doigts(dD, 1 - Math.exp(-26 * dt)); if (!(cout && da) || gD) D.placer(M1, p1.copy(COUDE.D).add(V(0, -bc, bc * .5)), EPA.D);
      // main gauche : sur l'arme, au chargeur, libre, en geste ou au mur
      if (A.G) { M1.multiplyMatrices(Mw, A.G.M); M1.decompose(p1, q1, V()); if (mG && kG > 0) { const u = mG.p.clone().applyMatrix4(Mw), w2 = corps.quaternion.clone().multiply(mG.q); p1.lerp(u, kG); q1.slerp(w2, kG); if (kG < .5) dG = null; } dG ??= A.G.rot; } else { p1.copy(mG.p); q1.copy(mG.q); }
      if (e.arme !== e.voulue || e.entre < 1) { etatG.p.lerp(p1, 1 - Math.exp(-14 * dt)); etatG.q.slerp(q1, 1 - Math.exp(-14 * dt)); p1.copy(etatG.p); q1.copy(etatG.q); } else { etatG.p.copy(p1); etatG.q.copy(q1); }
      if (gG) { p1.lerp(gG.p, enG); q1.slerp(gG.q, enG); dG = enG > .3 ? pose.G[gG.n] : dG; } if (ac > .01 && !gG) { const mont = j.enGrimpe ? Math.sin(e.t * 11) * .07 : -.05 * ac; p1.lerp(V(accroche.p.x, accroche.p.y + mont, accroche.p.z), S(ac)); q1.slerp(accroche.q, S(ac)); if (ac > .4) dG = pose.G.ouvert; }
      M1.compose(p1, q1, un); G.doigts(dG, 1 - Math.exp(-22 * dt)); G.placer(M1, p1.copy(COUDE.G).add(V(0, -bc, bc * .5)), EPA.G);
      D.racine.visible = G.racine.visible = !this.lunette;
      // point rouge : il suit l'axe de l'arme, comme un vrai viseur
      point.visible = e.arme === 0 && A.rail != null && e.vise > .55 && o.rech < 0; if (point.visible) { p1.set(0, -A.rail, -8).applyMatrix4(Mw); point.position.copy(p1); point.scale.setScalar(.070); point.material.opacity = S((e.vise - .6) / .35); }
      e.feu -= dt; feu.visible = e.feu > 0 && !cout; if (feu.visible) { feu.position.set(...A.bouche); lf.position.set(...A.bouche).applyMatrix4(Mw); } lf.intensity = feu.visible ? .9 : 0; mf.opacity = 1 - Vz * .55;
      eventail.visible = this.nPlumes > 0 && ge?.n === 'plumes'; e.reculP = Math.max(0, e.reculP - dt * 6); if (eventail.visible) { eventail.position.copy(G.os.main.position).add(V(.01, .035, -.10 + e.reculP * .03)); eventail.children.forEach((f, i) => { f.visible = i < this.nPlumes; }); }
    },
  };
}

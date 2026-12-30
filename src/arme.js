// Fusil d'assaut, modelé pièce par pièce d'après 02_Vue_FPS/Armes/Fusil.png.
// Repère : canon vers -z, haut +y, axe du canon à x=0,y=0. Mètres.
import * as T from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { matiereArme } from './textures.js';
import { uvMonde } from './decor.js';
const K = .00061, OX = 950, OY = 337, P = (x, y) => [(x - OX) * K, (OY - y) * K];
let L;
const add = (m, g, usure = .9) => { g = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(g.attributes)) if (!['position', 'normal'].includes(k)) g.deleteAttribute(k); const n = g.attributes.normal, c = new Float32Array(n.count * 3); for (let i = 0; i < n.count; i++) { const a = Math.max(Math.abs(n.getX(i)), Math.abs(n.getY(i)), Math.abs(n.getZ(i))), v = a < .93 && usure ? 1 + usure : 1; c.fill(v, i * 3, i * 3 + 3); } g.setAttribute('color', new T.BufferAttribute(c, 3)); uvMonde(g); (L[m] ??= []).push(g); return g; };
/** profil vu de côté (pixels de la planche), épaisseur en mètres */
function profil(m, pts, ep, o = {}) {
  const b = o.b ?? .0016, s = new T.Shape(pts.map(p => new T.Vector2(...P(...p)))); for (const t of o.trous ?? []) s.holes.push(new T.Path(t.map(p => new T.Vector2(...P(...p)))));
  const g = new T.ExtrudeGeometry(s, { depth: ep - 2 * b, bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelOffset: -b, bevelSegments: o.seg ?? 2, curveSegments: 8 }); g.translate(0, 0, -(ep - 2 * b) / 2); g.rotateY(-Math.PI / 2); g.translate(o.x ?? 0, 0, 0); return add(m, g, o.usure ?? .8);
}
const bloc = (m, x, y, z, l, h, p, o = {}) => { const b = Math.min(o.b ?? .0009, l / 3, h / 3, p / 3), s = new T.Shape(); const w = l / 2, d = h / 2; s.moveTo(-w, -d); s.lineTo(w, -d); s.lineTo(w, d); s.lineTo(-w, d); const g = new T.ExtrudeGeometry(s, { depth: p - 2 * b, bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelOffset: -b, bevelSegments: 1 }); g.translate(0, 0, -(p - 2 * b) / 2); if (o.rx) g.rotateX(o.rx); if (o.rz) g.rotateZ(o.rz); g.translate(x, y, z); return add(m, g, o.usure ?? .8); };
const cyl = (m, y, z0, z1, r, r2 = r, n = 28, x = 0) => { const g = new T.CylinderGeometry(r, r2, z1 - z0, n); g.rotateX(Math.PI / 2); g.translate(x, y, (z0 + z1) / 2); return add(m, g, 0); };
const goupille = (m, x, y, z, r, l) => { const g = new T.CylinderGeometry(r, r, l, 16); g.rotateZ(Math.PI / 2); g.translate(x, y, z); return add(m, g, 0); };
const rail = (y, z0, z1, s = 1) => { bloc('metal', 0, y + .0018 * s, (z0 + z1) / 2, .0156, .0036, z1 - z0); for (let z = z0 + .005; z < z1 - .003; z += .01) bloc('metal', 0, y + .0055 * s, z, .0208, .0046, .0053, { b: .0008 }); };
let mats;
export function materiaux() { return mats ??= { metal: matiereArme(44, 45, 48, .75, .46), poly: matiereArme(33, 33, 35, 0, .62), olive: matiereArme(74, 76, 48, .15, .60), fonce: matiereArme(12, 12, 13, .5, .6), lame: matiereArme(104, 106, 110, .92, .34, .10), fil: matiereArme(190, 192, 196, 1, .2, .10) }; }

export function fusil() {
  L = {}; const z = x => (x - OX) * K, y = v => (OY - v) * K;
  // canon, cache-flamme
  cyl('metal', 0, z(190), z(720), .0082); cyl('metal', 0, z(255), z(300), .0165, .0165, 24); bloc('metal', 0, 0, z(282), .027, .034, .012);
  cyl('metal', 0, z(158), z(202), .0135, .0125); for (const x of [150, 160, 172, 184]) { const g = new T.TorusGeometry(.0131, .0016, 8, 28); g.translate(0, 0, z(x)); add('metal', g, 0); }
  cyl('metal', 0, z(64), z(76), .0142); cyl('metal', 0, z(136), z(150), .0142); for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3 + .52, g = new T.BoxGeometry(.0072, .0042, .040); g.translate(0, .0122, z(106)); g.rotateZ(a); add('metal', g, .5); } cyl('fonce', 0, z(66), z(140), .0072);
  // garde-main octogonal ajouré
  { const z0 = z(297), z1 = z(705), Lg = z1 - z0, R = .0262, l = 2 * R * Math.tan(Math.PI / 8);
    for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, s = new T.Shape(); s.moveTo(-l / 2, 0); s.lineTo(l / 2, 0); s.lineTo(l / 2, Lg); s.lineTo(-l / 2, Lg); if (i !== 0 && i !== 4) for (let k = 0; k < 4; k++) { const c = .036 + k * .0495, w = .0036, h = .0175, t = new T.Path(); t.moveTo(-w, c - h); t.lineTo(w, c - h); t.lineTo(w * 1.0, c + h); t.lineTo(-w, c + h); s.holes.push(t); }
      const g = new T.ExtrudeGeometry(s, { depth: .0022, bevelEnabled: true, bevelThickness: .0006, bevelSize: .0006, bevelOffset: -.0006, bevelSegments: 1 }); g.rotateX(Math.PI / 2); g.translate(0, R - .0004, z0); g.rotateZ(a); add('olive', g, .55); }
    cyl('fonce', 0, z0 + .002, z1, .0185); const g = new T.RingGeometry(.009, R * 1.03, 8, 1, Math.PI / 8); g.rotateY(Math.PI); g.translate(0, 0, z0 + .001); add('fonce', g, 0); cyl('metal', 0, z1 - .004, z1 + .012, .0258, .0258, 32); rail(R + .001, z(300), z(1062)); rail(-R - .001, z(312), z(630), -1);
    for (const x of [318, 668]) for (const s of [-1, 1]) goupille('metal', s * (R - .0002), y(x < 400 ? 338 : 345), z(x), .0034, .0018); }
  // carcasse haute et basse
  profil('metal', [[700, 302], [1045, 300], [1064, 318], [1064, 372], [1046, 388], [735, 392], [700, 384]], .0345, { b: .0042, seg: 3 });
  profil('metal', [[722, 384], [1056, 380], [1080, 392], [1078, 412], [1050, 420], [968, 424], [960, 414], [862, 414], [852, 460], [844, 470], [736, 440], [730, 400]], .0285, { b: .0026, seg: 2 });
  profil('metal', [[728, 430], [742, 380], [850, 380], [858, 402], [850, 474], [842, 478], [730, 448]], .0325, { b: .0030 }); profil('metal', [[798, 350], [832, 350], [834, 430], [800, 430]], .0368, { b: .0014 });
  profil('metal', [[856, 408], [972, 408], [964, 474], [950, 482], [872, 480], [856, 468]], .0118, { b: .0016, trous: [[[864, 420], [866, 464], [876, 471], [944, 472], [953, 466], [957, 420]]] });
  profil('metal', [[916, 414], [930, 414], [932, 440], [924, 462], [917, 463], [923, 440]], .0062, { b: .0012 });
  profil('poly', [[962, 412], [1040, 398], [1062, 392], [1060, 410], [1044, 428], [1048, 446], [1110, 562], [1104, 576], [1022, 602], [1010, 596], [1002, 560], [984, 520], [988, 508], [972, 480]], .0275, { b: .0078, seg: 4, usure: 0 });
  for (let i = 0; i < 9; i++) for (const s of [-1, 1]) bloc('poly', s * .0136, y(462 + i * 12), z(1016 + i * 5.2), .0012, .0030, .026, { rx: .0, usure: 0, b: .0004 });
  for (const [x, v, r] of [[728, 370, .0044], [1022, 372, .0042], [930, 403, .0026], [752, 404, .0024]]) goupille('metal', 0, y(v), z(x), r, .0372);
  for (const s of [-1, 1]) { profil('metal', [[946, 383], [1012, 380], [1014, 388], [990, 392], [968, 396], [948, 391]], .0030, { x: s * .0163, b: .0009 }); goupille('metal', s * .0165, y(387), z(976), .0062, .0040); }
  profil('metal', [[850, 345], [860, 339], [870, 345], [870, 362], [876, 380], [866, 387], [854, 387], [847, 376], [852, 362]], .0034, { x: -.0172, b: .0010 }); goupille('metal', .0166, y(394), z(812), .0066, .006); bloc('fonce', .0171, y(330), z(850), .0012, .0145, .058); bloc('metal', .0186, y(341), z(850), .0016, .0060, .056); profil('metal', [[900, 318], [936, 312], [940, 340], [912, 346]], .0062, { x: .0180, b: .0014 });
  goupille('metal', .0190, y(332), z(985), .0068, .014); bloc('metal', 0, y(306), z(1052), .044, .0058, .014); bloc('metal', -.021, y(306), z(1046), .010, .0085, .016);
  // tube et crosse
  cyl('metal', y(345), z(1060), z(1200), .0162); for (const [x, r, w] of [[1070, .0215, 10], [1088, .0192, 8], [1104, .0215, 9], [1118, .0190, 6], [1140, .0205, 24], [1164, .0190, 8], [1178, .0208, 8]]) cyl('metal', y(345), z(x), z(x + w), r, r, 24);
  profil('poly', [[1188, 300], [1424, 300], [1440, 308], [1438, 480], [1416, 512], [1378, 510], [1362, 492], [1340, 440], [1326, 418], [1250, 412], [1190, 388]], .0325, { b: .0052, seg: 3, usure: .25, trous: [[[1250, 356], [1326, 362], [1322, 382], [1262, 380]], [[1262, 393], [1330, 397], [1352, 420], [1372, 470], [1382, 478], [1386, 430], [1370, 404], [1330, 390], [1280, 388]]] });
  profil('poly', [[1424, 299], [1442, 303], [1442, 486], [1420, 514], [1410, 512], [1424, 480]], .0370, { b: .0035, usure: .2 }); for (let i = 0; i < 18; i++) bloc('poly', 0, y(312 + i * 10), z(1443), .031, .0028, .0024, { usure: 0 });
  // organes de visée
  bloc('metal', 0, y(272), z(334), .024, .0075, .034); bloc('metal', 0, y(266), z(328), .017, .0085, .017); goupille('metal', 0, y(270), z(318), .0038, .028); bloc('metal', 0, y(281), z(1018), .026, .0070, .048); bloc('metal', 0, y(275), z(1012), .020, .0055, .022); goupille('metal', 0, y(280), z(990), .0038, .032);
  // viseur holographique
  const yB = y(290); profil('metal', [[788, 288], [936, 288], [936, 262], [926, 250], [800, 250], [788, 262]], .0400, { b: .0028, seg: 2 });
  { const s = new T.Shape(), w = .0205, h = .0375, r = .007; s.moveTo(-w, 0); s.lineTo(w, 0); s.lineTo(w, h - r); s.quadraticCurveTo(w, h, w - r, h); s.lineTo(-w + r, h); s.quadraticCurveTo(-w, h, -w, h - r); const t = new T.Path(), a = w - .0036, u = h - .0036, c = .004; t.moveTo(-a, .0035); t.lineTo(a, .0035); t.lineTo(a, u - c); t.quadraticCurveTo(a, u, a - c, u); t.lineTo(-a + c, u); t.quadraticCurveTo(-a, u, -a, u - c); s.holes.push(t); const g = new T.ExtrudeGeometry(s, { depth: .024, bevelEnabled: true, bevelThickness: .0012, bevelSize: .0012, bevelOffset: -.0012, bevelSegments: 2 }); g.translate(0, y(254), z(848)); add('metal', g, .8); }
  for (const s of [-1, 1]) { profil('metal', [[800, 252], [846, 206], [900, 204], [932, 252]], .0024, { x: s * .0202, b: .0008 }); goupille('metal', s * .0208, y(269), z(873), .0092, .005); goupille('fonce', s * .0234, y(269), z(873), .0064, .0012); for (const x of [812, 918]) goupille('fonce', s * .0203, y(278), z(x), .0030, .0008); } void yB;
  const m = materiaux(), g = new T.Group(); for (const k in L) { const me = new T.Mesh(mergeGeometries(L[k]), m[k]); me.castShadow = me.receiveShadow = true; g.add(me); }
  // chargeur, séparé pour la recharge
  L = {}; const pts = []; for (let i = 0; i <= 8; i++) { const u = i / 8; pts.push([738 - 46 * u - 8 * Math.sin(u * 3.1), 428 + 212 * u]); } for (let i = 8; i >= 0; i--) { const u = i / 8; pts.push([848 - 44 * u - 8 * Math.sin(u * 3.1), 440 + 226 * u]); }
  profil('poly', pts, .0235, { b: .0030, seg: 3, usure: .2 }); for (const s of [-1, 1]) { for (let i = 0; i < 6; i++) { const u = .30 + i * .112; profil('poly', [[744 - 46 * u - 4, 430 + 212 * u], [842 - 44 * u - 6, 441 + 225 * u], [841 - 44 * u - 6, 451 + 225 * u], [743 - 46 * u - 4, 440 + 212 * u]], .0016, { x: s * .0119, b: .0005, usure: .2 }); } profil('poly', [[789, 486], [801, 488], [764, 646], [752, 643]], .0018, { x: s * .0120, b: .0005, usure: .2 }); }
  profil('poly', [[689, 634], [808, 662], [805, 673], [798, 676], [690, 650]], .0275, { b: .0018, usure: .2 }); for (const s of [-1, 1]) goupille('metal', s * .0035, y(428), z(790), .0045, .006);
  const ch = new T.Group(); for (const k in L) { const me = new T.Mesh(mergeGeometries(L[k]), m[k]); me.castShadow = true; ch.add(me); } g.add(ch); g.userData.chargeur = ch;
  // vitre et réticule
  const yV = y(254) + .0205, vit = new T.Mesh(new T.PlaneGeometry(.0335, .0305), new T.MeshStandardMaterial({ color: 0x9fc4c8, transparent: true, opacity: .10, roughness: .03, metalness: .9, side: 2, depthWrite: false })); vit.position.set(0, yV - .001, z(860)); g.add(vit); g.userData.yVisee = yV; g.userData.zVisee = z(860); g.userData.bouche = new T.Vector3(0, 0, z(60)); g.userData.ejection = new T.Vector3(.02, y(330), z(850));
  return g;
}

/** Karambit. Dans le repère de la main : manche le long de x, anneau côté index (-x), lame côté auriculaire (+x) qui se courbe vers l'avant (-z). */
export function couteau() {
  L = {}; const axe = x => [x, -5.2 * Math.max(0, x + .012) ** 2], N = 44, xa = .052, xb = .138;
  const cadre = x => { const d = .0005, [a, b] = axe(x - d), [c, e] = axe(x + d), l = Math.hypot(c - a, e - b); return [(c - a) / l, (e - b) / l]; };
  // lame : dos à l'extérieur de la courbe, tranchant à l'intérieur, avec contre-tranchant vers la pointe
  const coupe = u => { const x = xa + (xb - xa) * u, [cx, cz] = axe(x), [tx, tz] = cadre(x), l = .0250 * (1 - u ** 2.6) ** .75 + .0004, e = .0021 * (1 - .5 * u), dv = -.004 * u * (1 - u) * 4; const pt = (w, ep) => [cx - tz * w, ep, cz + tx * w]; return [[l * .5 + dv, e * (.9 - .7 * Math.max(0, u - .55) / .45)], [l * .34 + dv, e], [l * -.02 + dv, e], [l * -.40 + dv, e * .34], [l * -.5 + dv, 0]].map(([w, ep]) => [w, ep, pt]); };
  const bande = (mat, i0, i1) => { const p = []; for (let k = 0; k < N; k++) for (let i = i0; i < i1; i++) for (const s of [-1, 1]) { const q = (u, i) => { const [w, e, f] = coupe(u)[i]; return f(w, s * e); }, a = k / N, b = (k + 1) / N, A = q(a, i), B = q(b, i), C = q(b, i + 1), D = q(a, i + 1); p.push(...(s < 0 ? [A, B, C, A, C, D] : [A, C, B, A, D, C]).flat()); } const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.computeVertexNormals(); add(mat, g, 0); };
  bande('lame', 0, 3); bande('fil', 3, 4); { const p = []; for (let k = 0; k < N; k++) { const f = (u, s) => { const [w, e, g] = coupe(u)[0]; return g(w, s * e); }, a = k / N, b = (k + 1) / N; p.push(...[f(a, -1), f(a, 1), f(b, 1), f(a, -1), f(b, 1), f(b, -1)].flat()); } const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.computeVertexNormals(); add('lame', g, 0); }
  for (let i = 0; i < 4; i++) { const u = .06 + i * .05, [w, e, f] = coupe(u)[0], c = f(w, 0), g = new T.BoxGeometry(.0018, .0046, .0022); g.translate(c[0], c[1], c[2]); add('metal', g, .5); }
  // manche à creux pour les doigts, plaquettes vissées
  const forme = (m, ep, b, z, k, us) => { const h = [], v = []; for (let i = 0; i <= 46; i++) { const u = i / 46, x = -.048 + .104 * u, [cx, cz] = axe(x), [tx, tz] = cadre(x), l = (.0125 + .0016 * Math.cos((u * 3.6 + .1) * Math.PI * 2)) * k, r = (.0118 + .0012 * Math.sin(u * 3.1)) * k, f = Math.min(1, u * 9 + .45); h.push([cx + tz * l * f, cz - tx * l * f]); v.push([cx - tz * r * f, cz + tx * r * f]); } const s = new T.Shape([...h, ...v.reverse()].map(([a, c]) => new T.Vector2(a, -c))); const g = new T.ExtrudeGeometry(s, { depth: ep - 2 * b, bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelOffset: -b, bevelSegments: 3 }); g.rotateX(-Math.PI / 2); g.translate(0, z - (ep - 2 * b) / 2, 0); add(m, g, us); };
  for (const s of [-1, 1]) forme('poly', .0056, .0020, s * .0046, 1, 0); forme('metal', .0040, .0004, 0, 1.05, .4);
  for (const x of [-.036, .004, .044]) for (const s of [-1, 1]) { const [cx, cz] = axe(x), g = new T.CylinderGeometry(.0030, .0032, .0012, 18); g.translate(cx, s * .0076, cz); add('metal', g, 0); const h = new T.CylinderGeometry(.0013, .0013, .0004, 6); h.translate(cx, s * .0084, cz); add('fonce', h, 0); }
  { const g = new T.TorusGeometry(.0138, .0030, 14, 44); g.rotateX(Math.PI / 2); g.scale(1, .95, 1); g.translate(-.0600, 0, .0005); add('metal', g, 0); }
  const m = materiaux(), g = new T.Group(); for (const k in L) { const me = new T.Mesh(mergeGeometries(L[k]), m[k]); me.castShadow = me.receiveShadow = true; g.add(me); } g.userData.anneau = new T.Vector3(-.0600, 0, .0005); return g;
}

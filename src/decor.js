// Terrain d'entraînement, d'après la planche 03_Decors/Entrainement.png
import * as T from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const M = {}; let col = [];
const ajoute = (mat, g) => { g = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(k)) g.deleteAttribute(k); (M[mat] ??= []).push(g); return g; };
const solide = g => { const c = (g.index ? g.toNonIndexed() : g.clone()); for (const k of Object.keys(c.attributes)) if (k !== 'position') c.deleteAttribute(k); col.push(c); };

/** boîte aux arêtes cassées, UV en mètres */
function boite(mat, x, y, z, l, h, p, o = {}) {
  const b = Math.min(o.b ?? .025, l / 3, h / 3, p / 3);
  const s = new T.Shape(); const w = l / 2 - b, d = p / 2 - b; s.moveTo(-w, -d); s.lineTo(w, -d); s.lineTo(w, d); s.lineTo(-w, d); s.closePath();
  const g = new T.ExtrudeGeometry(s, { depth: h - 2 * b, bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelSegments: 1 });
  g.rotateX(-Math.PI / 2); g.translate(0, b, 0); if (o.rx) g.rotateX(o.rx); if (o.rz) g.rotateZ(o.rz); if (o.ry) g.rotateY(o.ry); g.translate(x, y, z); uvMonde(g); ajoute(mat, g);
  if (!o.fantome) { const c = new T.BoxGeometry(l, h, p); c.translate(0, h / 2, 0); if (o.rx) c.rotateX(o.rx); if (o.rz) c.rotateZ(o.rz); if (o.ry) c.rotateY(o.ry); c.translate(x, y, z); solide(c); }
}
export function uvMonde(g, e = 1) {
  const p = g.attributes.position, n = g.attributes.normal, uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) { const a = Math.abs(n.getX(i)), b = Math.abs(n.getY(i)), c = Math.abs(n.getZ(i)); let u, v;
    if (b >= a && b >= c) { u = p.getX(i); v = p.getZ(i); } else if (a > c) { u = p.getZ(i); v = p.getY(i); } else { u = p.getX(i); v = p.getY(i); }
    uv[i * 2] = u * e; uv[i * 2 + 1] = v * e; }
  g.setAttribute('uv', new T.BufferAttribute(uv, 2)); return g;
}
function tube(mat, pts, r = .035, dur = true) {
  for (let i = 0; i < pts.length - 1; i++) {
    const a = new T.Vector3(...pts[i]), b = new T.Vector3(...pts[i + 1]), d = b.clone().sub(a), L = d.length(), q = new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), d.normalize()), m = a.clone().add(b).multiplyScalar(.5);
    const g = new T.CylinderGeometry(r, r, L, 12, 1); g.applyQuaternion(q); g.translate(m.x, m.y, m.z); ajoute(mat, g);
    const s = new T.SphereGeometry(r * 1.02, 10, 8); s.translate(b.x, b.y, b.z); ajoute(mat, s);
    if (dur) { const c = new T.CylinderGeometry(r, r, L, 5, 1); c.applyQuaternion(q); c.translate(m.x, m.y, m.z); solide(c); }
  }
}
function platine(x, y, z) { const g = new T.CylinderGeometry(.09, .1, .02, 16); g.translate(x, y + .01, z); ajoute('acier', g); }
function plan(mat, x, y, z, l, p, ry = 0) { const g = new T.PlaneGeometry(l, p); g.rotateX(-Math.PI / 2); g.rotateY(ry); g.translate(x, y, z); ajoute(mat, uvMonde(g)); }
/** bande peinte plaquée sur une face verticale. n : normale (x ou z) */
function bande(x, y, z, l, h, face, inc = 0) { const s = new T.Shape(); s.moveTo(-l / 2, -h / 2); s.lineTo(l / 2, -h / 2); s.lineTo(l / 2 + inc, h / 2); s.lineTo(-l / 2 + inc, h / 2); const g = new T.ShapeGeometry(s); g.rotateY(face); g.translate(x + Math.sin(face) * .006, y, z + Math.cos(face) * .006); ajoute('orange', uvMonde(g)); }
function grille(x, y, z, l, h, ry) { const g = new T.PlaneGeometry(l, h); const u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * l * 9, u.getY(i) * h * 9); g.rotateY(ry); g.translate(x, y, z); ajoute('grillage', g); const c = g.clone(); solide(c); }

export function debut() { for (const k in M) delete M[k]; col = []; }
export function fin() { const visuels = {}; for (const k in M) visuels[k] = mergeGeometries(M[k].map(g => { if (!g.attributes.uv) uvMonde(g); if (!g.attributes.normal) g.computeVertexNormals(); return g; })); return { visuels, collision: mergeGeometries(col) }; }
export { boite, tube, platine, plan, grille, ajoute, solide };
export function construire() {
  debut();
  const X = 24, Z = 20, PI = Math.PI;
  { const g = new T.PlaneGeometry(X * 2, Z * 2); g.rotateX(-PI / 2); ajoute('sol', uvMonde(g)); solide(g); }
  // --- enceinte
  for (const s of [-1, 1]) {
    for (let i = 0; i < 12; i++) boite('beton', -22 + i * 4, 0, s * Z, 3.97, 1.55, .3);
    for (let i = 0; i < 10; i++) boite('beton', s * X, 0, -18 + i * 4, .3, 1.55, 3.97);
    bande(0, 1.3, s * (Z - .15), 2 * X, .16, s > 0 ? PI : 0); bande(s * (X - .15), 1.3, 0, 2 * Z, .16, s > 0 ? -PI / 2 : PI / 2);
    grille(0, 2.95, s * Z, 2 * X, 2.8, 0); grille(s * X, 2.95, 0, 2 * Z, 2.8, PI / 2);
    for (let i = 0; i <= 12; i++) tube('acier', [[-24 + i * 4, 1.4, s * Z], [-24 + i * 4, 4.4, s * Z]], .045, false);
    for (let i = 0; i <= 10; i++) tube('acier', [[s * X, 1.4, -20 + i * 4], [s * X, 4.4, -20 + i * 4]], .045, false);
    for (const y of [1.65, 4.35]) { tube('acier', [[-X, y, s * Z], [X, y, s * Z]], .03, false); tube('acier', [[s * X, y, -Z], [s * X, y, Z]], .03, false); }
    // limite invisible, très haute
    const a = new T.BoxGeometry(2 * X, 30, .3); a.translate(0, 15, s * Z); solide(a); const b = new T.BoxGeometry(.3, 30, 2 * Z); b.translate(s * X, 15, 0); solide(b);
  }
  // --- tour
  const tx = -10, tz = -8, th = 4.3;
  boite('beton', tx - 3.4, 0, tz, .5, th, 3.6); boite('beton', tx - .8, 0, tz + 1.5, 2.6, th, .55); boite('beton', tx + 3.4, 0, tz + 1.4, .75, th, .7); boite('beton', tx + 1.6, 0, tz - 1.6, 4.2, th, .4);
  boite('beton', tx, th, tz, 7.6, .38, 4.2, { b: .04 });
  for (const [x, z] of [[tx - 3.8, tz + 2.1], [tx + 3.8, tz + 2.1], [tx - 3.8, tz - 2.1], [tx + 3.8, tz - 2.1]]) boite('orange', x, th - .01, z, .5, .4, .5, { fantome: true });
  bande(tx - .8, 1.45, tz + 1.775, 2.6, .24, 0); bande(tx + 3.4, 1.45, tz + 1.75, .75, .24, 0);
  for (let i = 0; i < 3; i++) bande(tx - 1.55 + i * .52, 2.55, tz + 1.775, .26, 1.15, 0, .55);
  boite('blanc', tx + 1.6, th - .09, tz + .5, .8, .07, .22, { fantome: true });
  const hp = th + .38, xs = [tx - 3.65, tx + 3.65], zs = [tz - 1.95, tz + 1.95];
  for (const y of [.5, 1.05]) { tube('acier', [[xs[0], hp + y, zs[1]], [xs[0], hp + y, zs[0]], [xs[1], hp + y, zs[0]], [xs[1], hp + y, zs[1] - 1.6]]); tube('acier', [[xs[0] + 1.4, hp + y, zs[1]], [xs[1] - 1.8, hp + y, zs[1]]]); }
  for (const [x, z] of [[xs[0], zs[0]], [xs[0], 0 + tz], [xs[0], zs[1]], [tx - 1.2, zs[0]], [tx + 1.2, zs[0]], [xs[1], zs[0]], [xs[1], zs[1] - 1.6], [xs[0] + 1.4, zs[1]], [tx, zs[1]], [xs[1] - 1.8, zs[1]]]) { tube('acier', [[x, hp, z], [x, hp + 1.05, z]]); platine(x, hp, z); }
  // --- escalier (collision : une rampe lisse)
  { const n = 17, L = 6.2, x = xs[0] + .7, z0 = tz + 2.1; for (let i = 0; i < n; i++) { const y = hp * (n - i) / (n + 1), z = z0 + .2 + L * i / n; boite('metal', x, y - .04, z, 1.15, .04, .3, { fantome: true, b: .008 }); boite('orange', x, y - .035, z + .15, 1.15, .037, .035, { fantome: true, b: .005 }); }
    const a = Math.atan2(hp, L + .5), H = Math.hypot(hp, L + .5); const c = new T.BoxGeometry(1.25, .1, H); c.translate(0, -.05, 0); c.rotateX(a); c.translate(x, hp / 2, z0 + (L + .5) / 2); solide(c);
    for (const s of [-1, 1]) { const g = new T.BoxGeometry(.06, .26, H); g.rotateX(a); g.translate(x + s * .62, hp / 2 - .1, z0 + (L + .5) / 2); ajoute('acier', uvMonde(g)); for (const h of [.55, 1.05]) tube('acier', [[x + s * .62, hp + h, z0], [x + s * .62, h, z0 + L + .4]], .028); for (const t of [.02, .35, .68, .98]) tube('acier', [[x + s * .62, hp * (1 - t), z0 + (L + .4) * t], [x + s * .62, hp * (1 - t) + 1.05, z0 + (L + .4) * t]], .028, false); } }
  // --- mur à portique
  const gz = -13; boite('beton', 6.2, 0, gz, 3.4, 3.7, .7); boite('beton', 12.3, 0, gz, 3.4, 3.7, .7); boite('beton', 9.25, 2.6, gz, 2.7, 1.1, .7);
  for (const s of [-1, 1]) { bande(9.25 + s * 1.52, 1.4, gz + .35, .34, 2.8, 0); } bande(9.25, 2.77, gz + .35, 3.38, .34, 0); bande(5.9, 1.45, gz + .35, 2.8, .16, 0); bande(12.6, 1.45, gz + .35, 2.8, .16, 0);
  // --- mur d'escalade
  { const g = new T.BufferGeometry(); const x = 23.6, z0 = -12, z1 = 6, h = 6.2; const pts = [], NX = 7, NY = 4, P = []; let g0 = 7; const al = () => (g0 = (g0 * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i <= NX; i++) for (let j = 0; j <= NY; j++) P.push([x - 1.1 - (j === 0 ? .35 : .55 * al()) + .22 * j / NY, h * j / NY, z0 + (z1 - z0) * (i + (j % NY && i % NX ? (al() - .5) * .5 : 0)) / NX]);
    const q = (i, j) => P[i * (NY + 1) + j]; for (let i = 0; i < NX; i++) for (let j = 0; j < NY; j++) pts.push(...q(i, j), ...q(i + 1, j), ...q(i + 1, j + 1), ...q(i, j), ...q(i + 1, j + 1), ...q(i, j + 1));
    g.setAttribute('position', new T.Float32BufferAttribute(pts, 3)); g.computeVertexNormals(); uvMonde(g); if (g.attributes.normal.getX(0) > 0) { const p = g.attributes.position.array; for (let i = 0; i < p.length; i += 9) for (let k = 0; k < 3; k++) [p[i + 3 + k], p[i + 6 + k]] = [p[i + 6 + k], p[i + 3 + k]]; g.computeVertexNormals(); uvMonde(g); }
    ajoute('beton', g); solide(g); boite('beton', 23.1, h - .1, (z0 + z1) / 2, 1.8, .25, z1 - z0 + .1);
    for (const z of [z0, z1]) boite('beton', 23.1, 0, z, 1.9, h, .3);
    const ray = new T.Raycaster(), mesh = new T.Mesh(g, new T.MeshBasicMaterial({ side: 2 })); for (let i = 0; i < 60; i++) { ray.set(new T.Vector3(18, .5 + al() * 5.3, z0 + .5 + al() * (z1 - z0 - 1)), new T.Vector3(1, 0, 0)); const t = ray.intersectObject(mesh)[0]; if (!t) continue; const s = new T.IcosahedronGeometry(.07 + al() * .06, 2); s.scale(.75, .8 + al() * .4, 1 + al() * .5); s.translate(t.point.x - .02, t.point.y, t.point.z); ajoute(al() > .45 ? 'orange' : 'caoutchouc', uvMonde(s)); } }
  for (let i = 0; i < 4; i++) boite('caoutchouc', 21, 0, -10 + i * 4.1, 2.2, .32, 4, { b: .06 });
  // --- blocs de béton à bouts orange
  const bloc = (x, z, l, h, p, ry = 0) => { boite('beton', x, 0, z, l, h, p, { ry, b: .035 }); for (const s of [-1, 1]) boite('orange', x + Math.cos(ry) * s * (l / 2 - .13), 0, z - Math.sin(ry) * s * (l / 2 - .13), .275, h + .004, p + .008, { ry, fantome: true, b: .035 }); };
  bloc(9, 6, 3.6, 1.15, 1.3, .08); bloc(3, -5, 3.2, 1.15, .9); bloc(-3, 11, 3.2, 1.15, 1.2, PI / 2); bloc(13, -3, 2.8, 1.5, 1.2, PI / 2); bloc(-15, 8, 3.4, 1.15, 1.2); bloc(1, 2.5, 2.4, .9, .9, .5);
  // --- barres
  const barre = (x, z, L, ry = 0) => { const c = Math.cos(ry), s = Math.sin(ry), pt = (a, y) => [x + c * a, y, z - s * a]; for (const k of [-1, 1]) { const [px, , pz] = pt(k * L / 2, 0); boite('beton', px, 0, pz, .42, .36, 1.5, { ry }); boite('orange', px, 0, pz, .426, .364, .22, { ry, fantome: true }); platine(px, .36, pz); }
    tube('acier', [pt(-L / 2, .36), pt(-L / 2, .98), pt(-L / 2 + .12, 1.1), pt(L / 2 - .12, 1.1), pt(L / 2, .98), pt(L / 2, .36)], .045); };
  barre(-6, 5, 2.6, .5); barre(-3.2, 2, 2.6, .5); barre(14.5, 10, 3);
  // --- couloir à wall-jumps : deux murs face à face
  boite('beton', -20, 0, -2, .5, 5.2, 9); boite('beton', -16.4, 0, -2, .5, 5.2, 9); for (const [x, f] of [[-19.75, PI / 2], [-16.65, -PI / 2]]) for (const y of [1.3, 3]) bande(x, y, -2, 9, .14, f);
  // --- plateforme et pentes de glissade
  { const p = (x, z, l, h, L, s) => { const g = new T.BufferGeometry(), a = [x - l / 2, 0, z], b = [x + l / 2, 0, z], c = [x + l / 2, 0, z + s * L], d = [x - l / 2, 0, z + s * L], e = [x - l / 2, h, z], f = [x + l / 2, h, z]; const tri = s > 0 ? [e, d, c, e, c, f, a, d, e, b, f, c] : [e, c, d, e, f, c, a, e, d, b, c, f]; g.setAttribute('position', new T.Float32BufferAttribute(tri.flat(), 3)); g.computeVertexNormals(); uvMonde(g); ajoute('beton', g); solide(g); };
    boite('beton', 6, 0, 15, 5, 1.9, 4); p(6, 13, 3, 1.9, 6.5, -1); const ry = PI / 2; void ry; bande(6, 1.6, 12.995, 5, .16, PI); boite('beton', 11.2, 0, 15.6, 3, 3.6, 3); bande(11.2, 3.2, 14.1, 3, .16, PI); boite('beton', -1.5, 0, 16.6, 3, 2.9, 2.4); bande(-1.5, 2.5, 15.4, 3, .16, PI); }
  // --- marquages au sol
  const trait = (x, z, l, p, ry) => plan('peinture', x, .004, z, l, p, ry); trait(0, -10.4, 34, .09); trait(-4, 8.6, 26, .09); trait(7.6, -16, .09, 6); trait(10.9, -16, .09, 6); trait(17, 0, .09, 26); trait(-13, 3, .09, 20); trait(3, 13.5, .09, 9);
  // --- sacs de frappe
  for (const [x, z] of [[-1, -1.5], [6.5, -2.5], [10.2, -6]]) { const pr = (pts, mat) => { const g = new T.LatheGeometry(pts.map(p => new T.Vector2(...p)), 28); g.translate(x, 0, z); ajoute(mat, uvMonde(g)); }; pr([[0, 0], [.38, 0], [.42, .05], [.42, .24], [.36, .34], [.14, .38], [.1, .52], [.1, .6]], 'caoutchouc'); pr([[0, .56], [.24, .58], [.27, .64], [.265, .95], [.275, .97], [.265, 1.0], [.27, 1.35], [.28, 1.37], [.27, 1.4], [.27, 1.72], [.24, 1.8], [0, 1.82]], 'caoutchouc'); for (const h of [.8, 1.18, 1.5]) boite('orange', x + .21, h - .13, z, .14, .24, .2, { fantome: true, b: .03 }); const c = new T.CylinderGeometry(.28, .4, 1.8, 10); c.translate(x, .9, z); solide(c); }
  // --- toits alentour
  { let g0 = 11; const al = () => (g0 = (g0 * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 46; i++) { const a = i / 46 * PI * 2 + al() * .1, d = 46 + al() * 50, x = Math.cos(a) * d, z = Math.sin(a) * d, l = 9 + al() * 12, p = 9 + al() * 10, h = 3 + al() * 7 + (d > 75 ? 5 : 0), ry = Math.round(al()) * PI / 2 + .1 * al(); boite(al() > .5 ? 'facade' : 'facade2', x, -10, z, l, 10 + h, p, { ry, fantome: true, b: .05 }); boite('beton', x, h, z, l + .3, .5, p + .3, { ry, fantome: true }); for (let k = 0; k < 3; k++) boite(k ? 'metal' : 'beton', x + (al() - .5) * l * .6, h + .4, z + (al() - .5) * p * .6, 1 + al() * 2.4, .7 + al() * 1.8, 1 + al() * 2, { ry, fantome: true }); if (al() > .55) { const ax = x + (al() - .5) * 4, az = z + (al() - .5) * 4; tube('metal', [[ax, h, az], [ax, h + 5 + al() * 4, az]], .07, false); for (let k = 0; k < 3; k++) boite('blanc', ax + Math.cos(k * 2.1) * .4, h + 3.6 + al(), az + Math.sin(k * 2.1) * .4, .22, 1.3, .14, { fantome: true, ry: k * 2.1 }); } } }
  const { visuels, collision } = fin();
  return { visuels, collision, nom: 'entrainement', departs: [new T.Vector3(0, .02, 15), new T.Vector3(0, .02, -17)], pierres: [[2, 0, -12], [17, 0, 3], [-10, 4.7, -8], [-13, 0, 14]].map(p => new T.Vector3(...p)), depart: new T.Vector3(0, .02, 15), lacet: .25,
    reperes: [[-1, 6], [6, 1], [11, 2], [15, 4], [7, -8], [0, -8], [-5, -2], [-8, 9], [2, 10], [16, -7]].map(([x, z]) => new T.Vector3(x, .02, z)) };
}

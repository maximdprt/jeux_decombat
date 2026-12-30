// La place, d'après la planche 03_Decors/Ville.png : nuit, pluie, cerisiers, passerelle, bus et kiosques.
// Symétrique par demi-tour : les deux joueurs ont exactement le même terrain.
import * as T from 'three';
import { debut, fin, boite, tube, platine, ajoute, solide, uvMonde } from './decor.js';
const PI = Math.PI, X = 27, Z = 22;
export const LUMIERES = [];
export function construireVille() {
  debut(); LUMIERES.length = 0; const arbres = []; let g0 = 23; const al = () => (g0 = (g0 * 16807) % 2147483647) / 2147483647;
  const deux = f => { for (const s of [1, -1]) f((m, x, y, z, l, h, p, o = {}) => boite(m, s * x, y, s * z, l, h, p, { ...o, rx: o.rx ? s * o.rx : 0 }), (m, pts, r, d) => tube(m, pts.map(([x, y, z]) => [s * x, y, s * z]), r, d), s); };
  const lum = (x, y, z, c, i, d) => LUMIERES.push([x, y, z, c, i, d]);
  { const g = new T.PlaneGeometry(X * 2, Z * 2); g.rotateX(-PI / 2); ajoute('dalle', uvMonde(g)); solide(g); }
  const plein = (x, y, z, l, h, p) => { const g = new T.BoxGeometry(l, h, p); g.translate(x, y + h / 2, z); solide(g); };
  plein(0, 0, Z + .5, 2 * X, 40, 1); plein(0, 0, -Z - .5, 2 * X, 40, 1); plein(X + .5, 0, 0, 1, 40, 2 * Z); plein(-X - .5, 0, 0, 1, 40, 2 * Z);
  deux((b, t, s) => {
    const f = { fantome: true };
    // --- passerelle : tablier commun aux deux moitiés, escalier de chaque côté
    b('beton', 8.6, 3.75, 0, 17.2, .32, 3.4, { b: .03 }); b('metal', 8.6, 3.52, 1.55, 17.2, .24, .16, f); b('metal', 8.6, 3.52, -1.55, 17.2, .24, .16, f); for (let i = 0; i < 6; i++) b('metal', 1.6 + i * 3, 3.55, 0, .14, .2, 3.2, f);
    for (const x of [6.2, 14.6]) { b('beton', x, 0, 0, .7, 3.75, 2.2, { b: .05 }); b('beton', x, 3.35, 0, .95, .4, 3, { b: .04 }); b('chaud', x + .36, 2.6, 0, .03, .07, 1.6, f); }
    for (const z of [1.62, -1.62]) { const deb = z > 0 ? 0 : 0, finx = z * 1 > 0 ? 13.6 : 17.1; for (const h of [.55, 1.05]) t('acier', [[deb, 4.07 + h, z], [finx, 4.07 + h, z]], .03); for (let x = 0; x <= finx; x += 1.7) t('acier', [[x, 4.07, z], [x, 5.12, z]], .028, false); b('verre', finx / 2, 4.15, z, finx, .86, .012, f); }
    for (const h of [.55, 1.05]) t('acier', [[17.1, 4.07 + h, -1.62], [17.1, 4.07 + h, 1.62]], .03);
    b('chaud', 8.6, 3.70, 1.72, 16.6, .05, .03, f); b('chaud', 8.6, 3.70, -1.72, 16.6, .05, .03, f);
    { const n = 18, L = 7.4, H = 4.07, x = 15.4, z0 = 1.7; for (let i = 0; i < n; i++) b('beton', x, H * (n - i) / (n + 1) - .09, z0 + L * (i + .5) / n, 3.2, .1, L / n + .05, { fantome: true, b: .012 }); const a = Math.atan2(H, L), D = Math.hypot(H, L), c = new T.BoxGeometry(3.2, .1, D); c.translate(0, -.05, 0); c.rotateX(a); c.translate(x, H / 2, z0 + L / 2); if (s < 0) c.rotateY(PI); solide(c); for (const k of [-1, 1]) { const g = new T.BoxGeometry(.12, .42, D); g.rotateX(a); g.translate(x + k * 1.62, H / 2 - .12, z0 + L / 2); if (s < 0) g.rotateY(PI); ajoute('beton', uvMonde(g)); for (const h of [.6, 1.05]) t('acier', [[x + k * 1.62, H + h, z0], [x + k * 1.62, h, z0 + L]], .03); for (const u of [0, .33, .66, 1]) t('acier', [[x + k * 1.62, H * (1 - u), z0 + L * u], [x + k * 1.62, H * (1 - u) + 1.05, z0 + L * u]], .03, false); } b('beton', x, 0, z0 + 1.0, 2.6, 2.4, 1.6, { b: .04 }); }
    lum(s * 10.4, 3.2, 0, 0xffb469, 16, 11);
    // --- bus à l'arrêt
    { const x = -19.6, z = 9; b('busN', x, .32, z, 2.6, .5, 11.4, { b: .08 }); b('bus', x, .80, z, 2.66, .74, 11.5, { b: .07 }); b('busV', x, 1.52, z, 2.58, .98, 11.36, { b: .05 }); b('bus', x, 2.48, z, 2.66, .52, 11.5, { b: .16 }); b('busN', x, 2.98, z - 1.5, 1.7, .22, 3.4, { b: .06 }); for (let i = 0; i < 7; i++) for (const k of [-1, 1]) b('busN', x + k * 1.31, 1.5, z - 5.1 + i * 1.7, .05, 1.0, .12, f); for (const k of [-1, 1]) { b('busN', x + k * 1.34, .86, z - .8, .04, 1.62, 1.35, f); b('busN', x + k * 1.34, .86, z + 3.6, .04, 1.62, 1.35, f); } for (const k of [-1, 1]) for (const u of [-3.6, 3.4]) { const g = new T.CylinderGeometry(.48, .48, .3, 26); g.rotateZ(PI / 2); g.translate(x + k * 1.16, .48, z + u); if (s < 0) g.rotateY(PI); ajoute('busN', uvMonde(g)); const h = new T.CylinderGeometry(.24, .24, .02, 20); h.rotateZ(PI / 2); h.translate(x + k * 1.32, .48, z + u); if (s < 0) h.rotateY(PI); ajoute('acier', uvMonde(h)); } for (const k of [-1, 1]) { b('blanc', x + k * .92, .92, z - 5.77, .34, .18, .04, f); b('neonRouge', x + k * .98, .95, z + 5.77, .22, .3, .04, f); } b('chaud', x, 2.55, z - 5.78, 1.5, .28, .03, f); b('chaud', x, 2.36, z, 2.0, .03, 10.4, f); lum(s * (x + 2.4), 1.9, s * z, 0xffc27a, 9, 8); plein(s * x, 0, s * z, 2.6, .4, 11.4); }
    // --- abribus
    { const x = -14.7, z = 10.5; b('metal', x, 2.75, z, 2.5, .16, 7.4, { b: .04 }); for (const u of [-3.4, 0, 3.4]) b('metal', x - .95, 0, z + u, .12, 2.75, .12, { b: .01 }); b('verre', x - .95, .35, z - 1.7, .03, 2.1, 3.1); b('verre', x - .95, .35, z + 1.7, .03, 2.1, 3.1); b('metal', x - .55, .42, z, .42, .06, 5.4, { b: .02 }); for (const u of [-2.4, 0, 2.4]) b('metal', x - .55, 0, z + u, .3, .42, .08); b('chaud', x + .3, 2.72, z, .12, .04, 6.8, f); b('affiche', x + .9, .5, z - 3.45, 1.1, 1.8, .1, { b: .02 }); lum(s * x, 2.5, s * z, 0xffd09a, 12, 8); }
    // --- kiosque turquoise, on peut monter dessus
    { const x = 13.6, z = 14.4; b('turq', x, 0, z, 5, 2.9, 3.2, { b: .04 }); b('metal', x, 2.9, z, 5.5, .16, 3.8, { b: .04 }); b('rideau', x, .55, z - 1.62, 3.9, 1.9, .05, f); b('neonCyan', x, 2.62, z - 1.68, 4.6, .06, .05, f); b('neonCyan', x - 2.54, 2.62, z, .05, .06, 3, f); b('metal', x, .5, z - 1.8, 4.3, .07, .45, { b: .02 }); for (let i = 0; i < 4; i++) b('metal', x - 1.6 + i * 1.05, 3.06, z + .6, .55, .35 + al() * .3, .6, { b: .03 }); lum(s * x, 2.2, s * (z - 2.6), 0x35e5e0, 11, 8); }
    // --- jardinières à cerisiers, bancs, blocs
    const jard = (x, z, l, p, h = .95, haut = 4.6) => { b('beton', x, 0, z, l, h, .26, { b: .04 }); b('beton', x, 0, z, l, h - .02, p, { b: .04 }); b('terre', x, h - .03, z, l - .4, .06, p - .4, f); b('chaud', x, .16, z - p / 2 - .012, l * .5, .05, .02, f); b('chaud', x, .16, z + p / 2 + .012, l * .5, .05, .02, f); arbres.push([s * x, h, s * z, haut]); };
    jard(-5.5, 12.2, 3.4, 2.4); jard(7.2, 8.2, 2.6, 2.6, .95, 5); jard(-9.6, 3.8, 2.2, 2.2, .95, 4.2); jard(22.6, 17.6, 3.6, 3.6, .8, 6); 
    b('beton', 1.6, 0, 6.4, 3.4, 1.15, .95, { b: .045 }); b('beton', -1.8, 0, 15.8, 4.4, 1.25, 1.0, { b: .045 }); b('bandes', 2.9, .02, 6.4, .5, 1.135, .97, { fantome: true, b: .045 }); b('beton', 11, 0, 4.9, 1.1, 1.15, 2.6, { b: .045 }); b('beton', -12.2, 0, 17.6, 1.2, 1.5, 3.4, { b: .045 });
    for (const [x, z] of [[-2.4, 9.6], [4.4, 13.4], [9.6, 11.4], [-8.2, 8.2], [20.2, 6]]) { const g = new T.CylinderGeometry(.12, .13, 1.0, 18); g.translate(x, .5, z); if (s < 0) g.rotateY(PI); ajoute('metal', uvMonde(g)); solide(g); const h = new T.CylinderGeometry(.124, .124, .10, 18); h.translate(x, .84, z); if (s < 0) h.rotateY(PI); ajoute('chaud', uvMonde(h)); }
    // --- ruelle : deux murs face à face pour les wall bounces, et toit accessible
    b('brique', 24.4, 0, 9.4, 5.2, 5.0, 7.0, { b: .05 }); b('beton', 24.4, 5.0, 9.4, 5.5, .2, 7.3, { b: .05 }); b('brique', 24.4, 0, 1.6, 5.2, 7.4, 5.0, { b: .05 }); b('neonRose', 21.76, 2.2, 1.6, .05, 2.6, .10, f); b('neonRose', 21.76, 2.2, 2.4, .05, 2.6, .10, f); b('rideau', 21.77, .1, 9.4, .05, 2.5, 3.6, f); b('neonRose', 21.75, 2.8, 9.4, .05, .10, 4.0, f); lum(s * 20.6, 2.6, s * 9.4, 0xff4f9e, 13, 9); for (const z of [7.2, 11.6]) b('metal', 24.2, 5.2, z, 1.4, .9, 1.4, { b: .05 });
    // --- lampadaires
    for (const [x, z] of [[-11.2, 7.6], [2.2, 19.4], [18.6, 13.0]]) { t('metal', [[x, 0, z], [x, 5.4, z], [x + .9, 5.75, z]], .06); platine(s * x, 0, s * z); b('blanc2', x + 1.0, 5.68, z, .7, .06, .22, f); }
    lum(s * 3.2, 5.3, s * 19.4, 0xffdcae, 20, 13); lum(s * -10.2, 5.3, s * 7.6, 0xffdcae, 16, 12);
    // --- façades du pourtour
    for (let i = 0; i < 5; i++) { const l = 2 * X / 5, x = -X + l * (i + .5), h = 11 + [4, 0, 7, 2, 5][i]; b('tour', x, 4.4, Z + 2.2, l - .1, h, 4.4, { fantome: true, b: .06 }); b('beton', x, 0, Z + 2.1, l - .1, 4.4, 4.2, { fantome: true, b: .06 }); b(i % 2 ? 'rideau' : 'vitrine', x, .2, Z - .02, l * .62, 2.7, .05, f); b(['neonRose', 'chaud', 'neonCyan', 'chaud', 'neonRose'][i], x, 3.25, Z - .06, l * .5, .10, .05, f); }
    for (let i = 0; i < 4; i++) { const l = 2 * Z / 4, z = -Z + l * (i + .5), h = 12 + [2, 6, 0, 5][i]; b('tour', X + 2.2, 4.4, z, 4.4, h, l - .1, { fantome: true, b: .06 }); b('beton', X + 2.1, 0, z, 4.2, 4.4, l - .1, { fantome: true, b: .06 }); if (i !== 2) { b(i % 2 ? 'vitrine' : 'rideau', X - .02, .2, z, .05, 2.7, l * .5, f); b(i % 2 ? 'chaud' : 'neonRose', X - .06, 3.25, z, .05, .10, l * .45, f); } }
    for (const [x, y, c] of [[-21, 9, 'neonRose'], [14, 11, 'neonCyan']]) b(c, x, y, Z - .1, .16, 5.5, .16, f);
  });
  // --- centre, sous la passerelle
  boite('beton', 0, 0, 0, 3.6, 1.0, 1.5, { b: .05 }); boite('chaud', 0, .16, .762, 2.4, .05, .02, { fantome: true }); boite('chaud', 0, .16, -.762, 2.4, .05, .02, { fantome: true });
  // --- tours lointaines
  for (let i = 0; i < 60; i++) { const a = i / 60 * PI * 2 + al() * .08, d = 62 + al() * 70, h = 24 + al() * 46; boite('tour', Math.cos(a) * d, -2, Math.sin(a) * d, 10 + al() * 12, h, 10 + al() * 12, { fantome: true, ry: al() < .5 ? .15 : 0, b: .05 }); if (al() > .7) boite(al() > .5 ? 'neonRose' : 'neonCyan', Math.cos(a) * (d - 9), 6 + al() * 8, Math.sin(a) * (d - 9), .5, 12 + al() * 10, .5, { fantome: true }); }
  // --- troncs
  const cimes = []; for (const [x, y, z, h] of arbres) { const r = .10 + h * .012, br = (a, d, L, e, n) => { const c = a.clone().addScaledVector(d, L); const m = a.clone().lerp(c, .5).add(new T.Vector3((al() - .5) * L * .25, 0, (al() - .5) * L * .25)); tube('ecorce', [a.toArray(), m.toArray(), c.toArray()], e, n === 0); if (n < 3) for (let k = 0; k < (n === 0 ? 4 : 2); k++) { const v = new T.Vector3((al() - .5) * 2.2, .55 + al() * .6, (al() - .5) * 2.2).normalize(); br(c, v, L * (.62 + al() * .2), e * .58, n + 1); } if (n >= 2) cimes.push([c, .55 + al() * .45]); else if (n === 1) cimes.push([c, .6]); }; br(new T.Vector3(x, y, z), new T.Vector3((al() - .5) * .25, 1, (al() - .5) * .25).normalize(), h * .40, r, 0); }
  const { visuels, collision } = fin(); const V = (...a) => new T.Vector3(...a);
  return { nom: 'ville', visuels, collision, cimes, depart: V(-8.6, .02, 19), departs: [V(-8.6, .02, 19), V(8.6, .02, -19)], lacet: 0,
    pierres: [[0, 4.1, 0], [-22.6, 0, 15], [22.6, 0, -15], [24.4, 5.25, 9.4], [-24.4, 5.25, -9.4]].map(p => V(...p)),
    reperes: [[3.6, 11], [-3.6, -11], [-7.6, 15.4], [7.6, -15.4], [0, 3.4], [0, -3.4], [10.6, 1.8], [-10.6, -1.8], [-16.8, 3.2], [16.8, -3.2], [9, 17.4], [-9, -17.4], [19.8, 3.5], [-19.8, -3.5]].map(([x, z]) => V(x, .02, z)) };
}

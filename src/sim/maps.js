// Cartes : volumes, rampes, ressources, départs, zones. La seconde moitié est obtenue par rotation de 180° (équité).
const B = (x0, z0, x1, z1, h, m = 'beton', y = 0, o = {}) => ({ x0: Math.min(x0, x1), z0: Math.min(z0, z1), x1: Math.max(x0, x1), z1: Math.max(z0, z1), y0: y, y1: y + h, m, ...o });
const R = (x0, z0, x1, z1, axe, sens, y0, y1, m = 'escalier') => ({ x0, z0, x1, z1, axe, sens, y0, y1, m });
const sB = b => ({ ...b, x0: -b.x1, x1: -b.x0, z0: -b.z1, z1: -b.z0 }), sR = r => ({ ...sB(r), sens: -r.sens }), sP = p => ({ ...p, x: -p.x, z: -p.z, ry: (p.ry || 0) + Math.PI });
const P = (k, x, z, ry = 0, y = 0, s = 1) => ({ k, x, y, z, ry, s });
function ville() {
  const b = [], r = [], p = [];
  b.push(B(-48, -33, 48, 33, 1, 'asphalte', -1));
  b.push(B(-49.5, -34, -48, 34, 16, 'facade'), B(48, -34, 49.5, 34, 16, 'facade'), B(-49, -34.5, 49, -33, 16, 'facade'), B(-49, 33, 49, 34.5, 16, 'facade'));
  // passerelle vitrée et socle central
  b.push(B(-2.4, -14, 2.4, 14, .3, 'dalle', 4), B(-2.5, -11.4, -2.35, 11.4, 1.0, 'verre', 4.3, { verre: true }), B(2.35, -11.4, 2.5, 11.4, 1.0, 'verre', 4.3, { verre: true }), B(-1.7, -1.7, 1.7, 1.7, 1.3, 'bloc'));
  const demi = [
    B(-16, -20, 16, -14, 4.3, 'boutique'), B(2.4, -14, 4.2, -11.4, .3, 'dalle', 4), B(-4.2, -14, -2.4, -11.4, .3, 'dalle', 4), // N1 et paliers
    B(-38, -27, -20, -13, 11, 'immeuble'), B(20, -22, 38, -13, 4.3, 'boutique'), B(24, -18.5, 30, -16.5, 1.15, 'bloc', 4.3),
    B(-37.2, -5, -36, 5, 3, 'mur'), B(-31, 2.5, -29.6, 7.5, 1.1, 'bloc'), B(-24.5, -7.5, -19.5, -6.2, 1.1, 'bloc'), B(-14.6, -2.6, -13.4, 2.6, 1.1, 'bloc'),
    B(-10.4, -8, -8, -5.6, .85, 'jardin'), B(-10.4, 5.6, -8, 8, .85, 'jardin'), B(-34, -11, -31.6, -8.6, .85, 'jardin'),
    B(-5, -27.5, -3.6, -23.2, 1.15, 'bloc'), B(5, -30, 9.5, -28.8, 2.3, 'mur'), B(-12, -33, -10.6, -29.5, 2.8, 'mur'), B(17, -29.5, 18.4, -25, 1.15, 'bloc'),
    B(-41.5, -20, -40, -14, 3, 'mur'), B(40, -26, 41.5, -20, 3, 'mur'), B(10, -17.9, 13, -16.2, 1.1, 'bloc', 4.3), B(-13, -17.4, -10, -16, 1.1, 'bloc', 4.3),
    B(-28.6, -30.2, -27.2, -28.8, 1.4, 'caisse'), B(-27.1, -30.2, -25.7, -28.8, 1.4, 'caisse'), B(-27.8, -30.1, -26.4, -28.7, 1.4, 'caisse', 1.4), B(26, -28.5, 27.4, -27.1, 1.4, 'caisse'), B(31, -31, 32.4, -29.6, 1.4, 'caisse'), B(32.5, -31, 33.9, -29.6, 1.4, 'caisse'),
  ];
  const rd = [R(4.2, -14, 13.2, -11.4, 'x', -1, 0, 4.3), R(-14, -22.6, -5, -20, 'x', 1, 0, 4.3), R(20, -24.6, 29, -22, 'x', 1, 0, 4.3)];
  for (const q of demi) b.push(q, sB(q)); for (const q of rd) r.push(q, sR(q));
  b.push(B(-27.6, 8.2, -17, 10.8, 3.2, 'bus'), B(17.6, -10.9, 22.5, -7.2, 3.1, 'kiosque')); p.push(P('bus', -22.3, 9.5, Math.PI / 2), P('kiosque', 20, -8.9, Math.PI));
  const pr = [P('cerisier', -9.2, -6.8, 0, .8), P('cerisier', -9.2, 6.8, 2, .8, .92), P('cerisier', -32.8, -9.8, 1, .8, .95), ...[-34, -28, -16, 16, 28, 34].map(x => P('borne', x, -11.6)), P('clim', -8, -19, 0, 4.3), P('clim', 31, -20.6, 0, 4.3), P('clim', 14, -19, 0, 4.3), P('lierre', -12, -13.95, 0, 4.2, 1.2), P('lierre', 24, -12.95, 0, 4.2, 1.2), P('lierre', 34, -12.95, 0, 4.2), P('buisson', -9.2, -7.4, 0, .85), P('buisson', -9.6, 6.2, 0, .85), P('buisson', -33, -9, 0, .85)];
  for (const q of pr) p.push(q, sP(q));
  const res = [['fleur', -9, 0], ['pierre', -6, -9.6], ['fleur', -12, -26], ['pierre', 2.6, -30.5], ['fleur', 28, -20, 4.3], ['pierre', -8, -16, 4.3], ['pierre', -26, 0], ['fleur', -44, -26], ['pierre', 36, -28], ['fleur', 0.6, -8, 4.3]];
  return { id: 'ville', nom: 'Ville', texte: 'Avenue sous la pluie, passerelle vitrée et toits.', dim: [96, 66], boites: b, rampes: r, props: p, res: res.flatMap(([k, x, z, y = 0]) => [{ k, x, y, z }, { k, x: -x, y, z: -z }]),
    departs: [[-45.5, -18], [-45.5, -10], [-45.5, -3], [-45.5, 4], [-45.5, 11], [-45.5, 18], [-42.5, 0], [-43, 25]], zones: [{ n: 'A', x: 0, y: 0, z: 6 }, { n: 'B', x: 0, y: 0, z: -25.5 }, { n: 'C', x: 0, y: 0, z: 25.5 }], sites: [{ n: 'A', x: 30, y: 0, z: -26.5, r: 4 }, { n: 'B', x: 28, y: 0, z: 5, r: 4 }],
    plus: [[-24, -31, 0], [24, 31, Math.PI], [-20, 0, -1.57], [20, 0, 1.57], [-10, 28, -1.57], [10, -28, 1.57], [-34, 30, -1.57], [34, -30, 1.57], [34, -18, 1.57], [-34, 18, -1.57]] };
}
function zone() {
  const b = [], r = [], p = [];
  b.push(B(-33, -23, 33, 23, 1, 'tapis', -1), B(-34, -24, -32.5, 24, 3.4, 'mur'), B(32.5, -24, 34, 24, 3.4, 'mur'), B(-34, -24, 34, -22.5, 3.4, 'mur'), B(-34, 22.5, 34, 24, 3.4, 'mur'));
  for (const q of [B(-34, -24, -32.5, 24, 30, 'air', 3.4), B(32.5, -24, 34, 24, 30, 'air', 3.4), B(-34, -24, 34, -22.5, 30, 'air', 3.4), B(-34, 22.5, 34, 24, 30, 'air', 3.4)]) b.push(q);
  b.push(B(-6, -5.5, 6, 5.5, 1.9, 'bloc'));
  const demi = [
    B(-5.4, -4.9, -3.8, -3.3, 1, 'bloc', 1.9), B(3.8, -4.9, 5.4, -3.3, 1, 'bloc', 1.9), B(-1.2, -9.6, 1.2, -8.4, 1.05, 'bloc'),
    B(-15, -12.4, -5, -11.6, 3.2, 'mur'), B(-20.5, -2.6, -19.1, 2.6, 1.15, 'bloc'), B(-26.4, -5.2, -25.4, 5.2, 2.7, 'mur'),
    B(12, -22.5, 18, -15.5, 3.2, 'mur'), B(12.8, -13, 15.2, -10.6, 2.6, 'bloc'), // passage de 2,5 m
    B(23, -20, 29, -14, 4, 'tour'), B(24, -9, 29, -4.5, 2.4, 'bloc'), // tour de 4 m, plateforme et fosse
    B(-29, -19, -24, -14, 2.4, 'bloc'), B(-20, -20.5, -19.4, -14.5, .9, 'haie'), B(-16.6, -20.5, -16, -14.5, .9, 'haie'), B(-12, -17.5, -10.6, -16.1, 1.1, 'bloc'), B(3, -18.5, 4.4, -14, 1.15, 'bloc'), B(-3.4, -20, -2, -17, 2.2, 'bloc'), B(9, -7.6, 11.4, -6.4, 1.1, 'bloc'),
  ];
  const rd = [R(6, -2.6, 11.6, 2.6, 'x', -1, 0, 1.9, 'rampe'), R(14.4, -20, 14.5, -19.9, 'x', 1, 0, .01, 'rampe'), R(23.4, -14, 26.4, -9, 'z', -1, 0, 4, 'rampe'), R(-29, -14, -26.5, -9.4, 'z', -1, 0, 2.4, 'rampe')];
  rd.splice(1, 1); for (const q of demi) b.push(q, sB(q)); for (const q of rd) r.push(q, sR(q));
  const pr = [P('lierre', -28, -22.4, 0, 3.4, 1.3), P('lierre', 6, -22.4, 0, 3.4, 1.3), P('lierre', 29, -22.4, 0, 3.4, 1.2), P('buisson', -31.6, -21.6), P('buisson', 31.4, -21.6)]; for (const q of pr) p.push(q, sP(q));
  const res = [['fleur', 0, -7], ['pierre', -10, -9.5], ['fleur', -14, -14], ['pierre', 26, -17, 4], ['fleur', -30.5, -11], ['pierre', 20, -12], ['pierre', 8.4, -19], ['fleur', 21, -21]];
  return { id: 'zone', nom: 'Zone', texte: 'Arène d’entraînement au soleil, au pied des cascades.', dim: [66, 46], boites: b, rampes: r, props: p, res: res.flatMap(([k, x, z, y = 0]) => [{ k, x, y, z }, { k, x: -x, y, z: -z }]),
    departs: [[-31, -7], [-31, -3.5], [-31, 0], [-31, 3.5], [-31, 7], [-28.5, -2], [-28.5, 2], [-31, 11]], zones: [{ n: 'A', x: 0, y: 1.9, z: 0 }, { n: 'B', x: -8, y: 0, z: -17 }, { n: 'C', x: 8, y: 0, z: 17 }], sites: [{ n: 'A', x: 20.5, y: 0, z: -9, r: 3.6 }, { n: 'B', x: 14, y: 0, z: 13.5, r: 3.6 }],
    plus: [[-22, -21, -1.57], [22, 21, 1.57], [-8, 20, 0], [8, -20, Math.PI], [-20, 12, -1.57], [20, -12, 1.57], [-31, 20, -.8], [31, -21, 2.3]] };
}
export const CARTES = { ville: ville(), zone: zone() };

// Rebonds muraux, super glide, glissade, franchissement, collisions et déterminisme.
import test from 'node:test';
import assert from 'node:assert/strict';
import { newMove, stepMove, defMods, PAS } from '../src/sim/move.js';
import { MOUV as K } from '../src/sim/data.js';
import { World } from '../src/sim/world.js';
import { CARTES } from '../src/sim/maps.js';

const B = (x0, z0, x1, z1, y1, y0 = 0) => ({ x0, z0, x1, z1, y0, y1, m: 'b' });
const monde = (boites = [], rampes = []) => new World({ boites: [{ x0: -90, x1: 90, y0: -1, y1: 0, z0: -90, z1: 90, m: 'sol' }, ...boites], rampes });
const E = (o = {}) => ({ av: 0, dr: 0, saut: false, accr: false, sprint: false, yaw: 0, pitch: 0, ...o });
const v = m => Math.hypot(m.vx, m.vz);
const MUR = B(1, -80, 2, 80, 9); // face ouest en x = 1
// joueur déjà en l'air, avec une vitesse donnée
const vol = (o = {}) => { const m = newMove(0, 1.5, 0); m.sol = false; m.air = .3; return Object.assign(m, { pic: 1.5 }, o); };
// joue jusqu'au contact puis appuie `decalage` pas plus tard (négatif : avant le contact)
function rebond(w, depart, decalage, entree = {}, touche = m => m.x + K.rayonM > .999) {
  let contact = -1; const essai = vol(depart);
  for (let k = 0; k < 60 && contact < 0; k++) { stepMove(essai, E(entree), w, defMods()); if (touche(essai)) contact = k; }
  assert.ok(contact >= 0, 'le mur doit être atteint');
  const m = vol(depart), appui = contact + 1 + decalage;
  for (let k = 0; k < contact + 20; k++) { stepMove(m, E({ ...entree, saut: k >= appui && k < appui + 3 }), w, defMods()); if (m.ev.includes('mur')) return m; }
  return null;
}

test('rebond sur un mur droit : poussé dehors et vers le haut', () => {
  const m = rebond(monde([MUR]), { vx: 7.5 }, 0, { dr: 1, sprint: true });
  assert.ok(m); assert.ok(m.vx <= -K.murPousse + .01, 'vx ' + m.vx); assert.ok(m.vy > 6);
  assert.ok(v(m) <= K.sprint + 1e-6);
});
test('rebond en diagonale : élan conservé, direction le long du mur gardée', () => {
  const m = rebond(monde([MUR]), { vx: 6, vz: -6 }, 0, { av: 1, dr: 1, sprint: true });
  assert.ok(m); assert.ok(m.vx < -4 && m.vz < -5); assert.ok(Math.abs(v(m) - Math.hypot(6, 6)) < .6, 'vitesse ' + v(m));
});
test('rebond : la direction voulue oriente la sortie', () => {
  const g = dr => rebond(monde([MUR]), { vx: 5 }, 0, dr), a = g({ av: 1 }), b = g({ av: -1 });
  assert.ok(a.vz < -1 && b.vz > 1 && a.vx < -5 && b.vx < -5);
});
test('rebond : tampon avant et après le contact, refus en dehors', () => {
  const w = monde([MUR]), d = { vx: 5 };
  for (const n of [-7, -3, 0, 4]) assert.ok(rebond(w, d, n), `appui à ${n} pas`);
  assert.equal(rebond(w, d, -16), null);
  // Le mur a été quitté : la face s'arrête en z = -1, le joueur la dépasse en longeant.
  const court = monde([B(1, -1, 2, 20, 9)]), f = pas => { const m = vol({ x: .65, vz: -7 }); let n = 0, ok = false; for (let k = 0; k < 40; k++) { if (m.z + K.rayonM < -1) n++; stepMove(m, E({ saut: n === pas }), court, defMods()); ok ||= m.ev.includes('mur'); } return ok; };
  assert.ok(f(5), 'coyote de mur'); assert.ok(!f(14), 'trop tard');
});
test('rebond dans un angle : sort en diagonale des deux murs', () => {
  const w = monde([MUR, B(-80, -2, 1, -1, 9)]), m = rebond(w, { vx: 5, vz: -5 }, 0, { av: 1, dr: 1 }, q => q.x > .64 && q.z < -.64);
  assert.ok(m); assert.ok(m.vx < -3 && m.vz > 3);
});
test('rebond : jamais deux fois de suite le même mur, même fait de deux caisses', () => {
  const w = monde([B(1, -80, 2, 0, 12), B(1, 0, 2.2, 80, 12)]), m = vol({ y: 6, pic: 6, vx: 5 }); let n = 0;
  for (let k = 0; k < 90 && !m.sol; k++) { stepMove(m, E({ dr: 1, saut: k % 6 < 3 }), w, defMods()); n += m.ev.includes('mur'); }
  assert.equal(n, 1);
  // Rechargé après un retour au sol.
  for (let k = 0; k < 60; k++) stepMove(m, E({ dr: 1 }), w, defMods());
  assert.ok(m.sol); n = 0;
  for (let k = 0; k < 40; k++) { stepMove(m, E({ dr: 1, saut: k < 3 || (k > 12 && k < 16) }), w, defMods()); n += m.ev.includes('mur'); }
  assert.equal(n, 1);
});
test('rebond : deux murs face à face s’enchaînent, sans vol permanent', () => {
  const w = monde([B(-3, -80, -2, 80, 30), B(1, -80, 2, 80, 30)]), m = newMove(0, 0, 0); let n = 0, haut = 0, au = 0;
  for (let k = 0; k < 400; k++) { stepMove(m, E({ dr: m.murN % 2 ? -1 : 1, saut: k % 8 < 4 }), w, defMods()); if (m.ev.includes('mur')) n++; haut = Math.max(haut, m.y); if (m.sol) au++; assert.ok(m.murN <= K.murMax); }
  assert.ok(n >= 2 && au > 0); assert.ok(haut < 4.6, 'hauteur ' + haut);
});
test('rebond sur une caisse et sur le flanc d’une rampe', () => {
  assert.ok(rebond(monde([B(1, -1, 2.4, 1, 2.6)]), { vx: 5 }, 0, { dr: -.2 }), 'caisses empilées');
  const r = monde([], [{ x0: 1, x1: 4, z0: -5, z1: 5, axe: 'z', sens: 1, y0: 0, y1: 5, m: 'rampe' }]);
  assert.ok(rebond(r, { vx: 5, z: 2 }, 0, {}, m => m.vx === 0), 'flanc de rampe');
});
test('aucun mur collant : la chute n’est pas freinée, et on longe sans perdre l’élan', () => {
  const chute = w => { const m = vol({ y: 8, pic: 8, x: .6, vz: -7 }); let k = 0; for (; !m.sol && k < 200; k++) stepMove(m, E({ dr: 1 }), w, defMods()); return k; };
  assert.equal(chute(monde([B(1, -80, 2, 80, 20)])), chute(monde()));
  const m = vol({ y: 8, pic: 8, x: .6, vz: -7 }); for (let k = 0; k < 20; k++) stepMove(m, E(), monde([B(1, -80, 2, 80, 20)]), defMods());
  assert.ok(Math.abs(m.vz + 7) < 1e-9);
});

function franchit(jeu, apres = {}) { // sprint, saut contre un bloc de 1,1 m ; jeu(m) décide des touches
  const w = monde([B(-2, -40, 2, -3, 1.1)]), m = newMove(0, 0, -2.3), ev = [];
  for (let k = 0; k < 60; k++) { stepMove(m, E({ av: 1, sprint: true, saut: k < 2, ...jeu(m, k), ...apres }), w, defMods()); ev.push(...m.ev); }
  return { m, ev };
}
test('super glide : fenêtre de quelques centièmes, écart serré entre les deux touches', () => {
  const a = (s0, s1 = s0) => { let fin = -1; return franchit((m, k) => { if (m.fr && fin < 0) fin = k + Math.ceil(m.fr.s / PAS - 1e-6); const d = k - fin; return fin < 0 ? {} : { saut: d >= s0 && d < s0 + 3, accr: d >= s1 }; }).ev.includes('superglide'); };
  assert.ok(a(-2) && a(0), 'dans la fenêtre'); assert.ok(a(-1, 0), 'accroupi un pas après');
  assert.ok(!a(-9), 'trop tôt'); assert.ok(!a(6), 'trop tard'); assert.ok(!a(-3, 1), 'touches trop écartées');
});
test('franchissement : fluide, vitesse gardée en sortie, sans traverser', () => {
  const { m, ev } = franchit(() => ({})); assert.ok(ev.includes('franchit')); assert.ok(m.sol && Math.abs(m.y - 1.1) < 1e-6 && m.z < -4); assert.ok(v(m) > 7);
});
test('glissade : impulsion, recharge, et plus rapide en descente', () => {
  const w = monde(), m = newMove(); let max = 0; const pas = (n, o) => { for (let k = 0; k < n; k++) { stepMove(m, E({ av: 1, sprint: true, ...o }), w, defMods()); max = Math.max(max, v(m)); } };
  pas(40); pas(4, { accr: true }); assert.ok(max > 9); pas(6); max = 0; pas(4, { accr: true }); assert.ok(max < 8.6, 'pas d’impulsion pendant la recharge : ' + max);
  const pente = sens => { const W = monde([], [{ x0: -5, x1: 5, z0: -30, z1: 0, axe: 'z', sens, y0: 0, y1: 10, m: 'rampe' }]), q = newMove(0, sens > 0 ? 9.6 : .4, -1.2); q.vz = -7; let top = 0; for (let k = 0; k < 50; k++) { stepMove(q, E({ av: 1, accr: true }), W, defMods()); top = Math.max(top, v(q)); } return [v(q), top]; };
  const [descend, top] = pente(1), [monte] = pente(-1); assert.ok(descend > 9.5 && top <= K.vitesseMax, 'descente ' + descend); assert.ok(monte < 4, 'montée ' + monte);
});
test('tap-strafe : virage net, sans créer de vitesse', () => {
  const f = dr => { const m = vol({ y: 6, pic: 6, vz: -9, wz: -1 }), w = monde(); for (let k = 0; k < 12; k++) stepMove(m, E(dr ? { dr: 1 } : { av: 1 }), w, defMods()); return m; };
  const m = f(true), angle = Math.atan2(m.vx, -m.vz) * 180 / Math.PI; assert.ok(angle > 35 && angle < 75, 'angle ' + angle); assert.ok(v(m) <= 9 + 1e-9); assert.ok(Math.abs(f(false).vx) < 1e-9);
});

test('rampe : sauter en montant ou en descendant garde l’élan', () => {
  for (const sens of [1, -1]) { const w = monde([], [{ x0: -5, x1: 5, z0: -30, z1: 0, axe: 'z', sens, y0: 0, y1: 12, m: 'rampe' }]), m = newMove(0, sens > 0 ? 11 : 1, -2.5);
    for (let k = 0; k < 20; k++) stepMove(m, E({ av: 1, sprint: true }), w, defMods()); const s = v(m); assert.ok(m.sol && s > 7);
    for (let k = 0; k < 10; k++) { stepMove(m, E({ av: 1, sprint: true, saut: k < 2 }), w, defMods()); assert.ok(v(m) > s - .3, `sens ${sens} pas ${k} : ${v(m)}`); } }
});

// ---------- essais au hasard, reproductibles
const alea = g => () => { g = (g * 1664525 + 1013904223) >>> 0; return g / 4294967296; };
function commandes(graine, n) { const r = alea(graine), l = []; let e = E(); for (let k = 0; k < n; k++) { if (r() < .08) e = E({ av: Math.floor(r() * 3) - .5 > .5 ? 1 : r() < .2 ? -1 : 1, dr: Math.floor(r() * 3) - 1, sprint: r() < .8, accr: r() < .25, yaw: e.yaw + (r() - .5) * 3 }); l.push({ ...e, saut: r() < .3 }); } return l; }
test('déterminisme : mêmes entrées, même état au bit près', () => {
  const w = new World(CARTES.ville), l = commandes(7, 3000), f = () => { const m = newMove(-20, 0, 0); for (const i of l) stepMove(m, i, w, defMods()); return JSON.stringify(m); };
  assert.equal(f(), f());
});
test('hasard : jamais dans un mur, jamais sous le sol, jamais coincé (Ville et Zone)', () => {
  let rebonds = 0;
  for (const id of ['ville', 'zone']) for (let g = 1; g <= 14; g++) {
    const c = CARTES[id], w = new World(c), d = c.departs[g % c.departs.length], m = newMove(d[0], 0, d[1]);
    for (const [k, i] of commandes(g * 97, 2400).entries()) {
      stepMove(m, i, w, defMods()); rebonds += m.ev.includes('mur');
      assert.ok(Number.isFinite(m.x + m.y + m.z) && m.y > -.01, `${id} ${g} pas ${k} : y ${m.y}`);
      assert.ok(Math.abs(m.x) < c.dim[0] / 2 + 1 && Math.abs(m.z) < c.dim[1] / 2 + 1, `${id} ${g} pas ${k} : sorti de la carte`);
      if (!m.fr) assert.ok(w.free(m.x, m.y + .03, m.z, m.h - .06, K.rayonM - .05), `${id} ${g} pas ${k} : dans un solide en ${[m.x, m.y, m.z]}`);
      assert.ok(v(m) <= Math.max(K.vitesseMax, 19) + 1e-6);
    }
  }
  assert.ok(rebonds > 60, 'rebonds ' + rebonds);
});
test('pas de tunnel : un mur de 5 cm arrête le joueur à vitesse maximale', () => {
  const w = monde([B(1, -80, 1.05, 80, 9)]); for (let p = 0; p < 20; p++) { const m = vol({ x: -p * .013, vx: K.vitesseMax }); for (let k = 0; k < 20; k++) stepMove(m, E(), w, defMods()); assert.ok(m.x <= .651); }
});

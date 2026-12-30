// Lumen, héros ouverts, réapparition et bots.
import test from 'node:test';
import assert from 'node:assert/strict';
import { Sim } from '../src/sim/sim.js';
import { ACTIFS, COMPLETS, HEROS, VIE } from '../src/sim/data.js';
import { CARTES } from '../src/sim/maps.js';

const L = HEROS.Lumen, T = (s, t) => { for (let k = 0; k < Math.round(t * 60); k++) s.step(); };
function partie(o = {}) { // Lumen contre Lumen, en jeu, sans bots
  const s = new Sim({ mode: 'elimination', carte: 'zone', bots: false, seed: 9, ...o }), a = s.addPlayer({ nom: 'A', team: 0 }), b = s.addPlayer({ nom: 'B', team: 1 });
  s.demarrer(); while (s.phase !== 'jeu') s.step();
  Object.assign(a.m, { x: -22, y: 0, z: 9, yaw: 0, pitch: 0 }); a.protege = b.protege = 0; s.ev = []; return { s, a, b };
}
const K = (s, k) => s.E.filter(e => e.k === k);

test('Pétale neuf : un dégât absorbé par le bouclier relance le délai, arrêt à 100 PV', () => {
  const { s, a, b } = partie(); a.pv = 90; a.dernier = s.t; T(s, 4); s.degats(a, b, 5); assert.equal(a.pv, 90); T(s, 4.9); assert.equal(a.pv, 90); T(s, 3); assert.equal(a.pv, VIE.pv);
});
test('Rideau de sakura : posé à 4 m, 6 s, recharge 18 s, traversé par les deux camps', () => {
  const { s, a, b } = partie(); s.recoit(a.id, { k: 'tac' }); const [e] = K(s, 'rideau');
  assert.ok(Math.abs(Math.hypot(e.x - a.m.x, e.z - a.m.z) - L.tactique.distanceM) < .05); assert.equal(s.w.dyn.length, 0, 'aucune collision');
  s.recoit(a.id, { k: 'tac' }); assert.equal(K(s, 'rideau').length, 1);
  T(s, 5.9); assert.equal(K(s, 'rideau').length, 1); T(s, .2); assert.equal(K(s, 'rideau').length, 0);
  T(s, 11.7); s.recoit(a.id, { k: 'tac' }); assert.equal(K(s, 'rideau').length, 0); T(s, .3); s.recoit(a.id, { k: 'tac' }); assert.equal(K(s, 'rideau').length, 1); assert.ok(b);
});
test('Jardin partagé : 10 pétales distincts dans 6 m, atteignables, 12 s', () => {
  for (const carte of ['ville', 'zone']) {
    const { s, a } = partie({ carte }); let complets = 0;
    for (let k = 0; k < 60; k++) {
      const n = s.nav.N[Math.floor(s.rnd() * s.nav.N.length)]; Object.assign(a.m, { x: n.x, y: n.y, z: n.z }); s.E = []; a.ult = 100; a.ultBloc = 0; s.recoit(a.id, { k: 'ult' });
      const P = K(s, 'petale'); complets += P.length === L.ultime.nombre;
      for (const p of P) { assert.ok(Math.hypot(p.x - a.m.x, p.z - a.m.z) <= L.ultime.rayonM); assert.ok(s.w.free(p.x, p.y + .05, p.z, 1, .2)); }
    }
    assert.ok(complets >= 57, `${carte} : ${complets} sur 60`);
  }
  const { s, a } = partie(); a.ult = 100; s.recoit(a.id, { k: 'ult' }); T(s, 11.9); assert.equal(K(s, 'petale').length, 10); T(s, .2); assert.equal(s.E.length, 0);
});
test('Jardin partagé : soigne le lanceur blessé, pas les adversaires ni par simple présence', () => {
  const { s, a, b } = partie(); a.ult = 100; s.recoit(a.id, { k: 'ult' }); const [p, q] = K(s, 'petale');
  a.pv = b.pv = 40; a.dernier = b.dernier = s.t; Object.assign(b.m, { x: p.x, y: p.y, z: p.z }); a.m.x = 0; a.m.z = 0; s.step(); assert.equal(b.pv, 40); assert.equal(a.pv, 40);
  b.m.x = 30; Object.assign(a.m, { x: q.x, y: q.y, z: q.z }); s.step(); assert.ok(a.pv === 55 || a.pv === 70);
});
test('ultime : aucun gain pendant l’effet, reprise ensuite', () => {
  const { s, a } = partie(); a.ult = 100; s.recoit(a.id, { k: 'ult' }); T(s, 11.9); assert.equal(a.ult, 0); T(s, 2.1); assert.ok(a.ult > 1.5 && a.ult < 2.5);
});
test('un pouvoir à deux mains coupe la recharge sans perdre de balles', () => {
  const { s, a } = partie(); a.am.Fusil = { c: 5, r: 60 }; s.recoit(a.id, { k: 'recharge' }); T(s, .5); s.recoit(a.id, { k: 'tac' }); assert.equal(a.rech, null); T(s, 2.5); assert.deepEqual(a.am.Fusil, { c: 5, r: 60 });
});
test('héros ouverts : tout le monde joue un héros actif, doublons permis tant qu’il en manque', () => {
  const s = new Sim({ mode: 'elimination', carte: 'ville', seed: 3 }), a = s.addPlayer({ nom: 'A', team: 0, hero: 'Mue' }), b = s.addPlayer({ nom: 'B', team: 0, hero: 'Lumen' }); s.demarrer();
  assert.equal(s.P.size, 10); for (const p of s.P.values()) assert.ok(ACTIFS.includes(p.hero), p.hero); assert.equal(a.hero, b.hero);
  s.choisir(a, { hero: 'Nacre' }); assert.equal(a.vHero, 'Lumen'); assert.ok(s.ev.some(e => e.k === 'info' && e.to === a.id));
  const t = new Sim({ mode: 'entrainement', carte: 'zone' }), c = t.addPlayer({ nom: 'C', hero: 'Lumen' }); t.demarrer(); for (const h of COMPLETS) { t.choisir(c, { hero: h }); assert.equal(c.hero, h); }
});
test('réapparition : jamais à l’intérieur d’un bâtiment', () => {
  for (const carte of ['ville', 'zone']) { const { s, a } = partie({ carte }), { plus } = CARTES[carte]; s.map = { ...s.map, departs: [] };
    for (const q of plus) { s.map.plus = [q]; const [x, y, z] = s.depart(a); assert.ok(s.w.free(x, y + .02, z, 1.8), `${carte} ${q}`); } }
});
test('bots : aucun ne reste coincé en route pendant 2 minutes', () => {
  for (const carte of ['ville', 'zone']) { const s = new Sim({ mode: 'elimination', carte, seed: 5, score: 1e9 }), H = new Map(); s.demarrer(); let murs = 0;
    for (let k = 0; k < 7200; k++) { s.step(); s.ev = []; for (const p of s.P.values()) { murs += p.m.ev.includes('mur'); const h = H.get(p.id); if (!h || !p.vivant || s.phase !== 'jeu' || p.ram || p.ia.but?.la || p.ia.c?.vis || Math.hypot(p.m.x - h.x, p.m.z - h.z) > 1) H.set(p.id, { x: p.m.x, z: p.m.z, t: s.t }); else assert.ok(s.t - h.t < 8, `${carte} ${p.nom} en ${h.x.toFixed(1)}, ${h.z.toFixed(1)}`); } }
    assert.ok(murs > 0 && murs < 200, 'rebonds ' + murs); }
});

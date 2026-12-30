import test from 'node:test';
import assert from 'node:assert/strict';
import { Veille, SILENCE } from '../src/client/veille.js';
const muet = (v, n) => { for (let k = 1; k <= n; k++) if (v.battre()) return k; return 0; };
test('hôte muet : coupé vite en jeu, toléré pendant que sa carte se construit', () => {
  const v = new Veille(); assert.equal(muet(v, 20), SILENCE.jeuS + 1, 'au salon');
  const c = new Veille(); c.message('debut'); assert.equal(muet(c, 30), 0, 'onglet de l’hôte figé 30 s');
  // Flux régulier mais hôte pas encore prêt : la tolérance reste.
  for (let k = 0; k < 8; k++) { c.message('photo'); assert.ok(!c.battre()); } assert.equal(muet(c, 20), 0);
  c.message('pret'); for (let k = 0; k < SILENCE.stableS; k++) { c.message('photo'); assert.ok(!c.battre()); }
  assert.equal(muet(c, 20), SILENCE.jeuS, 'retour à la limite courte');
  c.message('debut'); assert.equal(muet(c, 30), 0, 'revanche');
  assert.ok(muet(c, 200) > 0, 'jamais d’attente sans fin');
});

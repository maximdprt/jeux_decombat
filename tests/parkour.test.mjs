import test from 'node:test';
import assert from 'node:assert/strict';
import { newMove, stepMove, lancerDash, PAS, defMods } from '../src/sim/move.js';
import { MOUV, HEROS } from '../src/sim/data.js';
import { World } from '../src/sim/world.js';

const w = new World({ boites: [{ x0: -100, x1: 100, z0: -100, z1: 100, y0: -2, y1: 0 }], rampes: [] });
const vitesse = m => Math.hypot(m.vx, m.vz);

function avance(m, pas, entree = {}, mods = {}) {
  const cmd = { av: 0, dr: 0, yaw: 0, pitch: 0, ...entree };
  const mod = { ...defMods(), ...mods };
  for (let n = 0; n < pas; n++) stepMove(m, cmd, w, mod);
}

test('Glissade : diriger puis sauter préserve la vitesse sans la multiplier', () => {
  const m = newMove();
  avance(m, 30, { av: 1, sprint: true });
  avance(m, 6, { accr: true, dr: 1 });
  const elan = vitesse(m);
  assert.ok(m.vx > 0 && elan > MOUV.sprint && elan < MOUV.glisseBoost);
  avance(m, 1, { saut: true });
  avance(m, 16, { av: 1, dr: 1 });
  assert.ok(!m.sol && Math.abs(vitesse(m) - elan) < 1e-6);
});

test('Virage aérien : contrôle progressif et plus marqué pour Sirocco', () => {
  function virage(air) {
    const m = newMove();
    m.vz = -MOUV.sprint;
    avance(m, 1, { saut: true });
    avance(m, 13, { dr: 1 }, { air });
    assert.ok(m.vz < 0 && Math.abs(vitesse(m) - MOUV.sprint) < 1e-6);
    return m.vx;
  }
  assert.ok(virage(HEROS.Sirocco.passif.air) > virage(1));
});

test('Mue : la fenêtre de rebond reste active plusieurs pas après le contact', () => {
  function rebond(attente) {
    const m = newMove(), course = { av: 1, sprint: true };
    avance(m, 30, course);
    avance(m, 1, { ...course, saut: true });
    for (let j = 0; j < 60 && !m.sol; j++) avance(m, 1, course);
    assert.ok(m.sol);
    avance(m, attente, course);
    avance(m, 1, { ...course, saut: true }, { bunny: true });
    return m.bunny;
  }
  assert.equal(rebond(6), HEROS.Mue.passif.pas);
  assert.equal(rebond(15), 0);
});

test('Mue : distance du dash exacte même au dernier pas fractionnaire', () => {
  const m = newMove(), d = HEROS.Mue.tactique;
  lancerDash(m, 1, 1);
  avance(m, Math.ceil(d.dureeS / PAS));
  assert.equal(m.dash, null);
  assert.ok(Math.abs(Math.hypot(m.x, m.z) - d.distanceM) < 1e-6);
  assert.ok(vitesse(m) <= 8);
});

test('Sirocco : chute sans choc de caméra lourd', () => {
  const m = newMove(0, 5);
  m.sol = false;
  for (let j = 0; j < 60 && !m.sol; j++) avance(m, 1, {}, { lourd: false });
  assert.ok(m.ev.includes('atterrit'));
  assert.ok(!m.ev.includes('lourd'));
});

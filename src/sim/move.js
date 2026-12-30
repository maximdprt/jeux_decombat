// Contrôleur de mouvement à pas fixe (1/60 s) : même code pour le joueur local et les bots.
import { MOUV as K, HEROS } from './data.js';
import { World } from './world.js';
export const PAS = 1 / 60;
export const newMove = (x = 0, y = 0, z = 0, yaw = 0) => ({ x, y, z, vx: 0, vy: 0, vz: 0, yaw, pitch: 0, h: K.hautDebout, sol: true, accr: false, glisse: 0, glisseCd: 0, coyote: 0, tampon: 0, murOk: true, murT: 9, mn: null, rebond: 0, fr: null, dash: null, pic: y, lourd: 0, bunny: 0, air: 0, dernierSol: -9, solT: 0, dbl: false, saut0: false, accr0: false, tSaut: -9, tAccr: -9, sg: 0, t: 0, ev: [] });
export const defMods = () => ({ v: 1, air: 1, lourd: true, dbl: false, bunny: false, glace: false, racine: false });
const len = Math.hypot;
export function stepMove(m, i, w, md) { // i : {av, dr, saut, accr, sprint, yaw, pitch}
  const dt = PAS; m.t += dt; m.ev.length = 0; m.yaw = i.yaw; m.pitch = i.pitch; const press = i.saut && !m.saut0, pAccr = i.accr && !m.accr0; m.saut0 = i.saut; m.accr0 = i.accr;
  if (press) { m.tampon = K.tamponSautS; m.tSaut = m.t; } else m.tampon = Math.max(0, m.tampon - dt); if (pAccr) m.tAccr = m.t; m.glisseCd = Math.max(0, m.glisseCd - dt); m.lourd = Math.max(0, m.lourd - dt); m.murT += dt; m.rebond = Math.max(0, m.rebond - dt); m.sg = Math.max(0, m.sg - dt);
  const s = Math.sin(m.yaw), c = Math.cos(m.yaw); let wx = -s * i.av + c * i.dr, wz = -c * i.av - s * i.dr; const wl = len(wx, wz); if (wl > 1e-3) { const k = 1 / Math.max(1, wl); wx *= k; wz *= k; } else wx = wz = 0; const wish = len(wx, wz);
  // franchissement en cours
  if (m.fr) { const f = m.fr; f.t += dt; const k = Math.min(1, f.t / K.franchS), up = Math.min(1, k * 1.7), fw = Math.max(0, (k - .35) / .65); m.x = f.a[0] + (f.b[0] - f.a[0]) * fw; m.z = f.a[2] + (f.b[2] - f.a[2]) * fw; m.y = f.a[1] + (f.b[1] - f.a[1]) * (1 - (1 - up) ** 2); m.sol = false;
    const sg = !md.racine && superGlide(m, f);
    if (k >= 1 || sg) { const v = Math.max(5.5, f.v); m.fr = null; m.x = f.b[0]; m.y = f.b[1]; m.z = f.b[2]; if (sg) { m.vx = f.d[0] * K.superGlideVitesse; m.vz = f.d[1] * K.superGlideVitesse; m.vy = K.superGlideSaut; m.coyote = 0; m.glisse = K.glisseMaxS; m.accr = true; m.h = K.hautAccroupi; m.glisseCd = K.glisseDelaiS; m.tampon = 0; m.sg = 0; m.ev.push('superglide'); } else { m.vx = f.d[0] * v; m.vz = f.d[1] * v; m.vy = 0; m.sol = true; m.sg = K.superGlideFenetreS; m.sgd = f.d; m.murOk = true; } m.pic = m.y; }
    return m; }
  if (!md.racine && m.sg > 0 && superGlide(m, null)) { m.vx = m.sgd[0] * K.superGlideVitesse; m.vz = m.sgd[1] * K.superGlideVitesse; m.vy = K.superGlideSaut; m.coyote = 0; m.glisse = K.glisseMaxS; m.accr = true; m.h = K.hautAccroupi; m.glisseCd = K.glisseDelaiS; m.tampon = 0; m.sg = 0; m.sol = false; m.ev.push('superglide'); }
  // accroupi / glissade
  let sp = len(m.vx, m.vz); const veutAccr = i.accr;
  if (m.sol && pAccr && sp >= K.glisseMin - .2 && m.glisseCd <= 0 && !md.racine) { m.glisse = K.glisseMaxS; m.glisseCd = K.glisseDelaiS; const b = Math.max(sp, Math.min(K.glisseBoost * Math.max(1, md.v), sp + 2.6)); m.vx *= b / sp; m.vz *= b / sp; m.ev.push('glisse'); }
  else if (m.sol && !md.racine && i.accr && m.air > .25 && sp > K.glisseMin && m.glisse <= 0) m.glisse = K.glisseMaxS * .7; // réception en glissade, sans élan ajouté
  if (m.glisse > 0) { if (m.sol) m.glisse -= dt; if (!veutAccr || (m.sol && sp < 3.2)) m.glisse = 0; }
  const cible = veutAccr || m.glisse > 0; if (cible) m.accr = true; else if (m.accr && w.free(m.x, m.y, m.z, K.hautDebout, K.rayonM - .02)) m.accr = false; m.h = m.accr ? K.hautAccroupi : K.hautDebout;
  // vitesse visée
  let vmax = (m.accr ? K.accroupi : i.sprint && i.av > .3 ? K.sprint : K.marche) * Math.min(K.bonusCourseMax, md.v * (md.bunny ? 1 + m.bunny : 1)); if (m.lourd > 0) vmax *= K.receptionFacteur; if (md.racine) vmax = 0;
  m.coyote = m.sol ? K.coyoteS : Math.max(0, m.coyote - dt); m.solT = m.sol ? m.solT + dt : 0;
  if (m.sol && m.solT > HEROS.Mue.passif.grace) m.bunny = Math.max(0, m.bunny - dt * .4);
  // sauts : franchissement > sol > mur > second saut
  if (!md.racine && (m.tampon > 0 || (!m.sol && i.saut && i.av > .3 && m.vy < 3.5))) { if (i.av > .1 && franchir(m, w, wx, wz)) { m.tampon = 0; return m; } }
  if (m.tampon > 0 && !md.racine) {
    if (m.coyote > 0) { if (md.bunny && m.sol && m.t - m.dernierSol <= HEROS.Mue.passif.fenetreS && wish > 0) { m.bunny = Math.min(HEROS.Mue.passif.max, m.bunny + HEROS.Mue.passif.pas); const v = K.sprint * Math.min(K.bonusCourseMax, (1 + m.bunny) * md.v); if (sp > 5 && sp < v && !m.lourd) { m.vx *= v / sp; m.vz *= v / sp; } } m.vy = K.saut; m.sol = false; m.coyote = 0; m.tampon = 0; m.ev.push('saut'); m.pic = m.y; }
    else if (m.murOk && m.mn && m.murT < .14) { const n = m.mn, d = m.vx * n[0] + m.vz * n[1]; m.vx -= d * n[0]; m.vz -= d * n[1]; m.vx += n[0] * K.murPousse + wx * 1.4; m.vz += n[1] * K.murPousse + wz * 1.4; m.vy = K.murSaut; m.murOk = false; m.rebond = .15; m.tampon = 0; m.ev.push('mur'); m.pic = m.y; }
    else if (md.dbl && !m.dbl && press) { m.vy = K.saut; m.dbl = true; m.tampon = 0; m.ev.push('double'); m.pic = m.y; if (wish) { const v = Math.max(sp, 5); m.vx = m.vx * .6 + wx * v * .4; m.vz = m.vz * .6 + wz * v * .4; } } }
  // accélérations
  // Le dash couvre exactement sa distance, même si sa durée tombe entre deux pas.
  if (m.dash) {
    const d = m.dash, fraction = Math.min(1, d.t / dt);
    m.vx = d.x * fraction;
    m.vz = d.z * fraction;
    m.vy = Math.max(0, m.vy * .2);
    d.t -= dt;
  }
  else if (m.sol) {
    sp = len(m.vx, m.vz); if (m.glisse > 0) {
      // La direction infléchit la glissade, sans rajouter une poussée à chaque pas.
      const [gx, gz, descente] = pente(m, w);
      m.vx += gx * 10 * dt;
      m.vz += gz * 10 * dt;
      orienter(m, wx, wz, 1.15 * dt);
      const v = len(m.vx, m.vz);
      const frein = 2.2 + 3 * (1 - m.glisse / K.glisseMaxS);
      const k = Math.max(0, v - frein * dt) / (v || 1);
      m.vx *= k;
      m.vz *= k;
      if (descente > .1 && m.glisse < .3) m.glisse = .3;
    }
    else { const acc = (md.glace ? 5 : sp > vmax + .3 ? 16 : 62) * dt, tx = wx * vmax, tz = wz * vmax, ex = tx - m.vx, ez = tz - m.vz, el = len(ex, ez), k = Math.min(1, acc / (el || 1)); m.vx += ex * k; m.vz += ez * k; } }
  else if (wish > 0 && !md.racine && m.rebond <= 0) {
    // Impulsion limitée sur la composante souhaitée, puis virage sans gain d'énergie.
    // Le plafond suit la vitesse d'entrée : un slide-jump garde son élan sans l'amplifier.
    const entree = len(m.vx, m.vz);
    const projection = (m.vx * wx + m.vz * wz) / wish;
    const plafond = entree < K.marche ? K.marche : K.airCap * md.air;
    const ajout = Math.max(0, Math.min(plafond - projection, K.airAccel * md.air * dt));
    m.vx += wx * ajout;
    m.vz += wz * ajout;
    const limite = Math.max(entree, K.marche);
    const vitesse = len(m.vx, m.vz);
    if (vitesse > limite) {
      m.vx *= limite / vitesse;
      m.vz *= limite / vitesse;
    }
    orienter(m, wx, wz, 1.8 * md.air * dt);
  }
  sp = len(m.vx, m.vz); if (!m.dash && sp > K.vitesseMax) { m.vx *= K.vitesseMax / sp; m.vz *= K.vitesseMax / sp; }
  if (!m.sol && !m.dash) m.vy -= K.gravite * dt; m.air = m.sol ? 0 : (m.air || 0) + dt;
  // déplacement horizontal, balayé par petits pas
  const n = Math.max(1, Math.ceil(len(m.vx, m.vz) * dt / .2)); for (let q = 0; q < n; q++) { axe(m, w, m.vx * dt / n, 0); axe(m, w, 0, m.vz * dt / n); }
  if (m.dash && m.dash.t <= 0) {
    // Ne jamais rétablir une composante bloquée par la collision.
    const d = m.dash, k = Math.min(d.v0, 8) / (len(d.x, d.z) || 1);
    m.vx = m.vx ? d.x * k : 0;
    m.vz = m.vz ? d.z * k : 0;
    m.dash = null;
  }
  // vertical
  const r = K.rayonM - .02, y0 = m.y; m.y += m.vy * dt; const g = w.ground(m.x, Math.max(y0, m.y), m.z, r, m.sol ? K.marcheEscalier : .12), wasSol = m.sol;
  if (m.vy <= 0 && (m.y <= g + 1e-4 || (wasSol && y0 - g < .42 && y0 - g > -K.marcheEscalier))) { m.y = g; if (!wasSol) atterrit(m, md); m.vy = 0; m.sol = true; m.murOk = true; m.rebond = 0; m.dbl = false; m.pic = g; }
  else { m.sol = false; m.pic = Math.max(m.pic, m.y); if (m.vy > 0 && !w.free(m.x, m.y, m.z, m.h, r)) { m.y = y0; m.vy = 0; } }
  if (m.y < -20) m.ev.push('vide'); return m;
}
// Rotation par composante tangentielle de la commande. Pas d'entrée = trajectoire balistique.
function orienter(m, wx, wz, pas) {
  const v = len(m.vx, m.vz);
  if (v < .1) return;
  const angle = pas * (m.vx * wz - m.vz * wx) / v;
  const c = Math.cos(angle), s = Math.sin(angle), x = m.vx;
  m.vx = x * c - m.vz * s;
  m.vz = x * s + m.vz * c;
}
const superGlide = (m, f) => Math.abs(m.tSaut - m.tAccr) <= K.superGlideEcartS && m.t - Math.max(m.tSaut, m.tAccr) < .02 && (!f || K.franchS - f.t <= K.superGlideFenetreS);
function atterrit(m, md) { m.dernierSol = m.t; const h = m.pic - m.y; m.ev.push('atterrit'); if (h > K.chuteLourdeM && md.lourd && !m.accr) { m.ev.push('lourd'); m.lourd = K.receptionS; m.vx *= K.receptionFacteur; m.vz *= K.receptionFacteur; } }
function pente(m, w) { for (const s of w.near(m.x, m.z, m.x, m.z)) if (s.ramp && m.x > s.x0 && m.x < s.x1 && m.z > s.z0 && m.z < s.z1 && Math.abs(World.top(s, m.x, m.z) - m.y) < .3) { const k = (s.y1 - s.y0) / (s.axe === 'x' ? s.x1 - s.x0 : s.z1 - s.z0) * s.sens; return s.axe === 'x' ? [-k, 0, m.vx * -k] : [0, -k, m.vz * -k]; } return [0, 0, 0]; }
function axe(m, w, dx, dz) { if (!dx && !dz) return; const r = K.rayonM, nx = m.x + dx, nz = m.z + dz; let y = m.y;
  for (const s of w.near(nx - r, nz - r, nx + r, nz + r)) { if (nx + r <= s.x0 || nx - r >= s.x1 || nz + r <= s.z0 || nz - r >= s.z1) continue; const t = World.top(s, nx, nz); if (y + m.h <= s.y0 || y + .02 >= t) continue;
    if (t - m.y <= K.marcheEscalier && (m.sol || m.vy <= 0) && w.free(nx, t + .01, nz, m.h, r - .02)) { y = Math.max(y, t); continue; }
    if (m.x + r > s.x0 && m.x - r < s.x1 && m.z + r > s.z0 && m.z - r < s.z1) { const o = World.top(s, m.x, m.z); if (y + .02 < o) { const px = Math.min(m.x + r - s.x0, s.x1 - m.x + r), pz = Math.min(m.z + r - s.z0, s.z1 - m.z + r); if (Math.sign(dx) * (m.x - (s.x0 + s.x1) / 2) > 0 || Math.sign(dz) * (m.z - (s.z0 + s.z1) / 2) > 0) continue; } }
    if (dx) { m.x = s.ramp ? m.x : dx > 0 ? Math.max(m.x, s.x0 - r) : Math.min(m.x, s.x1 + r); m.mn = [-Math.sign(dx), 0]; m.vx = 0; } else { m.z = s.ramp ? m.z : dz > 0 ? Math.max(m.z, s.z0 - r) : Math.min(m.z, s.z1 + r); m.mn = [0, -Math.sign(dz)]; m.vz = 0; } m.murT = t - m.y > 1 ? 0 : m.murT; return; }
  m.x = nx; m.z = nz; if (y > m.y) { m.y = y; m.vy = Math.max(0, m.vy); m.sol = true; } }
function franchir(m, w, wx, wz) { const l = len(wx, wz); if (l < .1) return false; const d = Math.abs(wx) > Math.abs(wz) ? [Math.sign(wx), 0] : [0, Math.sign(wz)], r = K.rayonM, px = m.x + d[0] * .8, pz = m.z + d[1] * .8; let top = -9;
  for (const s of w.near(px - .1, pz - .1, px + .1, pz + .1)) { if (s.ramp || px < s.x0 || px > s.x1 || pz < s.z0 || pz > s.z1) continue; if (s.y1 > m.y + .1 && s.y0 < m.y + 1.6) top = Math.max(top, s.y1); }
  const h = top - m.y; if (h < K.franchMinM || h > K.franchMaxM) return false; const b = [m.x + d[0] * 1.0, top, m.z + d[1] * 1.0]; if (!w.free(b[0], b[1] + .01, b[2], K.hautAccroupi, r - .04) || !w.free(m.x, m.y, m.z, h + K.hautAccroupi, r - .06)) return false;
  m.fr = { t: 0, a: [m.x, m.y, m.z], b, d, v: len(m.vx, m.vz) }; m.ev.push('franchit'); m.glisse = 0; return true; }
export const lancerDash = (m, dx, dz) => { const C = HEROS.Mue.tactique, l = len(dx, dz) || 1, v = C.distanceM / C.dureeS; m.dash = { x: dx / l * v, z: dz / l * v, t: C.dureeS, v0: Math.max(5, len(m.vx, m.vz)) }; m.fr = null; };
export const oeil = m => [m.x, m.y + (m.h - .16), m.z];
export const regard = (yaw, pitch) => [-Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch)];

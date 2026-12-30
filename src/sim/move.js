// Contrôleur de mouvement à pas fixe (1/60 s) : même code pour le joueur local, l'hôte et les bots.
// Aucune horloge ni hasard ici : mêmes entrées = même trajectoire, au bit près.
// Règles et réglages repris du prototype REYN de Celestin (course automatique, glissade à bascule, escalade, accroche, rebond).
import { MOUV as K, HEROS } from './data.js';
import { World } from './world.js';
export const PAS = 1 / 60;
const len = Math.hypot, borne = (v, a, b) => Math.max(a, Math.min(b, v));

export const newMove = (x = 0, y = 0, z = 0, yaw = 0) => ({
  x, y, z, vx: 0, vy: 0, vz: 0, yaw, pitch: 0, h: K.hautDebout, sol: true, accr: false, t: 0, ev: [],
  saut0: false, accr0: false, cle: 0, cle0: 0,
  // chronomètres : depuis le dernier saut, la demande de saut, la glissade, le contact mural, le dernier rebord
  tSaut: 9, tDem: 9, tGlisse: 9, murT: 9, tRebord: 9,
  glisse: 0, elan: 0, // glisse : 1 pendant la glissade ; elan : montée en vitesse du sprint, de 0 à 1
  mn: null, nMural: null, murN: 0, vMur: 0, bloqueMur: 0, reserve: K.grimpeS, accroche: K.accrocheS, grimpe: false,
  fr: null, dash: null, dbl: false, bunny: 0, pic: y, chute: 0, impact: 0, air: 0, solT: 0, dernierSol: -9,
});
export const defMods = () => ({ v: 1, air: 1, lourd: true, dbl: false, bunny: false, glace: false, racine: false });

export function stepMove(m, i, w, md) { // i : {av, dr, saut, accr, sprint, vise, yaw, pitch}
  const dt = PAS;
  m.t += dt; m.ev.length = 0; m.yaw = i.yaw; m.pitch = i.pitch;
  const presse = !!i.saut && !m.saut0, pAccr = !!i.accr && !m.accr0;
  m.saut0 = !!i.saut; m.accr0 = !!i.accr; m.grimpe = false;
  for (const k of ['tSaut', 'tDem', 'tGlisse', 'murT', 'tRebord']) m[k] += dt;
  if (presse) m.tDem = 0;
  m.bloqueMur = Math.max(0, m.bloqueMur - dt);

  // regard (fx, fz) et direction voulue (wx, wz), dans le plan du monde
  const fx = -Math.sin(m.yaw), fz = -Math.cos(m.yaw);
  let wx = fx * i.av - fz * i.dr, wz = fz * i.av + fx * i.dr;
  const wl = len(wx, wz), wish = wl > .01 && !md.racine ? 1 : 0;
  if (wish) { wx /= wl; wz /= wl; } else wx = wz = 0;
  m.cle = Math.sign(Math.round(i.dr * 4)) * 3 + Math.sign(Math.round(i.av * 4));

  if (m.fr) { franchir(m, i, md, pAccr); return m; }

  if (pAccr && !md.racine) { // une pression : glisser en courant, s'accroupir à l'arrêt, se relever sinon
    if (m.glisse) { m.glisse = 0; m.accr = false; }
    else if (m.sol && len(m.vx, m.vz) > K.glisseMin) lancerGlisse(m, md);
    else m.accr = !m.accr;
  }
  if (!m.sol && m.accr && !i.accr && !m.glisse) m.accr = false;
  if (m.sol && m.solT > HEROS.Mue.passif.grace) m.bunny = Math.max(0, m.bunny - dt * .4);

  const auSol = m.sol;
  if (m.dash) { // Le dash couvre exactement sa distance, même si sa durée tombe entre deux pas.
    const d = m.dash, fraction = Math.min(1, d.t / dt);
    m.vx = d.x * fraction; m.vz = d.z * fraction; m.vy = Math.max(0, m.vy * .2); d.t -= dt;
  } else if (m.sol) courir(m, i, w, md, wx, wz, wish, dt);
  else if (voler(m, i, w, md, wx, wz, wish, fx, fz, presse, dt)) return m;
  posture(m, w, dt);

  const sp = len(m.vx, m.vz);
  if (!m.dash && sp > K.vitesseMax) { m.vx *= K.vitesseMax / sp; m.vz *= K.vitesseMax / sp; }
  m.air = m.sol ? 0 : m.air + dt;

  // déplacement horizontal balayé par petits pas ; les faces touchées donnent la normale du mur
  const ax = m.vx, az = m.vz, n = Math.max(1, Math.ceil(len(ax, az) * dt / .17)); m.touche = null;
  for (let q = 0; q < n; q++) { axe(m, w, m.vx * dt / n, 0); axe(m, w, 0, m.vz * dt / n); }
  if (m.touche) { const l = len(...m.touche); if (m.murT > .2) m.vMur = len(ax, az); m.mn = [m.touche[0] / l, m.touche[1] / l]; m.murT = 0; }
  else if (m.mn) {
    const h = !auSol && w.ray(m.x, m.y + .9, m.z, -m.mn[0], 0, -m.mn[1], K.rayonM + .1);
    if (h && h.s.m !== 'air') m.murT = 0; else if (m.murT > K.murCoyoteS) m.mn = null;
  }
  if (m.dash && m.dash.t <= 0) { // Ne jamais rétablir une composante bloquée par la collision.
    const d = m.dash, k = Math.min(d.v0, 8) / (len(d.x, d.z) || 1);
    m.vx = m.vx ? d.x * k : 0; m.vz = m.vz ? d.z * k : 0; m.dash = null;
  }
  vertical(m, i, w, md, dt);
  if (m.y < -20) m.ev.push('vide');
  return m;
}

// ---------- posture
function posture(m, w, dt) {
  const but = m.accr || m.glisse ? K.hautAccroupi : K.hautDebout;
  if (but < m.h) m.h = Math.max(but, m.h - dt * 5);
  else if (but > m.h) { const h = Math.min(but, m.h + dt * 5); if (w.free(m.x, m.y, m.z, h, K.rayonM - .02)) m.h = h; else m.accr = true; }
}
function lancerGlisse(m, md) {
  const sp = len(m.vx, m.vz); let gain = 0;
  if (m.tRebord < K.parfaitS) { gain = K.glisseParfaite; m.ev.push('parfait'); } // glissade parfaite, juste après un rebord
  else if (m.tGlisse > K.glisseRechargeS) gain = borne(K.glisseMaxElan * (md.v > 1 ? 1.08 : 1) - sp, 0, K.glisseElan);
  const k = (sp + gain) / Math.max(sp, .1);
  m.vx *= k; m.vz *= k; m.glisse = 1; m.accr = true; m.tGlisse = 0; m.ev.push('glisse');
}

// ---------- au sol
function courir(m, i, w, md, wx, wz, wish, dt) {
  m.solT += dt; m.murN = 0; m.dbl = false; m.reserve = K.grimpeS; m.accroche = K.accrocheS;
  if (m.tDem < K.tamponSautS && !md.racine) return sauter(m, md, wish);
  if (m.glisse) {
    m.tGlisse = 0;
    const v0 = len(m.vx, m.vz), [nx, nz, ny] = pente(m, w);
    m.vx += nx * ny * K.gravite * dt * .9; m.vz += nz * ny * K.gravite * dt * .9;
    const descend = m.vx * nx + m.vz * nz > .3, k = Math.max(0, v0 - (descend ? .4 : K.glisseFrein) * dt) / Math.max(v0, .01);
    m.vx *= k; m.vz *= k;
    if (wish) { // on dirige sans jamais accélérer
      const a = len(m.vx, m.vz); m.vx += wx * K.glisseDirige * dt; m.vz += wz * K.glisseDirige * dt;
      const b = len(m.vx, m.vz); if (b > a) { m.vx *= a / b; m.vz *= a / b; }
    }
    if (len(m.vx, m.vz) < K.glisseFin) { m.glisse = 0; m.accr = !!i.accr; }
    return;
  }
  const devant = i.av > .1, court = i.sprint && devant && !m.accr && !i.vise;
  m.elan = court && wish ? Math.min(1, m.elan + dt / K.monteeSprintS) : Math.max(0, m.elan - dt * 5);
  let but = m.accr ? K.accroupi : i.vise ? K.vise : court ? K.marche + (K.sprint - K.marche) * m.elan * (2 - m.elan) : devant ? K.marche : K.cote;
  if (!m.accr && !i.vise || md.v < 1) but *= Math.min(K.bonusCourseMax, md.v * (md.bunny ? 1 + m.bunny : 1));
  if (!wish) but = 0;
  if (m.solT > K.graceSolS && !(m.bunny > 0 && m.solT <= HEROS.Mue.passif.fenetreS)) {
    const v = len(m.vx, m.vz), perte = Math.max(v, K.arret) * K.friction * dt * (v > K.sprint + .3 ? .55 : 1) * (md.glace ? .25 : 1), k = Math.max(0, v - perte) / Math.max(v, .001);
    m.vx *= k; m.vz *= k;
  }
  const manque = but - (m.vx * wx + m.vz * wz);
  if (manque > 0) { const a = Math.min(manque, K.accel * Math.max(but, 3) * dt * (md.glace ? .25 : 1)); m.vx += wx * a; m.vz += wz * a; }
}

// ---------- sauts
function decolle(m) { m.sol = false; m.tSaut = 0; m.tDem = 9; m.cle0 = m.cle; m.solT = 0; m.pic = m.y; }
function sauter(m, md, wish) {
  const P = HEROS.Mue.passif, sp = len(m.vx, m.vz);
  if (md.bunny && m.sol && m.t - m.dernierSol <= P.fenetreS && wish) {
    m.bunny = Math.min(P.max, m.bunny + P.pas);
    const v = K.sprint * Math.min(K.bonusCourseMax, (1 + m.bunny) * md.v);
    if (sp > 5 && sp < v) { m.vx *= v / sp; m.vz *= v / sp; }
  }
  m.vy = K.saut; decolle(m); m.air = K.coyoteS; m.nMural = null; m.ev.push('saut');
  if (m.glisse) { m.glisse = 0; m.accr = false; }
}
function second(m, wx, wz, wish) {
  m.vy = K.saut; m.dbl = true; decolle(m); m.ev.push('double');
  if (wish) { const v = Math.max(len(m.vx, m.vz), 5); m.vx = m.vx * .6 + wx * v * .4; m.vz = m.vz * .6 + wz * v * .4; }
}
// Rebond : l'élan le long du mur est gardé et en partie rendu ; chaque rebond sans toucher le sol pousse un peu moins.
function rebondir(m, wx, wz) {
  const n = m.mn, k = K.murPerte ** m.murN++, vn = m.vx * n[0] + m.vz * n[1];
  m.vx -= n[0] * vn; m.vz -= n[1] * vn;
  const v = len(m.vx, m.vz), r = borne((m.vMur || v) * .92 / Math.max(v, 2), 1, 1.25);
  if (v > 1) { m.vx *= r; m.vz *= r; }
  m.vx += n[0] * K.murPousse * k + wx * 1.6; m.vz += n[1] * K.murPousse * k + wz * 1.6;
  m.vy = Math.max(m.vy * .25, 0) + K.murHaut * k;
  decolle(m); m.murT = 9; m.nMural = n; m.mn = null; m.bloqueMur = .22; m.ev.push('mur');
}

// ---------- en l'air : renvoie vrai si un franchissement commence
function voler(m, i, w, md, wx, wz, wish, fx, fz, presse, dt) {
  m.solT = 0; if (len(m.vx, m.vz) > K.marche) m.elan = 1;
  if (!md.racine) {
    if (m.tDem < K.tamponSautS && m.air < K.coyoteS && m.tSaut > .3) { sauter(m, md, wish); return false; }
    if (m.tDem < K.tamponSautS && m.mn && m.murT < K.murCoyoteS && m.tSaut > K.murAttenteS) { rebondir(m, wx, wz); return false; }
    if (md.dbl && !m.dbl && presse) { second(m, wx, wz, wish); return false; }
  }
  m.vy = Math.max(-K.chuteMax, m.vy - K.gravite * (m.vy < 0 ? 1.12 : 1) * dt);
  if (wish) {
    if (m.cle !== m.cle0 && m.tSaut < K.airVirageS && len(m.vx, m.vz) > 2) { // changer de touche juste après un saut tourne l'élan
      const v = len(m.vx, m.vz), k = K.airVirage * (1 - m.tSaut / K.airVirageS * .5);
      m.vx += (wx * v - m.vx) * k; m.vz += (wz * v - m.vz) * k;
      const b = len(m.vx, m.vz); if (b > .1) { const g = Math.max(b, v * .93) / b; m.vx *= g; m.vz *= g; }
    }
    m.cle0 = m.cle;
    const p = K.airCap * md.air - (m.vx * wx + m.vz * wz);
    if (p > 0) { const a = Math.min(p, K.airAccel * md.air * dt); m.vx += wx * a; m.vz += wz * a; }
    if (Math.abs(i.dr) > .2) { // gauche ou droite : on se décale vraiment, sauf pour revenir sur le mur qu'on vient de quitter
      const s = Math.sign(i.dr), cx = -fz * s, cz = fx * s, q = K.airCote * md.air - (m.vx * cx + m.vz * cz), retour = m.nMural && m.tSaut < .45 && cx * m.nMural[0] + cz * m.nMural[1] < 0;
      if (q > 0 && !retour) { const a = Math.min(q, K.airCoteAccel * md.air * dt); m.vx += cx * a; m.vz += cz * a; }
    }
  } else m.cle0 = 0;
  if (i.av > .1 && m.tSaut > .08 && !md.racine) {
    if (rebord(m, w, fx, fz)) return true;
    const n = m.mn;
    if (n && m.murT < .1 && m.bloqueMur <= 0 && fx * n[0] + fz * n[1] < -.62) { // face au mur : grimper, puis rester accroché
      if (m.reserve > 0) { m.reserve -= dt; m.vy = Math.max(m.vy, K.grimpeV * (.35 + .65 * m.reserve / K.grimpeS)); m.grimpe = true; }
      else if (m.accroche > 0) { m.accroche -= dt; m.vy = Math.max(m.vy, -.5); m.grimpe = true; }
      if (m.grimpe) { m.vx *= 1 - 9 * dt; m.vz *= 1 - 9 * dt; m.pic = m.y; }
      m.vx -= n[0] * 3 * dt; m.vz -= n[1] * 3 * dt;
    }
  }
  if (i.av < -.1 && m.mn && m.murT < .1) m.bloqueMur = .4; // reculer lâche le mur
  return false;
}

// ---------- rebord et franchissement
function rebord(m, w, fx, fz) {
  let mur = null;
  for (const h of [.35, .8, 1.3, 1.7]) { const r = w.ray(m.x, m.y + h, m.z, fx, 0, fz, K.rayonM + .34); if (r && r.n && Math.abs(r.n[1]) < .3) { mur = r; break; } }
  if (!mur || mur.s.m === 'air') return false;
  const x = m.x + fx * (mur.t + .26), z = m.z + fz * (mur.t + .26), y0 = m.y + K.rebordMax + .02, r = K.rayonM - .04;
  const s = w.ray(x, y0, z, 0, -1, 0, K.rebordMax - K.rebordMin + .02);
  if (!s || !s.n || s.t <= 0 || s.n[1] < .7) return false;
  const y = y0 - s.t, dh = y - m.y;
  if (dh < K.rebordMin || !w.free(m.x, m.y, m.z, dh + K.hautAccroupi, K.rayonM - .06)) return false;
  // le corps est une boîte : on le pose en entier sur le rebord, sans l'enfoncer dans ce qui suit
  const debout = w.free(x, y + .01, z, K.hautDebout, r);
  if (!debout && !w.free(x, y + .01, z, K.hautAccroupi, r)) return false;
  m.fr = { t: 0, s: .16 + dh * .13, a: [m.x, m.y, m.z], b: [x, y + .01, z], d: [fx, fz], v: Math.max(len(m.vx, m.vz) * .85, 4.4), h: dh, bas: -9 };
  if (!debout) { m.accr = true; m.h = K.hautAccroupi; }
  m.glisse = 0; m.vx = m.vy = m.vz = 0; m.ev.push('franchit'); return true;
}
function franchir(m, i, md, pAccr) {
  const f = m.fr; f.t += PAS; if (pAccr) f.bas = f.t;
  const k = Math.min(1, f.t / f.s), up = Math.min(1, k / .72), av = Math.max(0, (k - .35) / .65);
  m.y = f.a[1] + (f.b[1] - f.a[1]) * (1 - (1 - up) ** 2.2);
  m.x = f.a[0] + (f.b[0] - f.a[0]) * av * av; m.z = f.a[2] + (f.b[2] - f.a[2]) * av * av; m.sol = false;
  if (k < 1) return;
  const v = i.av > .1 ? f.v : 1.5; m.fr = null; m.vx = f.d[0] * v; m.vz = f.d[1] * v; m.vy = 0;
  m.sol = true; m.solT = 0; m.tRebord = 0; m.elan = 1; m.tSaut = 9; m.mn = null; m.air = 0; m.dbl = false; m.pic = m.y; m.murN = 0; m.ev.push('haut');
  if (f.t - f.bas < K.parfaitS && v > 3) lancerGlisse(m, md);
}

// ---------- collisions
function vertical(m, i, w, md, dt) {
  const r = K.rayonM - .02, y0 = m.y, avant = m.sol;
  m.y += m.vy * dt;
  const g = w.ground(m.x, Math.max(y0, m.y), m.z, r, m.sol ? K.marcheEscalier : .12);
  if (m.vy <= 0 && (m.y <= g + 1e-4 || (avant && y0 - g < .42 && y0 - g > -K.marcheEscalier))) {
    m.y = g; const e = -m.vy; m.vy = 0; m.sol = true;
    if (!avant) atterrit(m, i, w, md, e);
    m.pic = g; return;
  }
  m.sol = false; m.pic = Math.max(m.pic, m.y);
  if (m.vy > 0 && !w.free(m.x, m.y, m.z, m.h, r)) { m.y = y0; m.vy = 0; }
}
function atterrit(m, i, w, md, e) { // e : vitesse de chute à l'impact
  m.dernierSol = m.t; m.chute = m.pic - m.y; m.impact = e; m.solT = 0; m.ev.push('atterrit');
  if (e > K.chuteLourdeV && md.lourd) { m.ev.push('lourd'); const k = Math.max(.45, 1 - (e - K.chuteLourdeV) * .06); m.vx *= k; m.vz *= k; }
  if (i.accr && !md.racine && !m.glisse && len(m.vx, m.vz) > K.glisseMin) lancerGlisse(m, md); // accroupi tenu : on glisse dès la réception
  const [nx, nz, ny] = pente(m, w); if (ny < .97 && m.vx * nx + m.vz * nz > 0) { m.vx += nx * e * .35; m.vz += nz * e * .35; }
}
function pente(m, w) { // normale du sol : [x, z, y]
  for (const s of w.near(m.x, m.z, m.x, m.z)) if (s.ramp && m.x > s.x0 && m.x < s.x1 && m.z > s.z0 && m.z < s.z1 && Math.abs(World.top(s, m.x, m.z) - m.y) < .3) {
    const k = (s.y1 - s.y0) / (s.axe === 'x' ? s.x1 - s.x0 : s.z1 - s.z0) * s.sens, l = len(1, k);
    return s.axe === 'x' ? [-k / l, 0, 1 / l] : [0, -k / l, 1 / l];
  }
  return [0, 0, 1];
}
function axe(m, w, dx, dz) {
  if (!dx && !dz) return;
  const r = K.rayonM, nx = m.x + dx, nz = m.z + dz; let y = m.y;
  for (const s of w.near(nx - r, nz - r, nx + r, nz + r)) {
    if (nx + r <= s.x0 || nx - r >= s.x1 || nz + r <= s.z0 || nz - r >= s.z1) continue;
    const t = World.top(s, nx, nz);
    if (y + m.h <= s.y0 || y + .02 >= t) continue;
    // marche, ou rampe effleurée en plein saut : on passe par-dessus sans perdre l'élan
    if ((m.sol || m.vy <= 0 ? t - m.y <= K.marcheEscalier : s.ramp && t - m.y <= .25) && w.free(nx, t + .01, nz, m.h, r - .02)) { y = Math.max(y, t); continue; }
    // déjà dedans : on laisse toujours sortir
    if (m.x + r > s.x0 && m.x - r < s.x1 && m.z + r > s.z0 && m.z - r < s.z1 && y + .02 < World.top(s, m.x, m.z)
      && (Math.sign(dx) * (m.x - (s.x0 + s.x1) / 2) > 0 || Math.sign(dz) * (m.z - (s.z0 + s.z1) / 2) > 0)) continue;
    if (s.m !== 'air' && t - m.y > .5) { m.touche ||= [0, 0]; m.touche[dx ? 0 : 1] = -Math.sign(dx || dz); }
    if (dx) { m.x = s.ramp ? m.x : dx > 0 ? Math.max(m.x, s.x0 - r) : Math.min(m.x, s.x1 + r); m.vx = 0; }
    else { m.z = s.ramp ? m.z : dz > 0 ? Math.max(m.z, s.z0 - r) : Math.min(m.z, s.z1 + r); m.vz = 0; }
    return;
  }
  m.x = nx; m.z = nz; if (y > m.y) { m.y = y; if (m.vy <= 0) { m.vy = 0; m.sol = true; } }
}

export const lancerDash = (m, dx, dz) => { const C = HEROS.Mue.tactique, l = len(dx, dz) || 1, v = C.distanceM / C.dureeS; m.dash = { x: dx / l * v, z: dz / l * v, t: C.dureeS, v0: Math.max(5, len(m.vx, m.vz)) }; m.fr = null; };
export const oeil = m => [m.x, m.y + (m.h - .16), m.z];
export const regard = (yaw, pitch) => [-Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch)];

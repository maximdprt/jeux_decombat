// Contrôleur de mouvement à pas fixe (1/60 s) : même code pour le joueur local, l'hôte et les bots.
// Aucune horloge ni hasard ici : mêmes entrées = même trajectoire, au bit près.
import { MOUV as K, HEROS } from './data.js';
import { World } from './world.js';
export const PAS = 1 / 60;
const len = Math.hypot, borne = (v, a, b) => Math.max(a, Math.min(b, v));

export const newMove = (x = 0, y = 0, z = 0, yaw = 0) => ({
  x, y, z, vx: 0, vy: 0, vz: 0, yaw, pitch: 0, h: K.hautDebout, sol: true, accr: false, t: 0, ev: [],
  glisse: 0, glisseCd: 0, coyote: 0, tampon: 0, saut0: false, accr0: false, tSaut: -9, tAccr: -9,
  // murs : dernière normale touchée, faces touchées, faces déjà utilisées, nombre de rebonds en l'air
  mn: null, mf: [], murT: 9, murDer: [], murN: 0, murTampon: 0, rebond: 0, choc: null,
  fr: null, dash: null, sg: 0, sgd: null, dbl: false, bunny: 0,
  pic: y, chute: 0, lourd: 0, air: 0, solT: 0, dernierSol: -9, wx: 0, wz: 0, tap: 0, tapCd: 0,
});
export const defMods = () => ({ v: 1, air: 1, lourd: true, dbl: false, bunny: false, glace: false, racine: false });

export function stepMove(m, i, w, md) { // i : {av, dr, saut, accr, sprint, yaw, pitch}
  const dt = PAS;
  m.t += dt; m.ev.length = 0; m.yaw = i.yaw; m.pitch = i.pitch;
  const presse = i.saut && !m.saut0, pAccr = i.accr && !m.accr0;
  m.saut0 = i.saut; m.accr0 = i.accr;
  for (const k of ['tampon', 'murTampon', 'glisseCd', 'lourd', 'rebond', 'sg', 'tap', 'tapCd']) m[k] = Math.max(0, m[k] - dt);
  m.murT += dt;
  if (presse) { m.tampon = K.tamponSautS; m.murTampon = K.murTamponS; m.tSaut = m.t; }
  if (pAccr) m.tAccr = m.t;

  // direction voulue, dans le plan du monde
  const s = Math.sin(m.yaw), c = Math.cos(m.yaw);
  let wx = -s * i.av + c * i.dr, wz = -c * i.av - s * i.dr;
  const wl = len(wx, wz);
  if (wl > 1e-3) { const k = 1 / Math.max(1, wl); wx *= k; wz *= k; } else wx = wz = 0;
  const wish = len(wx, wz);

  if (m.fr) { avancerFranch(m, md); suivreVoulu(m, wx, wz); return m; }
  if (!md.racine && m.sg > 0 && superGlide(m)) lancerSuperGlide(m, m.sgd);

  posture(m, i, w, md, pAccr);

  // vitesse visée au sol
  let vmax = (m.accr ? K.accroupi : i.sprint && i.av > .3 ? K.sprint : K.marche) * Math.min(K.bonusCourseMax, md.v * (md.bunny ? 1 + m.bunny : 1));
  if (m.lourd > 0) vmax *= K.receptionFacteur;
  if (md.racine) vmax = 0;
  m.coyote = m.sol ? K.coyoteS : Math.max(0, m.coyote - dt);
  m.solT = m.sol ? m.solT + dt : 0;
  if (m.sol && m.solT > HEROS.Mue.passif.grace) m.bunny = Math.max(0, m.bunny - dt * .4);

  // sauts : franchissement > sol > mur > second saut
  if (!md.racine) {
    if (!m.sol) sentirMurs(m, w, wx, wz);
    if ((m.tampon > 0 || (!m.sol && i.saut && i.av > .3 && m.vy < 3.5)) && i.av > .1 && franchir(m, w, wx, wz)) { m.tampon = m.murTampon = 0; return m; }
    if (m.tampon > 0 && m.coyote > 0) sauter(m, md, wish);
    else if (m.murTampon > 0 && !m.sol && m.air >= K.murAttenteS && m.murT <= K.murCoyoteS && m.murN < K.murMax && !m.dash) rebondir(m, wx, wz);
    else if (md.dbl && !m.dbl && presse && !m.sol) second(m, wx, wz, wish);
  }

  // accélérations
  if (m.dash) { // Le dash couvre exactement sa distance, même si sa durée tombe entre deux pas.
    const d = m.dash, fraction = Math.min(1, d.t / dt);
    m.vx = d.x * fraction; m.vz = d.z * fraction; m.vy = Math.max(0, m.vy * .2); d.t -= dt;
  } else if (m.sol && m.glisse > 0) glisser(m, w, wx, wz, dt);
  else if (m.sol) courir(m, wx, wz, vmax, md, dt);
  else if (wish > 0 && !md.racine && m.rebond <= 0) voler(m, wx, wz, wish, md, dt);
  suivreVoulu(m, wx, wz);

  const sp = len(m.vx, m.vz);
  if (!m.dash && sp > K.vitesseMax) { m.vx *= K.vitesseMax / sp; m.vz *= K.vitesseMax / sp; }
  if (!m.sol && !m.dash) m.vy = Math.max(-K.chuteMax, m.vy - K.gravite * dt);
  m.air = m.sol ? 0 : m.air + dt;

  // déplacement horizontal balayé par petits pas ; on retient l'élan d'avant l'impact
  const ax = m.vx, az = m.vz, n = Math.max(1, Math.ceil(len(ax, az) * dt / .2));
  for (let q = 0; q < n; q++) { axe(m, w, m.vx * dt / n, 0); axe(m, w, 0, m.vz * dt / n); }
  if ((m.vx !== ax || m.vz !== az) && !m.dash) { const v = len(ax, az); if (!m.choc || m.t - m.choc.t > .2 || v > len(m.choc.x, m.choc.z)) m.choc = { x: ax, z: az, t: m.t }; }
  if (m.dash && m.dash.t <= 0) { // Ne jamais rétablir une composante bloquée par la collision.
    const d = m.dash, k = Math.min(d.v0, 8) / (len(d.x, d.z) || 1);
    m.vx = m.vx ? d.x * k : 0; m.vz = m.vz ? d.z * k : 0; m.dash = null;
  }
  vertical(m, w, md, dt);
  if (m.y < -20) m.ev.push('vide');
  return m;
}

// ---------- posture, course, glissade, vol
function posture(m, i, w, md, pAccr) {
  const sp = len(m.vx, m.vz), recu = m.air > .1; // m.air n'est remis à zéro qu'au pas suivant la réception
  if (m.sol && i.accr && !md.racine && m.glisse <= 0 && sp >= K.glisseMin - .2 && (pAccr || recu)) {
    m.glisse = K.glisseMaxS;
    if (m.glisseCd <= 0) { // impulsion, seulement si la recharge est finie
      const b = Math.max(sp, Math.min(K.glisseBoost * Math.max(1, md.v), sp + K.glisseGainMax));
      m.vx *= b / sp; m.vz *= b / sp; m.glisseCd = K.glisseDelaiS;
    } else m.glisse *= .7;
    m.ev.push('glisse');
  }
  if (m.glisse > 0) { if (m.sol) m.glisse -= PAS; if (!i.accr || (m.sol && sp < K.glisseFin)) m.glisse = 0; }
  if (i.accr || m.glisse > 0) m.accr = true;
  else if (m.accr && w.free(m.x, m.y, m.z, K.hautDebout, K.rayonM - .02)) m.accr = false;
  m.h = m.accr ? K.hautAccroupi : K.hautDebout;
}
function courir(m, wx, wz, vmax, md, dt) {
  const sp = len(m.vx, m.vz), exces = sp > vmax + .3;
  if (exces && m.solT <= K.solGraceS && !m.lourd && vmax > 0) return; // un saut enchaîné garde son élan
  const acc = (md.glace ? 5 : exces ? K.freinExces : K.accelSol) * dt, ex = wx * vmax - m.vx, ez = wz * vmax - m.vz, k = Math.min(1, acc / (len(ex, ez) || 1));
  m.vx += ex * k; m.vz += ez * k;
}
function glisser(m, w, wx, wz, dt) {
  // La direction infléchit la glissade, sans rajouter une poussée à chaque pas.
  const [gx, gz, descente] = pente(m, w), monte = descente < 0;
  if (monte || len(m.vx, m.vz) < K.glisseDescenteMax) { m.vx += gx * K.glissePente * dt; m.vz += gz * K.glissePente * dt; }
  orienter(m, wx, wz, K.glisseVirage * dt);
  const v = len(m.vx, m.vz), frein = descente > .1 ? K.glisseFrein * .5 : K.glisseFrein + 3 * (1 - m.glisse / K.glisseMaxS), k = Math.max(0, v - frein * dt) / (v || 1);
  m.vx *= k; m.vz *= k;
  if (descente > .1 && m.glisse < .3) m.glisse = .3;
}
function voler(m, wx, wz, wish, md, dt) {
  // Impulsion limitée sur la composante souhaitée, puis virage sans gain d'énergie :
  // le plafond suit la vitesse d'entrée, un slide-jump garde son élan sans l'amplifier.
  const entree = len(m.vx, m.vz), proj = (m.vx * wx + m.vz * wz) / wish, plafond = entree < K.marche ? K.marche : K.airCap * md.air;
  const ajout = borne(plafond - proj, 0, K.airAccel * md.air * dt);
  m.vx += wx * ajout; m.vz += wz * ajout;
  const limite = Math.max(entree, K.marche), v = len(m.vx, m.vz);
  if (v > limite) { m.vx *= limite / v; m.vz *= limite / v; }
  // Tap-strafe : changer franchement de direction ouvre une courte fenêtre de virage serré.
  if (m.tapCd <= 0 && m.wx * wx + m.wz * wz < .6 * len(m.wx, m.wz) * wish + 1e-9) { m.tap = K.tapS; m.tapCd = K.tapDelaiS; }
  orienter(m, wx, wz, (m.tap > 0 ? K.tapVirage : K.airVirage) * md.air * dt);
}
function suivreVoulu(m, wx, wz) { m.wx = wx; m.wz = wz; }
// Rotation par composante tangentielle de la commande. Pas d'entrée = trajectoire balistique.
function orienter(m, wx, wz, pas) {
  const v = len(m.vx, m.vz);
  if (v < .1) return;
  const a = pas * (m.vx * wz - m.vz * wx) / v, c = Math.cos(a), s = Math.sin(a), x = m.vx;
  m.vx = x * c - m.vz * s; m.vz = x * s + m.vz * c;
}

// ---------- sauts
function sauter(m, md, wish) {
  const P = HEROS.Mue.passif, sp = len(m.vx, m.vz);
  if (md.bunny && m.sol && m.t - m.dernierSol <= P.fenetreS && wish > 0) {
    m.bunny = Math.min(P.max, m.bunny + P.pas);
    const v = K.sprint * Math.min(K.bonusCourseMax, (1 + m.bunny) * md.v);
    if (sp > 5 && sp < v && !m.lourd) { m.vx *= v / sp; m.vz *= v / sp; }
  }
  m.vy = K.saut; m.sol = false; m.coyote = 0; m.tampon = m.murTampon = 0; m.pic = m.y; m.ev.push('saut');
}
function second(m, wx, wz, wish) {
  m.vy = K.saut; m.dbl = true; m.tampon = m.murTampon = 0; m.pic = m.y; m.ev.push('double');
  if (wish) { const v = Math.max(len(m.vx, m.vz), 5); m.vx = m.vx * .6 + wx * v * .4; m.vz = m.vz * .6 + wz * v * .4; }
}
// Faces verticales à portée de main. Une face = [axe, sens, position] : deux caisses alignées font un seul mur.
const memeFace = (a, b) => a[0] === b[0] && a[1] === b[1] && Math.abs(a[2] - b[2]) < .35;
function sentirMurs(m, w, wx, wz) {
  const r = K.rayonM, p = K.murPorteeM, F = [];
  for (const s of w.near(m.x - r - p, m.z - r - p, m.x + r + p, m.z + r + p)) {
    if (s.m === 'air' || s.y0 > m.y + 1 || World.top(s, m.x, m.z) - m.y < K.murHautMinM) continue;
    const enX = m.x + r > s.x0 + .02 && m.x - r < s.x1 - .02, enZ = m.z + r > s.z0 + .02 && m.z - r < s.z1 - .02, ok = g => g > -.06 && g <= p;
    if (enZ && ok(s.x0 - m.x - r)) F.push([0, -1, s.x0]);
    if (enZ && ok(m.x - r - s.x1)) F.push([0, 1, s.x1]);
    if (enX && ok(s.z0 - m.z - r)) F.push([1, -1, s.z0]);
    if (enX && ok(m.z - r - s.z1)) F.push([1, 1, s.z1]);
  }
  const libres = F.filter(f => !m.murDer.some(d => memeFace(d, f)));
  if (!libres.length) return;
  // Au plus une face par axe ; entre deux murs face à face, on part du côté voulu.
  const choix = [0, 1].map(a => { const l = libres.filter(f => f[0] === a), v = a ? wz : wx; return l.find(f => f[1] * v > .2) || l[0]; }).filter(Boolean);
  const nx = choix.reduce((q, f) => q + (f[0] ? 0 : f[1]), 0), nz = choix.reduce((q, f) => q + (f[0] ? f[1] : 0), 0), l = len(nx, nz);
  m.mn = [nx / l, nz / l]; m.mf = choix; m.murT = 0;
}
// Rebond : l'élan le long du mur est conservé, celui perdu à l'impact est en partie rendu vers l'extérieur.
function rebondir(m, wx, wz) {
  const n = m.mn, choc = m.choc && m.t - m.choc.t <= K.murCoyoteS + .1 ? m.choc : null;
  let vx = m.vx, vz = m.vz;
  if (choc && len(choc.x, choc.z) > len(vx, vz)) { vx = choc.x; vz = choc.z; }
  const entree = len(vx, vz), vn = vx * n[0] + vz * n[1], wn = wx * n[0] + wz * n[1];
  const tx = vx - vn * n[0] + (wx - wn * n[0]) * K.murDirige, tz = vz - vn * n[1] + (wz - wn * n[1]) * K.murDirige;
  // plafond : l'élan d'entrée ou une vitesse de course. On garde d'abord la poussée minimale, puis l'élan le long du mur.
  const max = Math.max(entree, K.sprint), t = len(tx, tz), k = Math.min(1, Math.sqrt(max * max - K.murPousse ** 2) / (t || 1));
  const voulue = Math.max(vn, K.murPousse + Math.max(0, -vn) * K.murRend + Math.max(0, wn) * K.murDirige);
  const sortie = Math.min(voulue, Math.sqrt(max * max - (t * k) ** 2));
  m.vx = n[0] * sortie + tx * k; m.vz = n[1] * sortie + tz * k;
  m.vy = K.murSaut * K.murBaisse ** m.murN;
  m.murN++; m.murDer = m.mf; m.murT = 9; m.rebond = K.murBloqueS; m.choc = null; m.tampon = m.murTampon = 0; m.pic = m.y; m.ev.push('mur');
}

// ---------- franchissement et super glide
function franchir(m, w, wx, wz) {
  if (len(wx, wz) < .1) return false;
  const d = Math.abs(wx) > Math.abs(wz) ? [Math.sign(wx), 0] : [0, Math.sign(wz)], r = K.rayonM, px = m.x + d[0] * .8, pz = m.z + d[1] * .8;
  let top = -9;
  for (const s of w.near(px - .1, pz - .1, px + .1, pz + .1)) {
    if (s.ramp || px < s.x0 || px > s.x1 || pz < s.z0 || pz > s.z1) continue;
    if (s.y1 > m.y + .1 && s.y0 < m.y + 1.6) top = Math.max(top, s.y1);
  }
  const h = top - m.y;
  if (h < K.franchMinM || h > K.franchMaxM) return false;
  const b = [m.x + d[0], top, m.z + d[1]];
  if (!w.free(b[0], b[1] + .01, b[2], K.hautAccroupi, r - .04) || !w.free(m.x, m.y, m.z, h + K.hautAccroupi, r - .06)) return false;
  const choc = m.choc && m.t - m.choc.t < .25 ? m.choc : m, v = Math.max(0, (choc.vx ?? choc.x) * d[0] + (choc.vz ?? choc.z) * d[1]);
  m.fr = { t: 0, s: K.franchS * borne(.6 + (h - .5) * .7, .6, 1.15), a: [m.x, m.y, m.z], b, d, v: borne(v, K.franchSortie, K.sprint * 1.15) };
  m.ev.push('franchit'); m.glisse = 0; m.vy = 0; return true;
}
function avancerFranch(m, md) {
  const f = m.fr; f.t += PAS;
  const k = Math.min(1, f.t / f.s), up = Math.min(1, k * 1.7), av = Math.max(0, (k - .35) / .65);
  m.x = f.a[0] + (f.b[0] - f.a[0]) * av; m.z = f.a[2] + (f.b[2] - f.a[2]) * av; m.y = f.a[1] + (f.b[1] - f.a[1]) * (1 - (1 - up) ** 2); m.sol = false;
  const sg = !md.racine && f.s - f.t <= K.superGlideFenetreS && superGlide(m);
  if (k < 1 && !sg) return;
  m.fr = null; [m.x, m.y, m.z] = f.b; m.murDer = []; m.murN = 0; m.choc = null; m.air = 0; m.dbl = false;
  if (sg) lancerSuperGlide(m, f.d);
  else { m.vx = f.d[0] * f.v; m.vz = f.d[1] * f.v; m.vy = 0; m.sol = true; m.solT = 0; m.sg = K.superGlideApresS; m.sgd = f.d; }
  m.pic = m.y;
}
const superGlide = m => Math.abs(m.tSaut - m.tAccr) <= K.superGlideEcartS + 1e-9 && m.t - Math.max(m.tSaut, m.tAccr) < .02;
function lancerSuperGlide(m, d) {
  m.vx = d[0] * K.superGlideVitesse; m.vz = d[1] * K.superGlideVitesse; m.vy = K.superGlideSaut; m.sol = false; m.coyote = 0;
  m.glisse = K.glisseMaxS; m.glisseCd = K.glisseDelaiS; m.accr = true; m.h = K.hautAccroupi; m.tampon = m.murTampon = 0; m.sg = 0; m.ev.push('superglide');
}

// ---------- collisions
function vertical(m, w, md, dt) {
  const r = K.rayonM - .02, y0 = m.y, avant = m.sol;
  m.y += m.vy * dt;
  const g = w.ground(m.x, Math.max(y0, m.y), m.z, r, m.sol ? K.marcheEscalier : .12);
  if (m.vy <= 0 && (m.y <= g + 1e-4 || (avant && y0 - g < .42 && y0 - g > -K.marcheEscalier))) {
    m.y = g; if (!avant) atterrit(m, md);
    m.vy = 0; m.sol = true; m.murDer = []; m.murN = 0; m.murT = 9; m.rebond = 0; m.dbl = false; m.pic = g; return;
  }
  m.sol = false; m.pic = Math.max(m.pic, m.y);
  if (m.vy > 0 && !w.free(m.x, m.y, m.z, m.h, r)) { m.y = y0; m.vy = 0; }
}
function atterrit(m, md) {
  m.dernierSol = m.t; m.chute = m.pic - m.y; m.ev.push('atterrit');
  if (m.pic - m.y > K.chuteLourdeM && md.lourd && !m.accr) { m.ev.push('lourd'); m.lourd = K.receptionS; m.vx *= K.receptionFacteur; m.vz *= K.receptionFacteur; }
}
function pente(m, w) {
  for (const s of w.near(m.x, m.z, m.x, m.z)) if (s.ramp && m.x > s.x0 && m.x < s.x1 && m.z > s.z0 && m.z < s.z1 && Math.abs(World.top(s, m.x, m.z) - m.y) < .3) {
    const k = (s.y1 - s.y0) / (s.axe === 'x' ? s.x1 - s.x0 : s.z1 - s.z0) * s.sens;
    return s.axe === 'x' ? [-k, 0, m.vx * -k] : [0, -k, m.vz * -k];
  }
  return [0, 0, 0];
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
    if (dx) { m.x = s.ramp ? m.x : dx > 0 ? Math.max(m.x, s.x0 - r) : Math.min(m.x, s.x1 + r); m.vx = 0; }
    else { m.z = s.ramp ? m.z : dz > 0 ? Math.max(m.z, s.z0 - r) : Math.min(m.z, s.z1 + r); m.vz = 0; }
    return;
  }
  m.x = nx; m.z = nz; if (y > m.y) { m.y = y; if (m.vy <= 0) { m.vy = 0; m.sol = true; } }
}

export const lancerDash = (m, dx, dz) => { const C = HEROS.Mue.tactique, l = len(dx, dz) || 1, v = C.distanceM / C.dureeS; m.dash = { x: dx / l * v, z: dz / l * v, t: C.dureeS, v0: Math.max(5, len(m.vx, m.vz)) }; m.fr = null; };
export const oeil = m => [m.x, m.y + (m.h - .16), m.z];
export const regard = (yaw, pitch) => [-Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch)];

// Déplacements : relie le moteur « Legendary Movement » (licence MIT, voir src/mouvement/) au jeu. Aucune dépendance à l'affichage.
import { Vector3, Matrix4 } from 'three';
import { World } from './mouvement/world.js';
import { createPlayer, step, emptyInput, moveTo, stateName } from './mouvement/movement.js';
import { applyPreset, defaults, TICK, PRESETS } from './mouvement/params.js';
import { R } from './reglages.js';
export { TICK };
const U = .0254;
export const APEX = { ...defaults(), ...PRESETS['Apex-inspired'], jumpBufferTicks: 5, autoSprint: 0, mantleBoost: 0 };

/** Terrain fait de blocs convexes, en unités du moteur ; les questions du jeu se posent en mètres. */
export class Monde {
  constructor(blocs) { this.w = new World(blocs); this.extra = []; }
  /** geo : une boîte (BoxGeometry déjà placée) avec ses coins ; on en tire un bloc convexe à base horizontale */
  ajouter(geo, info) {
    const p = geo.attributes.position, pts = []; for (let i = 0; i < p.count; i++) pts.push([p.getX(i) / U, p.getY(i) / U, p.getZ(i) / U]);
    const faces = [], vu = new Set(); for (let i = 0; i < pts.length; i += 3) { const [a, b, c] = [pts[i], pts[i + 1], pts[i + 2]], u = b.map((x, k) => x - a[k]), v = c.map((x, k) => x - a[k]); let n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; const l = Math.hypot(...n); if (l < 1e-6) continue; n = n.map(x => x / l); const k = n.map(x => x.toFixed(2)).join(); if (vu.has(k)) continue; vu.add(k); faces.push({ n, d: n[0] * a[0] + n[1] * a[1] + n[2] * a[2] }); }
    const min = [0, 1, 2].map(k => Math.min(...pts.map(q => q[k]))), max = [0, 1, 2].map(k => Math.max(...pts.map(q => q[k])));
    for (let i = 0; i < 3; i++) for (const s of [-1, 1]) { const n = [0, 0, 0]; n[i] = s; if (!faces.some(f => f.n[0] * n[0] + f.n[1] * n[1] + f.n[2] * n[2] > .9999)) faces.push({ n, d: s > 0 ? max[i] : -min[i] }); }
    const e = { planes: faces, min, max, info, faces: [] }; this.w.brushes.push(e); this.extra.push(e); return e;
  }
  retirer(e) { for (const l of [this.w.brushes, this.extra]) { const i = l.indexOf(e); if (i >= 0) l.splice(i, 1); } }
  rayon(o, d, max) {
    const t = this.w.trace([o.x / U, o.y / U, o.z / U], [(o.x + d.x * max) / U, (o.y + d.y * max) / U, (o.z + d.z * max) / U]);
    if (t.fraction >= 1 || !t.normal) return null; const l = t.fraction * max;
    return { distance: l, point: new Vector3(o.x + d.x * l, o.y + d.y * l, o.z + d.z * l), face: { normal: new Vector3(...t.normal) }, info: t.brush?.info, matiere: t.brush?.kind };
  }
  libre(o, d, max) { return !this.rayon(o, d, max); }
}

export const entreesVides = () => ({ x: 0, z: 0, sprint: true, saut: false, bas: false, vise: false, lacet: 0, regard: 0, vif: 1 });

export class Joueur {
  constructor(monde, p = new Vector3()) {
    this.m = monde; this.p = p.clone(); this.v = new Vector3(); this.h = R.debout; this.s = createPlayer([p.x / U, p.y / U, p.z / U]); this.P = { ...APEX }; this.i = emptyInput(); this.dp = this.p.clone(); this.dv = new Vector3();
    Object.assign(this, { evts: [], sautAvant: false, xAvant: 0, zAvant: 0, glissant: false, ruee: null, saut2: 0, escalier: 0, mod: { vitesse: 1, air: 1, sansChute: false, bunny: false, saut2: 0, plafond: 1 } });
  }
  get vh() { return Math.hypot(this.v.x, this.v.z); }
  get sol() { return this.s.grounded; } set sol(x) { this.s.grounded = x; }
  get glisse() { return this.s.sliding && this.s.grounded; } set glisse(x) { this.s.sliding = x; }
  get accroupi() { return this.s.ducked; } set accroupi(x) { this.s.ducked = x; }
  get enGrimpe() { return !!this.s.climb; }
  get grimpette() { return this.s.mantle ? { t: this.s.mantle.t, duree: this.P.mantleTime } : null; } set grimpette(x) { if (!x) this.s.mantle = null; }
  get etat() { return stateName(this.s); }
  replacer(p) { this.p.copy(p); this.v.set(0, 0, 0); const n = createPlayer([p.x / U, p.y / U + .1, p.z / U]); n.tick = this.s.tick; this.s = n; this.dp.copy(this.p); this.dv.set(0, 0, 0); this.ruee = null; }

  /** un pas de simulation, toujours de TICK secondes */
  pas(e) {
    const s = this.s, P = this.P, i = this.i, m = this.mod, dt = TICK;
    if (this.p.distanceToSquared(this.dp) > 1e-8) moveTo(s, [this.p.x / U, this.p.y / U, this.p.z / U]);
    if (this.v.distanceToSquared(this.dv) > 1e-8) s.vel = [this.v.x / U, this.v.y / U, this.v.z / U];
    const k = (e.vif ?? 1) * m.vitesse, g = this.glissant;
    P.sprintSpeed = APEX.sprintSpeed * k; P.walkSpeed = APEX.walkSpeed * k * (e.vise ? e.marcheVise ?? R.vise : 1); P.crouchSpeed = APEX.crouchSpeed * k; P.slideBoost = APEX.slideBoost * k; P.slideBoostCap = APEX.slideBoostCap * k;
    P.groundAccel = g ? 250 : APEX.groundAccel; P.groundDecel = g ? 90 : APEX.groundDecel; P.airAccel = APEX.airAccel * m.air; P.airSpeedCap = APEX.airSpeedCap * m.air;
    P.jumpFatigue = m.bunny ? 0 : 1;
    this.saut2 = Math.max(0, this.saut2 - dt); P.airJumps = m.saut2 && this.saut2 <= 0 ? 1 : 0; if (!P.airJumps) s.airJumps = 0; else if (s.grounded) s.airJumps = 1;
    i.yaw = e.lacet; i.pitch = e.regard ?? 0; const l = Math.max(1, Math.hypot(e.x, e.z)); i.forward = e.z / l; i.side = e.x / l; i.jumpPressed = e.saut && !this.sautAvant; this.sautAvant = e.saut; i.crouch = e.bas; i.sprint = !!e.sprint && !e.vise;
    i.lurch = (e.x !== this.xAvant && e.x !== 0) || (e.z !== this.zAvant && e.z !== 0); this.xAvant = e.x; this.zAvant = e.z;
    const chuteAvant = s.vel[1]; const vx0 = s.vel[0], vz0 = s.vel[2];
    if (this.ruee) { const r = this.ruee; s.vel = [r.x / U, Math.max(s.vel[1], 0), r.z / U]; s.mantle = s.climb = s.wall = null; r.t -= dt; if (r.t <= 0) { const q = Math.hypot(r.x, r.z) || 1; s.vel = [r.x / q * r.apres / U, s.vel[1], r.z / q * r.apres / U]; this.ruee = null; } }
    step(s, i, P, this.m.w);
    const cap = (m.bunny ? 500 : 640) * Math.max(1, m.plafond) * 1.0, h = Math.hypot(s.vel[0], s.vel[2]); if (h > cap && !this.ruee) { s.vel[0] *= cap / h; s.vel[2] *= cap / h; }
    if (s.pos[1] < -400) { s.pos = [0, 200, 0]; s.vel = [0, 0, 0]; }
    this.p.set(s.pos[0] * U, s.pos[1] * U, s.pos[2] * U); this.v.set(s.vel[0] * U, s.vel[1] * U, s.vel[2] * U); this.dp.copy(this.p); this.dv.copy(this.v); this.h = s.ducked ? R.accroupi : R.debout;
    if (s.stepOffset) this.evts.push(['marche', s.stepOffset * U]);
    for (const q of s.events) {
      const n = q.type; if (n === 'land') this.evts.push(['atterrit', Math.abs(q.fall ?? chuteAvant) * U]); else if (n === 'jump' || n === 'slide jump' || n === 'slidehop' || n === 'climb jump') this.evts.push(['saut', 0]);
      else if (n === 'double jump') { this.saut2 = m.saut2; this.evts.push(['saut2', 0]); } else if (n === 'slide') this.evts.push(['glisse', 0]); else if (/bounce|wall kick|wall push|wall jump/.test(n)) { const x = s.vel[0] - vx0, z = s.vel[2] - vz0, l = Math.hypot(x, z) || 1; this.evts.push(['mural', { x: x / l, z: z / l }]); }; else if (n === 'mantle') this.evts.push(['rebord', 0]); else if (n === 'superglide') this.evts.push(['superglisse', 0]); else if (n === 'climb') this.evts.push(['grimpe', 0]);
    }
  }
}

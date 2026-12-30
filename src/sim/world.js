// Collisions : boîtes alignées + rampes, dans une grille spatiale. Utilisé par l'hôte, les clients et les bots.
const CELL = 4;
export class World {
  constructor(map) { this.map = map; this.grid = new Map(); this.big = []; this.dyn = []; this.solids = []; let i = 0;
    for (const b of map.boites) this.add({ ...b, id: i++, ramp: false }); for (const r of map.rampes) this.add({ ...r, id: i++, ramp: true }); }
  add(s) { this.solids.push(s); if ((s.x1 - s.x0) * (s.z1 - s.z0) > 900) { this.big.push(s); return; }
    for (let x = Math.floor(s.x0 / CELL); x <= Math.floor(s.x1 / CELL); x++) for (let z = Math.floor(s.z0 / CELL); z <= Math.floor(s.z1 / CELL); z++) { const k = x * 1000 + z; (this.grid.get(k) || this.grid.set(k, []).get(k)).push(s); } }
  near(x0, z0, x1, z1) { const o = this.big.concat(this.dyn), seen = new Set(); for (let x = Math.floor(x0 / CELL); x <= Math.floor(x1 / CELL); x++) for (let z = Math.floor(z0 / CELL); z <= Math.floor(z1 / CELL); z++) { const l = this.grid.get(x * 1000 + z); if (l) for (const s of l) if (!seen.has(s.id)) { seen.add(s.id); o.push(s); } } return o; }
  // hauteur haute du solide sous (x,z)
  static top(s, x, z) { if (!s.ramp) return s.y1; const t = s.axe === 'x' ? (Math.min(s.x1, Math.max(s.x0, x)) - s.x0) / (s.x1 - s.x0) : (Math.min(s.z1, Math.max(s.z0, z)) - s.z0) / (s.z1 - s.z0); return s.y0 + (s.y1 - s.y0) * (s.sens > 0 ? t : 1 - t); }
  // la boîte joueur est-elle libre ?
  free(x, y, z, h, r = .35, list) { for (const s of list || this.near(x - r, z - r, x + r, z + r)) { if (x + r <= s.x0 || x - r >= s.x1 || z + r <= s.z0 || z - r >= s.z1) continue; if (y + h <= s.y0 || y + .02 >= World.top(s, x, z)) continue; return false; } return true; }
  ground(x, y, z, r = .33, up = .45) { let g = -50; for (const s of this.near(x - r, z - r, x + r, z + r)) { if (x + r <= s.x0 || x - r >= s.x1 || z + r <= s.z0 || z - r >= s.z1) continue; const t = World.top(s, x, z); if (t <= y + up && t > g) g = t; } return g; }
  // lancer de rayon : {t, n:[x,y,z], s}
  ray(ox, oy, oz, dx, dy, dz, max, opt = {}) {
    let best = null; const seen = new Set(), test = s => {
      if (seen.has(s.id) || s === opt.sauf || (opt.statique && s.dyn) || (opt.vue && s.verre)) return; seen.add(s.id);
      let t0 = 0, t1 = best ? best.t : max, n = null; const ax = [[ox, dx, s.x0, s.x1, 0], [oy, dy, s.y0, s.y1, 1], [oz, dz, s.z0, s.z1, 2]];
      for (const [o, d, a, b, i] of ax) { if (Math.abs(d) < 1e-9) { if (o < a || o > b) return; continue; } let u = (a - o) / d, v = (b - o) / d, sg = -1; if (u > v) { [u, v] = [v, u]; sg = 1; } if (u > t0) { t0 = u; n = [0, 0, 0]; n[i] = sg; } if (v < t1) t1 = v; if (t0 > t1) return; }
      if (s.ramp) { const L = s.axe === 'x' ? s.x1 - s.x0 : s.z1 - s.z0, H = s.y1 - s.y0, k = H / L * s.sens, l = Math.hypot(1, k), N = s.axe === 'x' ? [-k / l, 1 / l, 0] : [0, 1 / l, -k / l], b0 = s.axe === 'x' ? [s.sens > 0 ? s.x0 : s.x1, s.y0, 0] : [0, s.y0, s.sens > 0 ? s.z0 : s.z1];
        const dist = N[0] * (ox - b0[0]) + N[1] * (oy - b0[1]) + N[2] * (oz - b0[2]), dn = N[0] * dx + N[1] * dy + N[2] * dz;
        if (Math.abs(dn) < 1e-9) { if (dist > 0) return; } else { const t = -dist / dn; if (dn < 0) { if (t > t0) { t0 = t; n = N; } } else if (t < t1) t1 = t; } if (t0 > t1) return; }
      if (!n) return; if (!best || t0 < best.t) best = { t: t0, n, s };
    };
    for (const s of this.big) test(s); for (const s of this.dyn) test(s);
    // parcours de la grille
    let cx = Math.floor(ox / CELL), cz = Math.floor(oz / CELL); const sx = Math.sign(dx), sz = Math.sign(dz); let tx = sx ? ((cx + (sx > 0 ? 1 : 0)) * CELL - ox) / dx : 1e9, tz = sz ? ((cz + (sz > 0 ? 1 : 0)) * CELL - oz) / dz : 1e9; const ddx = sx ? CELL / Math.abs(dx) : 1e9, ddz = sz ? CELL / Math.abs(dz) : 1e9;
    for (let i = 0, t = 0; i < 160 && t <= (best ? best.t : max); i++) { const l = this.grid.get(cx * 1000 + cz); if (l) for (const s of l) test(s); if (tx < tz) { t = tx; tx += ddx; cx += sx; } else { t = tz; tz += ddz; cz += sz; } }
    return best && best.t <= max ? best : null;
  }
  clear(a, b, opt) { const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(...d) || 1e-6; return !this.ray(a[0], a[1], a[2], d[0] / l, d[1] / l, d[2] / l, l - .02, opt); }
}
// Rivet : cherche deux appuis opposés autour du point visé
export function trouverPassage(world, o, d, cfg) {
  const h = world.ray(...o, ...d, cfg.porteeM); let p = h ? [o[0] + d[0] * (h.t - .15), 0, o[2] + d[2] * (h.t - .15)] : [o[0] + d[0] * cfg.porteeM * .7, 0, o[2] + d[2] * cfg.porteeM * .7];
  const y = world.ground(p[0], o[1], p[2], .2, .1); if (y < o[1] - 4.5 || y > o[1]) return null; p[1] = y; let best = null;
  for (const axe of ['x', 'z']) { const u = axe === 'x' ? [1, 0, 0] : [0, 0, 1], A = [], B = []; let ok = true;
    for (const yy of [.35, 1.1, 1.9]) { const a = world.ray(p[0], y + yy, p[2], u[0], 0, u[2], cfg.ecartMax, { statique: true }), b = world.ray(p[0], y + yy, p[2], -u[0], 0, -u[2], cfg.ecartMax, { statique: true }); if (!a || !b || a.s.ramp || b.s.ramp) { ok = false; break; } A.push(a.t); B.push(b.t); }
    if (!ok) continue; const a = Math.min(...A), b = Math.min(...B), w = a + b; if (w < cfg.ecartMin || w > cfg.ecartMax || Math.max(...A) - a > .3 || Math.max(...B) - b > .3) continue; if (best && best.w < w) continue;
    const c = (axe === 'x' ? p[0] : p[2]) + (a - b) / 2, e = .25; best = { w, axe, y, box: axe === 'x' ? { x0: c - w / 2, x1: c + w / 2, z0: p[2] - e, z1: p[2] + e } : { z0: c - w / 2, z1: c + w / 2, x0: p[0] - e, x1: p[0] + e } }; Object.assign(best.box, { y0: y, y1: y + cfg.hautM }); }
  return best;
}
// point de pose au sol sous le regard
export function poseSol(world, o, d, portee) { const h = world.ray(...o, ...d, portee + 2); let t = h ? Math.max(.4, h.t - .3) : portee; t = Math.min(t, portee); const x = o[0] + d[0] * t, z = o[2] + d[2] * t, y = world.ground(x, o[1] + d[1] * t + .4, z, .15, .2); if (y < -10 || !world.free(x, y + .05, z, 1.2, .2)) return null; return [x, y, z]; }

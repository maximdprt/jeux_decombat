const ALPHA = 'ABCDEFGHJKLMNPQRSTUVWXYZ';
export const nouveauCode = () => Array.from(crypto.getRandomValues(new Uint8Array(5)), b => ALPHA[b % ALPHA.length]).join('');
export const nettoyer = s => { const m = /[?&]duel=([a-z]{5})/i.exec(s); return (m ? m[1] : s).toUpperCase().replace(/[^A-Z]/g, '').slice(0, 5); };
/** positions de l'autre joueur, rejouées avec un léger retard pour rester fluides */
export class Suivi {
  constructor() { this.f = []; this.dec = null; }
  vider() { this.f = []; this.dec = null; }
  recevoir(d, t = performance.now()) { const x = t - d.t; this.dec = this.dec === null || Math.abs(x - this.dec) > 1500 ? x : x < this.dec ? x : this.dec + (x - this.dec) * .004; if (this.f.length && Math.abs(d.t - this.f.at(-1).t) > 5000) this.f = []; let i = this.f.length; while (i && this.f[i - 1].t > d.t) i--; this.f.splice(i, 0, d); if (this.f.length > 40) this.f.shift(); }
  lire(t = performance.now(), retard = 95) {
    const f = this.f; if (!f.length) return null; const q = t - this.dec - retard; if (q <= f[0].t) return { ...f[0] }; const z = f.at(-1);
    if (q >= z.t) { const a = Math.min(.12, (q - z.t) / 1000); return { ...z, p: [z.p[0] + z.v[0] * a, z.p[1] + (z.s ? 0 : z.v[1] * a), z.p[2] + z.v[2] * a] }; }
    let i = f.length - 1; while (f[i - 1].t > q) i--; const a = f[i - 1], b = f[i], u = (q - a.t) / Math.max(1, b.t - a.t), m = (x, y) => x + (y - x) * u, saut = Math.hypot(b.p[0] - a.p[0], b.p[2] - a.p[2]) > 4;
    const dl = ((b.l - a.l + Math.PI * 3) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2) - Math.PI; return { ...(u > .5 ? b : a), p: saut ? b.p : a.p.map((x, k) => m(x, b.p[k])), v: a.v.map((x, k) => m(x, b.v[k])), l: a.l + dl * u, r: m(a.r, b.r) };
  }
}

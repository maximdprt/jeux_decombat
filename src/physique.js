// Déplacements. Aucune dépendance à l'affichage : ce fichier tourne aussi dans les tests.
import { Vector3, Box3, Line3, Matrix4, Ray, DoubleSide } from 'three';
import { MeshBVH } from 'three-mesh-bvh';
import { R } from './reglages.js';

const v1 = new Vector3(), v2 = new Vector3(), v3 = new Vector3(), seg = new Line3(), bte = new Box3(), rai = new Ray();
const BAS = new Vector3(0, -1, 0);

export class Monde {
  constructor(geometrie) { this.geo = geometrie; this.bvh = new MeshBVH(geometrie); }
  extra = [];
  ajouter(geo, info) { const e = { geo, bvh: new MeshBVH(geo), info }; this.extra.push(e); return e; }
  retirer(e) { const i = this.extra.indexOf(e); if (i >= 0) this.extra.splice(i, 1); }
  rayon(o, d, max) { rai.origin.copy(o); rai.direction.copy(d); let h = this.bvh.raycastFirst(rai, DoubleSide); for (const e of this.extra) { const q = e.bvh.raycastFirst(rai, DoubleSide); if (q && (!h || q.distance < h.distance)) { h = q; h.info = e.info; } } return h && h.distance <= max ? h : null; }
  libre(o, d, max) { return !this.rayon(o, d, max); }
  /** repousse la capsule hors des murs ; donne les normales touchées */
  repousser(p, h, contacts) {
    const r = R.rayon; seg.start.set(p.x, p.y + r, p.z); seg.end.set(p.x, p.y + h - r, p.z);
    bte.makeEmpty().expandByPoint(seg.start).expandByPoint(seg.end); bte.min.addScalar(-r); bte.max.addScalar(r);
    for (const w of this.extra.length ? [this, ...this.extra] : [this]) w.bvh.shapecast({
      intersectsBounds: b => b.intersectsBox(bte),
      intersectsTriangle: t => {
        const d = t.closestPointToSegment(seg, v1, v2);
        if (d < r) {
          const n = v3.copy(v2).sub(v1); if (n.lengthSq() < 1e-10) return; n.normalize();
          seg.start.addScaledVector(n, r - d); seg.end.addScaledVector(n, r - d);
          contacts?.push(n.clone());
        }
      },
    });
    p.set(seg.start.x, seg.start.y - r, seg.start.z);
  }
  place(p, h) { const c = [], q = p.clone(); this.repousser(q, h, c); return q.distanceToSquared(p) < 4e-4; }
}

export const entreesVides = () => ({ x: 0, z: 0, sprint: true, saut: false, bas: false, vise: false, lacet: 0, vif: 1 });

export class Joueur {
  constructor(monde, p = new Vector3()) {
    this.m = monde; this.p = p.clone(); this.v = new Vector3(); this.h = R.debout;
    Object.assign(this, { sol: false, nSol: new Vector3(0, 1, 0), accroupi: false, glisse: false, mur: null, etat: 'sol', tSol: 0, tAir: 0, tSaut: 9, tDemandeSaut: 9,
      tGlisse: 9, tMur: 9, reserve: R.grimpeTemps, accroche: R.accroche, sautsMur: 0, elan: 0, grimpette: null, tRebord: 9, basAvant: false, sautAvant: false, xzAvant: 0, evts: [], bloqueMur: 0, tapeBas: false, dernierMur: null, glissant: false, ruee: null, saut2: 0,
      mod: { vitesse: 1, air: 1, sansChute: false, bunny: false, saut2: 0, plafond: 1 } });
  }
  get vh() { return Math.hypot(this.v.x, this.v.z); }
  dire(n, d) { this.evts.push([n, d]); }

  pas(e, dt) {
    this.vif = e.vif ?? 1; this.cle = Math.sign(e.x) * 3 + Math.sign(e.z);
    const sx = -Math.sin(e.lacet), sz = -Math.cos(e.lacet);                 // avant
    const wx = sx * e.z - sz * e.x, wz = sz * e.z + sx * e.x, l = Math.hypot(wx, wz);
    const dir = l > .01 ? new Vector3(wx / l, 0, wz / l) : new Vector3();
    const avant = new Vector3(sx, 0, sz);
    const appuiSaut = e.saut && !this.sautAvant, appuiBas = e.bas && !this.basAvant;
    this.sautAvant = e.saut; this.basAvant = e.bas;
    for (const k of ['tSaut', 'tDemandeSaut', 'tGlisse', 'tMur', 'tRebord']) this[k] += dt;
    if (appuiSaut) this.tDemandeSaut = 0;
    this.bloqueMur = Math.max(0, this.bloqueMur - dt);

    this.saut2 = Math.max(0, this.saut2 - dt);
    if (this.ruee) { const q = this.ruee; q.t -= dt; this.v.x = q.x; this.v.z = q.z; this.v.y = Math.max(this.v.y, 0) * .5; this.deplacer(dt, this.sol, dir); if (q.t <= 0) { const k = q.apres / Math.max(this.vh, .1); if (k < 1) { this.v.x *= k; this.v.z *= k; } this.ruee = null; } return; }
    if (this.grimpette) return this.franchir(e, dt, appuiBas);

    // --- s'accroupir / glisser
    if (appuiBas) {
      if (this.glisse) { this.glisse = false; this.accroupi = false; this.tapeBas = false; }        // rappuyer relève
      else if (this.sol && this.vh > R.glisseMin) this.lancerGlisse();
      else if (this.accroupi) { this.accroupi = false; }
      else { this.accroupi = true; this.tapeBas = true; }
    }
    if (!this.sol && this.accroupi && !e.bas && !this.glisse) this.accroupi = false;

    const etaitSol = this.sol;
    if (this.sol) this.auSol(dir, e, dt); else this.enLair(dir, avant, e, dt);
    const hVoulu = this.accroupi || this.glisse ? R.accroupi : R.debout;
    if (hVoulu < this.h) this.h = Math.max(hVoulu, this.h - dt * 5);
    else if (hVoulu > this.h) { const n = Math.min(hVoulu, this.h + dt * 5); if (this.m.libre(v1.set(this.p.x, this.p.y + this.h - .1, this.p.z).clone(), new Vector3(0, 1, 0), n - this.h + .14)) this.h = n; else { this.accroupi = true; } }

    const lim = this.vh, max = (this.mod.bunny ? R.vitesseBunny : R.vitesseMax) * this.mod.plafond; if (lim > max) { this.v.x *= max / lim; this.v.z *= max / lim; }
    this.deplacer(dt, etaitSol, dir);
    this.etat = this.sol ? (this.glisse ? 'glisse' : 'sol') : this.mur && this.enGrimpe ? 'mur' : 'air';
  }

  lancerGlisse() {
    const v = this.vh; let elan = 0;
    if (this.tGlisse > R.glisseRecharge) elan = Math.max(0, Math.min(R.glisseElan, R.glisseMaxElan * (this.vif > 1 ? 1.08 : 1) - v));
    const k = (v + elan) / Math.max(v, .1); this.v.x *= k; this.v.z *= k;
    this.glisse = true; this.accroupi = true; this.tapeBas = false; this.tGlisse = 0; this.dire('glisse', v);
  }

  auSol(dir, e, dt) {
    this.tSol += dt; this.tAir = 0; this.sautsMur = 0; this.dernierMur = null; this.reserve = R.grimpeTemps; this.accroche = R.accroche;
    if (this.tDemandeSaut < R.tampon) return this.sauter();
    const n = this.nSol;
    if (this.glisse) {
      this.tGlisse = 0; const v = this.vh;
      // la pente porte la glissade
      this.v.x += n.x * n.y * R.gravite * dt * .9; this.v.z += n.z * n.y * R.gravite * dt * .9;
      const descend = (this.v.x * n.x + this.v.z * n.z) > .3;
      const frein = Math.max(0, v - (descend ? .4 : R.glisseFrein) * dt) / Math.max(v, .01); this.v.x *= frein; this.v.z *= frein;
      if (dir.lengthSq()) {                                                     // on dirige sans gagner de vitesse
        const a = this.vh; this.v.x += dir.x * R.glisseDirige * dt; this.v.z += dir.z * R.glisseDirige * dt;
        const b = this.vh; if (b > a) { this.v.x *= a / b; this.v.z *= a / b; }
      }
      if (this.vh < R.glisseFin) { this.glisse = false; this.accroupi = e.bas; }
      return;
    }
    const enAvant = e.z > .1, court = e.sprint && enAvant && !this.accroupi && !e.vise;
    this.elan = court && dir.lengthSq() ? Math.min(1, this.elan + dt / R.monteeSprint) : Math.max(0, this.elan - dt * 5);
    let voulu = this.accroupi ? R.bas : e.vise ? R.vise : court ? R.marche + (R.sprint - R.marche) * (this.elan * (2 - this.elan)) : enAvant ? R.marche : R.cote;
    if (!this.accroupi && !e.vise) voulu *= e.vif ?? 1; voulu *= this.mod.vitesse;
    if (!dir.lengthSq()) voulu = 0;
    if (this.tSol > R.graceSol) {                                              // petit délai : enchaîner les sauts garde l'élan
      const v = this.vh; const p = Math.max(v, R.arret) * R.friction * dt * (v > R.sprint + .3 ? .6 : 1) * (this.glissant ? .06 : 1);
      const k = Math.max(0, v - p) / Math.max(v, .001); this.v.x *= k; this.v.z *= k;
    }
    const d = voulu - (this.v.x * dir.x + this.v.z * dir.z);
    if (d > 0) { const a = Math.min(d, R.accel * Math.max(voulu, 3) * dt * (this.glissant ? .10 : 1)); this.v.x += dir.x * a; this.v.z += dir.z * a; }
  }

  sauter() {
    if (this.mod.bunny && this.tSol < R.enchaine && this.vh > 5) { const k = Math.min(R.vitesseBunny, this.vh + R.gainBunny) / this.vh; if (k > 1) { this.v.x *= k; this.v.z *= k; } this.dire('bunny'); }        // Mue : enchaîner les sauts fait accélérer
    else if (this.tSol < R.enchaine && this.vh > 9) { this.v.x *= .97; this.v.z *= .97; }
    this.v.y = R.saut; this.sol = false; this.xzAvant = this.cle; this.nMural = null; this.tSaut = 0; this.tDemandeSaut = 9; this.tAir = R.coyote; this.dire('saut', this.glisse);
    if (this.glisse) { this.glisse = false; this.accroupi = false; }
  }

  enLair(dir, avant, e, dt) {
    this.tAir += dt; this.tSol = 0; this.enGrimpe = false; this.elan = this.vh > R.marche ? 1 : this.elan;
    if (this.tDemandeSaut < R.tampon && this.tAir < R.coyote && this.tSaut > .3) return this.sauter();
    // wall-jump : dos ou face au mur, tant qu'on vient de le toucher
    if (this.tDemandeSaut < R.tampon && this.mur && this.tMur < R.murFenetre && this.tSaut > .12 && !this.memeMur()) return this.sautMural(dir);
    if (this.tDemandeSaut < dt * 1.5 && this.mod.saut2 && this.saut2 <= 0 && this.tSaut > .18) { this.saut2 = this.mod.saut2; this.v.y = R.saut * .98; this.tSaut = 0; this.tDemandeSaut = 9; if (dir.lengthSq()) { const v = Math.max(this.vh, 5); this.v.x += (dir.x * v - this.v.x) * .7; this.v.z += (dir.z * v - this.v.z) * .7; } this.xzAvant = this.cle; this.dire('saut2'); return; }
    const g = R.gravite * (this.v.y < 0 ? 1.12 : 1); this.v.y = Math.max(-38, this.v.y - g * dt);
    if (dir.lengthSq()) {
      // une nouvelle touche juste après le saut fait tourner la trajectoire, comme un virage sec
      const cle = this.cle;
      if (cle !== this.xzAvant && this.tSaut < R.airVirageDuree && this.vh > 2) {
        const s = this.vh, k = R.airVirage * (1 - this.tSaut / R.airVirageDuree * .5);
        this.v.x += (dir.x * s - this.v.x) * k; this.v.z += (dir.z * s - this.v.z) * k;
        const b = this.vh; if (b > .1) { const c = Math.max(b, s * .93) / b; this.v.x *= c; this.v.z *= c; }
      }
      this.xzAvant = cle;
      const d = R.airCap * this.mod.air - (this.v.x * dir.x + this.v.z * dir.z);
      if (d > 0) { const a = Math.min(d, R.airAccel * dt); this.v.x += dir.x * a; this.v.z += dir.z * a; }
      if (e.x) {                                                                // les pas de côté gardent un vrai effet en l'air
        const s = Math.sign(e.x), rx = -avant.z * s, rz = avant.x * s, w = R.airCote * this.mod.air - (this.v.x * rx + this.v.z * rz);
        const contre = this.nMural && this.tSaut < .45 && rx * this.nMural.x + rz * this.nMural.z < 0;   // laisse partir le wall-jump
        if (w > 0 && !contre) { const a = Math.min(w, R.airCoteAccel * this.mod.air * dt); this.v.x += rx * a; this.v.z += rz * a; }
      }
    } else this.xzAvant = 0;
    // rebord, escalade, accroche
    if (e.z > .1 && this.tSaut > .08) {
      if (this.chercherRebord(avant, R.rebordMax, .3)) return;
      const n = this.mur;
      if (n && this.tMur < .1 && this.bloqueMur <= 0 && avant.dot(n) < -.62) {
        if (this.reserve > 0) {
          this.enGrimpe = true; this.reserve -= dt; const k = this.reserve / R.grimpeTemps;
          this.v.y = Math.max(this.v.y, R.grimpe * (.35 + .65 * k)); this.v.x *= 1 - 9 * dt; this.v.z *= 1 - 9 * dt;
        } else if (this.accroche > 0) {
          this.enGrimpe = true; this.accroche -= dt; this.v.y = Math.max(this.v.y, -.5); this.v.x *= 1 - 9 * dt; this.v.z *= 1 - 9 * dt;
        }
        this.v.x -= n.x * 3 * dt; this.v.z -= n.z * 3 * dt;
      }
    }
    if (e.z < -.1 && this.mur && this.tMur < .1) this.bloqueMur = .4;
  }

  /** vrai tant qu'on est sur le mur du dernier rebond : il faut en toucher un autre, ou le sol */
  memeMur() { const m = this.dernierMur; return !!m && m.n.dot(this.mur) > .8 && Math.abs((this.p.x - m.p.x) * m.n.x + (this.p.z - m.p.z) * m.n.z) < 1.1; }

  sautMural(dir) {
    const n = this.mur, k = Math.pow(R.murPerte, this.sautsMur++);
    const dn = this.v.x * n.x + this.v.z * n.z; this.v.x -= n.x * dn; this.v.z -= n.z * dn;     // garde la vitesse le long du mur
    const entree = this.vEntreeMur ?? this.vh, garde = Math.min(1.15, Math.max(1, entree * .85 / Math.max(this.vh, 2))); this.dernierMur = { n: n.clone(), p: this.p.clone() };
    if (this.vh > 1) { this.v.x *= garde; this.v.z *= garde; }
    this.v.x += n.x * R.murPousse * k + dir.x * 1.6; this.v.z += n.z * R.murPousse * k + dir.z * 1.6;
    this.v.y = Math.max(this.v.y * .25, 0) + R.murHaut * k;
    this.tSaut = 0; this.tDemandeSaut = 9; this.tMur = 9; this.mur = null; this.bloqueMur = .22; this.xzAvant = this.cle; this.nMural = n.clone(); this.dire('mural', this.nMural);
  }

  chercherRebord(avant, hMax, hMin) {
    const o = new Vector3(), d = R.rayon + .34;
    // un mur devant, à hauteur de genou, de ventre ou de tête
    let touche = null; for (const y of [.35, .8, 1.3, 1.7]) { const t = this.m.rayon(o.set(this.p.x, this.p.y + y, this.p.z), avant, d); if (t && Math.abs(t.face.normal.y) < .3) { touche = t; break; } }
    if (!touche) return false;
    const px = this.p.x + avant.x * (touche.distance + .26), pz = this.p.z + avant.z * (touche.distance + .26);
    const haut = this.p.y + hMax + .02, t = this.m.rayon(o.set(px, haut, pz), BAS, hMax - hMin + .02);
    if (!t || Math.abs(t.face.normal.y) < .7) return false;
    const y = haut - t.distance;
    if (y - this.p.y < hMin || !this.m.libre(o.set(this.p.x, this.p.y + 1, this.p.z), new Vector3(0, 1, 0), Math.max(.1, y - this.p.y + .3))) return false;
    const but = new Vector3(px, y + .01, pz); const bas = !this.m.place(but, R.debout);
    if (bas && !this.m.place(but, R.accroupi)) return false;
    const dh = y - this.p.y;
    this.grimpette = { de: this.p.clone(), a: but, t: 0, duree: .16 + dh * .13, v: Math.max(this.vh * .85, 4.4), dir: avant.clone(), dh };
    if (bas) { this.accroupi = true; this.h = R.accroupi; }
    this.glisse = false; this.v.set(0, 0, 0); this.dire('rebord', dh); return true;
  }

  franchir(e, dt, appuiBas) {
    const g = this.grimpette; g.t += dt; const k = Math.min(1, g.t / g.duree);
    void appuiBas;
    const ky = Math.min(1, k / .72), kx = Math.max(0, (k - .35) / .65);         // d'abord on se hisse, puis on bascule
    this.p.y = g.de.y + (g.a.y - g.de.y) * (1 - (1 - ky) ** 2.2);
    this.p.x = g.de.x + (g.a.x - g.de.x) * kx * kx; this.p.z = g.de.z + (g.a.z - g.de.z) * kx * kx; this.etat = 'rebord';
    if (k >= 1) {
      this.grimpette = null; this.v.copy(g.dir).multiplyScalar(e.z > .1 ? g.v : 1.5); this.sol = true; this.tSol = 0; this.tRebord = 0; this.elan = 1; this.tSaut = 9; this.mur = null;
      this.dire('haut');
    }
  }

  deplacer(dt, etaitSol, dir) {
    const vAvant = this.v.clone(), pas = Math.max(1, Math.ceil(this.v.length() * dt / (R.rayon * .5))), c = [];
    for (let i = 0; i < pas; i++) { this.p.addScaledVector(this.v, dt / pas); this.m.repousser(this.p, this.h, c); }
    let sol = null, mur = null;
    for (const n of c) {
      if (n.y > .66) { if (!sol || n.y > sol.y) sol = n; }
      else if (n.y < -.5) { if (this.v.y > 0) this.v.y = 0; }
      else if (Math.abs(n.y) < .35) mur = n;
    }
    if (this.v.y > 2 && this.tSaut < .15) sol = null;
    // colle au sol dans les descentes et sur les marches
    if (!sol && etaitSol && this.v.y <= .5 && this.tSaut > .2) {
      const t = this.m.rayon(v1.set(this.p.x, this.p.y + .3, this.p.z).clone(), BAS, .3 + (this.vh > 13 ? .12 : .34));
      if (t && Math.abs(t.face.normal.y) > .66) { this.p.y += .3 - t.distance; sol = t.face.normal.clone(); if (sol.y < 0) sol.negate(); }
    }
    if (mur) {
      mur.y = 0; mur.normalize(); const dn = this.v.x * mur.x + this.v.z * mur.z;
      if (this.sol && etaitSol && dir.dot(mur) < -.4 && this.monterMarche(dir)) mur = null;
      else {
        if (dn < 0) { if (this.tMur > .2) this.vEntreeMur = Math.hypot(vAvant.x, vAvant.z); this.v.x -= mur.x * dn; this.v.z -= mur.z * dn; }
        this.mur = mur; this.tMur = 0;
      }
    } else if (this.mur && !sol) {                                              // reste collé même quand la poussée nous décolle d'un cheveu
      const t = this.m.rayon(v1.set(this.p.x, this.p.y + .9, this.p.z).clone(), v2.copy(this.mur).negate().clone(), R.rayon + .1); if (t) this.tMur = 0; else if (this.tMur > R.murFenetre) this.mur = null;
    }
    if (sol) {
      if (!this.sol) { const chute = -vAvant.y; this.tSol = 0; this.dire('atterrit', chute); if (chute > 9.5 && !this.mod.sansChute) { const k = Math.max(.45, 1 - (chute - 9.5) * .07); this.v.x *= k; this.v.z *= k; }
        if (this.basAvant && this.vh > R.glisseMin) { this.sol = true; this.lancerGlisse(); }
        // l'élan de la chute se convertit dans la pente
        if (sol.y < .97) { const d = vAvant.x * sol.x + vAvant.z * sol.z; if (d > 0) { this.v.x += sol.x * chute * .35; this.v.z += sol.z * chute * .35; } } }
      this.sol = true; this.nSol.copy(sol); if (this.v.y < 0 || etaitSol) this.v.y = Math.min(0, -(this.v.x * sol.x + this.v.z * sol.z) / sol.y);
      if (etaitSol && this.v.y === 0 && sol.y < .99) this.v.y = -(this.v.x * sol.x + this.v.z * sol.z) / sol.y;
    } else { if (this.sol) this.tAir = 0; this.sol = false; }
    if (this.p.y < -20) { this.p.set(0, 1, 0); this.v.set(0, 0, 0); }
  }

  monterMarche(dir) {
    const o = v1.set(this.p.x + dir.x * (R.rayon + .12), this.p.y + R.marcheHaut + .02, this.p.z + dir.z * (R.rayon + .12)).clone();
    const t = this.m.rayon(o, BAS, R.marcheHaut); if (!t || Math.abs(t.face.normal.y) < .7) return false;
    const y = o.y - t.distance; if (y - this.p.y < .02) return false;
    const q = new Vector3(this.p.x + dir.x * .1, y + .01, this.p.z + dir.z * .1); if (!this.m.place(q, this.h)) return false;
    this.dire('marche', y - this.p.y); this.p.copy(q); return true;
  }
}

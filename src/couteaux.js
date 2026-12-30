// Couteaux de la vue à la première personne. La main guide, le couteau suit : l'anneau du karambit reste sur la phalange de l'index et la lame tourne autour, avec son poids.
import * as T from 'three';
import { cadre } from './bras.js';
const V = (x, y, z) => new T.Vector3(x, y, z), S = x => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); }, cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), DP = Math.PI * 2;
const pose = (p, dos, doigts) => { const a = V(), q = new T.Quaternion(); cadre(dos, doigts, [0, 0, 0], p).decompose(a, q, V()); return { p: a, q }; };
export const COUTEAUX = { karambit: { nom: 'Karambit', f: 'kara' }, chasse: { nom: 'Chasse', f: 'chasse' }, papillon: { nom: 'Papillon', f: 'papillon' }, kunai: { nom: 'Kunai', f: 'kunai' } };
/** tenue au repos : pouce à gauche, lame vers le bas pour le karambit ; lame devant pour les autres */
const REPOS = { karambit: pose([.168, -.030, -.325], [.74, .34, -.56], [-.62, .20, -.76]), autre: pose([.150, -.125, -.300], [.36, .72, .52], [-.22, .46, -.82]) };
const MONTRE = { karambit: pose([.062, -.105, -.300], [.42, .10, -.90], [-.34, .93, .12]), autre: pose([.075, -.115, -.300], [.55, .30, -.78], [-.62, .75, -.10]), revers: pose([.070, -.110, -.300], [.30, .35, .88], [-.70, .66, .10]) };
const COURSE = { p: V(.030, -.045, .045), e: new T.Euler(-.35, .30, -.10, 'YXZ') };
/** images clés autour de l'épaule : [t, lacet, tangage, roulis, avance] */
const lire = (P, t) => { let i = 1; while (i < P.length - 1 && t > P[i][0]) i++; const a = P[i - 1], b = P[i], k = S((t - a[0]) / (b[0] - a[0])); return a.map((x, j) => x + (b[j] - x) * k); };
const COUPS = {
  droite: [[0, 0, 0, 0, 0], [.16, -.34, .20, -.55, .04], [.27, .06, .14, .10, -.12], [.38, .38, .02, .60, -.13], [.54, .50, -.04, .75, -.06], [1, 0, 0, 0, 0]],
  gauche: [[0, 0, 0, 0, 0], [.16, .46, .08, .80, .02], [.27, .12, .16, .20, -.14], [.38, -.20, .14, -.45, -.12], [.54, -.34, .06, -.60, -.05], [1, 0, 0, 0, 0]],
  lourd: [[0, 0, 0, 0, 0], [.30, -.06, .42, -.30, .10], [.40, -.05, .45, -.30, .11], [.50, .18, .06, .15, -.24], [.64, .24, -.08, .25, -.20], [1, 0, 0, 0, 0]],
};
const EPAULE = V(.24, -.26, .20);
export function animeCouteau(D, son) {
  const etat = { th: 0, om: 0, ouv: 0, but: null, vol: -1, be: 0, vbe: 0, ga: 0, vga: 0, bBut: 0, dernier: 0, prec: 0 }; let genre = 'karambit', prise = null, poses = null, K0 = new T.Matrix4();
  const W = new T.Matrix4(), K = new T.Matrix4(), M = new T.Matrix4(), M2 = new T.Matrix4(), a = V(), b = V(), c = V(), u = V(), w = V(), q = new T.Quaternion(), q2 = new T.Quaternion(), un = V(1, 1, 1), e1 = new T.Euler(0, 0, 0, 'YXZ'), pos = V(), rot = new T.Quaternion(), rots = {};
  const melange = (A, B, k) => { for (const n in A) { rots[n] ??= new T.Quaternion(); rots[n].copy(A[n]).slerp(B[n] ?? A[n], cl(k)); } return rots; };
  return {
    etat,
    /** prises : { m: couteau dans la main, rot: doigts } calculées dans Blender */
    choisir(n, p) {
      genre = n; prise = p.rot; K0 = p.M; Object.assign(etat, { th: 0, om: 0, ouv: 0, but: null, vol: -1, be: 0, vbe: 0, ga: 0, vga: 0, bBut: 0 });
      const lib = D.pose(n === 'karambit' ? { m: [16, 24, 14], a: [10, 20, 12], o: [4, 14, 10], ouvre: 4, p: [30, 4, 2, 6, 8] } : { i: [16, 24, 14], m: [14, 22, 12], a: [16, 24, 14], o: [18, 26, 14], ouvre: 6, p: [30, 6, 2, 4, 6] }); if (n === 'karambit') for (const k of ['index0', 'index1', 'index2']) lib[k] = p.rot[k]; poses = { tenu: p.rot, libre: lib };
    },
    /** o : balancement { x, y, z, a, b, g }, course, coup, t du coup, sens, inspection en secondes ou -1, sortie 0..1 */
    maj(dt, o, corps, P) {
      const kara = genre === 'karambit', R0 = kara ? REPOS.karambit : REPOS.autre, H = kara ? MONTRE.karambit : MONTRE.autre, E = etat; pos.copy(R0.p); rot.copy(R0.q); let ouv = 0, moteur = 0, attr = 1;
      const t = o.insp, D_ = kara ? 4.3 : genre === 'papillon' ? 3.9 : 3.5;
      if (t >= 0) {
        const i = S(t / .45) * (1 - S((t - D_ + .5) / .5)); let B = H;
        if (!kara) { const r = S((t - .75) / .35) * (1 - S((t - 1.55) / .35)); pos.lerp(H.p, i); rot.slerp(H.q, i); pos.lerp(MONTRE.revers.p, r * i); rot.slerp(MONTRE.revers.q, r * i); }
        else { pos.lerp(B.p, i); rot.slerp(B.q, i); }
        if (kara) {            // main ouverte, la lame pend, un coup de poignet la lance, on la relance dans l'autre sens, puis on la rattrape
          ouv = S((t - .50) / .16) * (1 - S((t - 3.42) / .13)); attr = t > .52 && t < 3.42 ? 0 : 1; moteur = t > .72 && t < 1.95 ? 17.5 : t > 2.12 && t < 3.40 ? -15 : 0;
          const f = Math.exp(-(((t - .76) / .09) ** 2)) - Math.exp(-(((t - 2.16) / .10) ** 2)); e1.set(f * .10, 0, f * .30); rot.multiply(q.setFromEuler(e1)); pos.y += Math.abs(f) * .010;
        } else if (genre === 'papillon') { const L = [[1.95, Math.PI], [2.35, 0], [2.72, -Math.PI], [3.08, -DP]]; let b_ = 0; for (const [q_, v] of L) if (t > q_) b_ = v; if (b_ !== E.bBut) { E.bBut = b_; son.cliquet(1); E.sec = 1; } const f = E.sec ?? 0; e1.set(f * .16, 0, f * .20); rot.multiply(q.setFromEuler(e1)); }
        else { for (const [q_, n] of genre === 'kunai' ? [[1.98, 2], [2.52, 1]] : [[2.05, 1], [2.55, 2]]) if (t > q_ && t < q_ + .40) { E.vol = (t - q_) / .40; E.tours = n; } }
      }
      E.sec = (E.sec ?? 0) * Math.exp(-9 * dt);
      // sortie : un tour et on referme la main
      if (o.entre < 1 && t < 0) { const x = o.entre; if (kara) { ouv = S((x - .10) / .10) * (1 - S((x - .74) / .10)); attr = x > .12 && x < .72 ? 0 : 1; moteur = x < .7 ? 20 : 0; } else if (genre === 'papillon') { const b_ = x < .30 ? Math.PI : 0; if (x < .05) { E.be = Math.PI; E.ga = -Math.PI; } if (b_ !== E.bBut) { E.bBut = b_; if (!b_) son.cliquet(1); } } else if (x > .28 && x < .86) { E.vol = (x - .28) / .58; E.tours = 1; } }
      if (genre === 'papillon' && t < 0 && o.entre >= 1) { E.bBut = 0; if (Math.abs(E.be) > 6) { E.be += DP; E.ga -= DP; } }
      // course, balancement, coups autour de l'épaule
      const cr = o.course * (t < 0 ? 1 : 0); pos.addScaledVector(COURSE.p, cr); rot.premultiply(q.slerpQuaternions(q2.identity(), q.setFromEuler(COURSE.e), cr)); pos.x += o.x; pos.y += o.y; pos.z += o.z; e1.set(o.a, o.b, o.g); rot.premultiply(q.setFromEuler(e1));
      if (o.coup) { const k = lire(COUPS[o.coup === 'lourd' ? 'lourd' : o.sens > 0 ? 'droite' : 'gauche'], o.tc); e1.set(k[2], k[1], k[3] * .55); q.setFromEuler(e1); pos.sub(EPAULE).applyQuaternion(q).add(EPAULE); pos.z += k[4]; pos.x -= Math.abs(k[1]) * .02; rot.premultiply(q); }
      const lache = E.ouv += (ouv - E.ouv) * (1 - Math.exp(-24 * dt)); W.compose(pos, rot, un);
      if (kara) {
        // axe de l'anneau et sens de la pesanteur dans le plan de rotation
        M.multiplyMatrices(W, K0); a.setFromMatrixColumn(M, 0).normalize(); b.setFromMatrixColumn(M, 1).normalize(); c.setFromMatrixColumn(M, 2).normalize(); const gy = -b.y, gz = -c.y, pend = Math.atan2(-gz, -gy), g = Math.hypot(gy, gz) * 88;
        const n = Math.max(1, Math.ceil(dt * 480)), h = dt / n; let av = E.th;
        for (let i = 0; i < n; i++) {
          if (attr) { if (E.but === null) { const s = Math.sign(E.om) || 1; E.but = Math.abs(E.om) > 3 ? (s > 0 ? Math.ceil((E.th - .15) / DP) : Math.floor((E.th + .15) / DP)) * DP : Math.round(E.th / DP) * DP; } E.om += ((E.but - E.th) * 1500 - E.om * 58) * h; }
          else { E.but = null; E.om += (g * Math.sin(pend - E.th) - E.om * .55 + (moteur ? (moteur - E.om) * 13 : 0)) * h; }
          E.th += E.om * h;
        }
        if (attr && !E.attrape && Math.abs((E.but ?? 0) - E.th) < .25) { E.attrape = 1; if (E.vite > 4) { son.attrape(); E.sec = 1; } } if (!attr) { E.attrape = 0; E.vite = Math.abs(E.om); }
        const to = Math.floor((E.th + Math.PI) / DP); if (to !== E.dernier) { E.dernier = to; if (!attr && Math.abs(E.om) > 5) son.tour(cl(Math.abs(E.om) / 18)); }
        if (attr && Math.abs(E.th) > 40) { E.th -= E.but; E.but = 0; }
        // la main encaisse le poids de la lame qui tourne
        const f = cl(E.om * E.om / 300) * lache; u.copy(b).multiplyScalar(-Math.cos(E.th)).addScaledVector(c, -Math.sin(E.th)); pos.addScaledVector(u, .0055 * f + E.sec * .004); e1.set(u.y * .055 * f, 0, -u.x * .075 * f); rot.multiply(q.setFromEuler(e1)); W.compose(pos, rot, un);
      }
      // doigts : fermés sur le manche, ouverts pendant la rotation, ils s'écartent au passage du manche
      if (E.vol >= 0) E.volO = S(E.vol / .14) * (1 - S((E.vol - .80) / .20)); else E.volO = 0; const pap = genre === 'papillon' ? cl(Math.abs(E.vbe) / 26) * .34 : 0, flot = lache * (.06 * Math.sin(E.th) + .04 * Math.sin(E.th * 2 + 1));
      D.doigts(melange(poses.tenu, poses.libre, Math.max(lache + flot, E.volO, pap)), 1 - Math.exp(-40 * dt)); D.placer(W, o.coude, o.epaule); D.racine.updateMatrixWorld(true);
      if (kara) {              // l'anneau suit la phalange réelle
        D.os.index1.getWorldPosition(a); D.os.index2.getWorldPosition(b); u.copy(a).lerp(b, .52); M.multiplyMatrices(W, K0); const x = c.copy(b).sub(a).normalize().negate(), y = w.setFromMatrixColumn(M, 1); y.addScaledVector(x, -y.dot(x)).normalize(); const z = a.copy(x).cross(y); K.makeBasis(x, y, z); K.multiply(M2.makeRotationX(E.th)); K.setPosition(u);
      } else {
        K.multiplyMatrices(W, K0);
        if (E.vol >= 0) { const v = E.vol, d = .40, h = .5 * 9.81 * d * d * v * (1 - v); K.multiply(M2.makeRotationX(-DP * E.tours * v)); K.elements[13] += h * .92; K.elements[12] -= Math.sin(v * Math.PI) * .012; E.vol = -1; E.enVol = 1; } else if (E.enVol) { E.enVol = 0; E.sec = 1; son.attrape(); }
      }
      if (genre === 'papillon') { const n = Math.max(1, Math.ceil(dt * 360)), h = dt / n; for (let i = 0; i < n; i++) { E.vbe += ((E.bBut - E.be) * 420 - E.vbe * 27) * h; E.be += E.vbe * h; E.vga += ((-E.bBut - E.ga) * 300 - E.vga * 19) * h; E.ga += E.vga * h; }
        if (P.lame) { P.lame.matrixAutoUpdate = P.manche2.matrixAutoUpdate = false; P.lame.matrix.makeTranslation(0, 0, -.0072).multiply(M2.makeRotationX(E.be)).multiply(M2.makeTranslation(0, 0, .0072)); P.manche2.matrix.copy(P.lame.matrix).multiply(M2.makeTranslation(0, 0, .0072)).multiply(M2.makeRotationX(E.ga)).multiply(M2.makeTranslation(0, 0, -.0072)); } }
      K.decompose(corps.position, corps.quaternion, V()); corps.updateMatrixWorld(true);
      return t >= D_;
    },
  };
}

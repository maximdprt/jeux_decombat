// Retour de touche : chiffres de dégâts, marqueur façon bande dessinée, barre de vie au-dessus de l'adversaire, lunette du sniper.
import * as T from 'three';
const css = `
#tch{position:absolute;inset:0;overflow:hidden;font:italic 800 26px/1 REYN,"Barlow",system-ui,sans-serif}
#tch .n{position:absolute;left:0;top:0;will-change:transform;opacity:0;color:#fff;paint-order:stroke;-webkit-text-stroke:5px #14204a;font-size:30px;white-space:nowrap}#tch .n.b{color:#7fd4ff}#tch .n.t{color:#ffb01f;font-size:42px;-webkit-text-stroke-width:6px}#tch .n.m{color:#ff5a2b;font-size:46px;-webkit-text-stroke-width:7px}
#tch .hm{position:absolute;left:50%;top:50%;width:76px;height:76px;margin:-38px;opacity:0;will-change:transform}#tch .hm path{stroke-linecap:round;fill:none}#tch .hm .o{stroke:#14204a;stroke-width:9}#tch .hm .i{stroke:#fff;stroke-width:4.6}#tch .hm.t .i{stroke:#ffb01f}#tch .hm.m .i{stroke:#ff4a2b}#tch .hm .e{opacity:0}#tch .hm.t .e,#tch .hm.m .e{opacity:1}
#tch .v{position:absolute;left:0;top:0;width:96px;margin-left:-48px;opacity:0;will-change:transform}#tch .v i{display:block;position:relative;height:8px;background:#0e1838cc;border:2px solid #0e1838;border-radius:2px;overflow:hidden}#tch .v i+i{margin-top:-1px;height:10px}#tch .v u,#tch .v s{position:absolute;inset:0;transform-origin:0 0}#tch .v s{background:#fff}#tch .v .bo u{background:#5cb8ff}#tch .v .vi u{background:#ff4d4d}
#lunette{position:absolute;inset:0;display:none;background:radial-gradient(circle at 50% 50%,#0000 0 41.5vmin,#0b1020 42vmin)}#lunette.on{display:block}#lunette:before,#lunette:after{content:"";position:absolute;background:#101a3c}#lunette:before{left:calc(50% - 42vmin);width:84vmin;top:calc(50% - 1px);height:2px;-webkit-mask:linear-gradient(90deg,#000 47%,#0000 47% 53%,#000 53%);mask:linear-gradient(90deg,#000 47%,#0000 47% 53%,#000 53%)}#lunette:after{top:calc(50% - 42vmin);height:84vmin;left:calc(50% - 1px);width:2px;-webkit-mask:linear-gradient(#000 47%,#0000 47% 53%,#000 53%);mask:linear-gradient(#000 47%,#0000 47% 53%,#000 53%)}#lunette i{position:absolute;left:50%;top:50%;width:6px;height:6px;margin:-3px;border-radius:50%;background:#ff5a1f}#lunette b{position:absolute;inset:0;margin:auto;width:84vmin;height:84vmin;border-radius:50%;box-shadow:inset 0 0 0 5px #1735b8,inset 0 0 0 8px #ff720a}
.marina #touche{display:none}`;
const X = 'M20 20l10 10M56 20L46 30M20 56l10-10M56 56L46 46', E = 'M38 3v9M38 64v9M3 38h9M64 38h9';
export function creerTouches(racine) {
  const st = document.createElement('style'); st.textContent = css; document.head.append(st); const h = document.createElement('div'); h.id = 'tch';
  h.innerHTML = `<div class="v"><i class="bo"><s></s><u></u></i><i class="vi"><s></s><u></u></i></div><svg class="hm" viewBox="0 0 76 76"><path class="o" d="${X}"/><path class="o e" d="${E}"/><path class="i" d="${X}"/><path class="i e" d="${E}"/></svg>`; const lu = document.createElement('div'); lu.id = 'lunette'; lu.innerHTML = '<b></b><i></i>'; racine.append(h); racine.prepend(lu);
  const hm = h.querySelector('.hm'), v = h.querySelector('.v'), [sb, ub, sv, uv] = ['.bo s', '.bo u', '.vi s', '.vi u'].map(q => h.querySelector(q)), N = Array.from({ length: 16 }, () => { const e = document.createElement('div'); e.className = 'n'; h.append(e); return { e, t: 9 }; }); let k = 0, tm = 9, tv = 0, lb = 1, lv = 1, cote = 1; const p = new T.Vector3(), q = new T.Vector3();
  const ecran = (c, r) => { q.copy(c).project(r); return q.z < 1 ? [(q.x * .5 + .5) * innerWidth, (-q.y * .5 + .5) * innerHeight] : null; };
  return {
    /** ou : point touché ; crit : tête ou dos ; bouc : le bouclier a pris ; mort : coup final */
    touche(ou, g, { crit, bouc, mort }) {
      const n = N[k++ % N.length]; n.e.textContent = String(g) + (mort ? '!' : ''); n.e.className = 'n' + (mort ? ' m' : crit ? ' t' : bouc ? ' b' : ''); n.t = 0; n.p = ou.clone(); cote = -cote; n.dx = 34 + Math.random() * 16; n.r = (Math.random() - .5) * 12; n.g = crit || mort; n.dy = Math.random() * 16;
      tm = 0; hm.setAttribute('class', 'hm' + (mort ? ' m' : crit ? ' t' : '')); tv = 2.6;
    },
    objet() { tm = .04; hm.setAttribute('class', 'hm'); },
    maj(dt, cam, adv, vie, bouc, visible, lunette) {
      tm += dt; const d = hm.classList.contains('m') ? .42 : .24, x = Math.min(1, tm / d), s = tm < .05 ? 1.55 - tm / .05 * .55 : 1 + Math.max(0, x - .5) * .25; hm.style.opacity = x < 1 ? Math.min(1, (1 - x) * 2.4) : 0; if (x < 1) hm.style.transform = `scale(${s}) rotate(${hm.classList.contains('m') ? (1 - x) * 20 : 0}deg)`;
      for (const n of N) { if (n.t > .95) { if (n.vu) { n.e.style.opacity = 0; n.vu = false; } continue; } n.t += dt; n.vu = true; const c = ecran(n.p, cam); if (!c) { n.e.style.opacity = 0; continue; } const u = n.t, z = u < .09 ? .4 + u / .09 * 1.05 : 1 + .45 * Math.exp(-(u - .09) * 14); n.e.style.opacity = u < .62 ? 1 : Math.max(0, 1 - (u - .62) / .30); n.e.style.transform = `translate(${(c[0] + n.dx + u * 16).toFixed(1)}px,${(c[1] - 26 - n.dy - 62 * (1 - Math.exp(-u * 4.5))).toFixed(1)}px) rotate(${n.r}deg) scale(${z.toFixed(3)})`; }
      tv -= dt; const B = Math.max(0, bouc) / 100, L = Math.max(0, vie) / 100; lb += (B - lb) * (1 - Math.exp(-7 * dt)); lv += (L - lv) * (1 - Math.exp(-7 * dt)); if (B > lb) lb = B; if (L > lv) lv = L;
      const c = tv > 0 && visible ? ecran(p.copy(adv).setY(adv.y + 2.18), cam) : null; v.style.opacity = c ? Math.min(1, tv * 3) : 0; if (c) { v.style.transform = `translate(${c[0].toFixed(1)}px,${(c[1] - 22).toFixed(1)}px)`; ub.style.transform = `scaleX(${B})`; uv.style.transform = `scaleX(${L})`; sb.style.transform = `scaleX(${lb})`; sv.style.transform = `scaleX(${lv})`; }
      if (lu._ !== lunette) { lu._ = lunette; lu.classList.toggle('on', lunette); }
    },
  };
}

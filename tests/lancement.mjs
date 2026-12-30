// Lancement à deux navigateurs, répété : node tests/lancement.mjs [URL] [--fois=3] [--gel=9]
// --gel fige l'onglet de l'hôte n secondes pendant le chargement, comme un PC lent.
import { chromium } from 'playwright-core';
const opt = (n, d) => +(process.argv.find(a => a.startsWith(`--${n}=`))?.split('=')[1] ?? d), url = process.argv.find(a => a.startsWith('http')) || 'http://localhost:5173', fois = opt('fois', 3), gel = opt('gel', 0);
const args = ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-features=WebRtcHideLocalIpsWithMdns'];
let rates = 0;
for (let n = 1; n <= fois; n++) {
  const bs = await Promise.all([0, 1].map(() => chromium.launch({ channel: 'chrome', args })));
  try {
    const [H, I] = await Promise.all(bs.map(b => b.newPage({ viewport: { width: 480, height: 270 } })));
    let mort = ''; for (const [p, nom] of [[H, 'hôte'], [I, 'invité']]) { p.on('crash', () => mort += ` [onglet ${nom} tué par la machine]`); p.on('pageerror', e => console.log(nom, 'ERREUR', e.message)); await p.goto(url); await p.evaluate(() => { __reyn.P.reg.qualite = 'basse'; __reyn.P.reg.resolution = .5; __reyn.ent.faux = true; }); }
    await H.click('#bl'); await H.click('#cr'); await H.waitForSelector('#co'); const code = await H.textContent('#co');
    await I.click('#bl'); await I.fill('#cd', code); await I.click('#fj button'); await I.waitForSelector('#eq', { timeout: 45000 }); await I.waitForTimeout(600);
    const t0 = Date.now(); await H.click('#go');
    if (gel) await H.evaluate(s => { setTimeout(() => { const f = performance.now() + s * 1000; while (performance.now() < f); }, 400); }, gel);
    const pret = p => p.waitForFunction(() => __reyn.jeu.vm && __reyn.jeu.s?.m.ph === 'jeu', null, { timeout: 100000 }).then(() => true, () => false);
    const r = await Promise.all([pret(H), pret(I)]); if (!r[0] || !r[1]) rates++;
    console.log(`lancement ${n} : hôte ${r[0] ? 'en jeu' : 'BLOQUÉ'}, invité ${r[1] ? 'en jeu' : 'BLOQUÉ (' + (await I.textContent('.err').catch(() => '?')) + ')'}, ${((Date.now() - t0) / 1000).toFixed(1)} s${mort}`);
  } finally { await Promise.all(bs.map(b => b.close())); }
}
console.log(`${fois - rates} lancements réussis sur ${fois}`); process.exitCode = rates ? 1 : 0;

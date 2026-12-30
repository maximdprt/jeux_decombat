// Joue dans un vrai navigateur et prend des photos : node outils/photo.mjs <scénario.js> <dossier>
import { chromium } from 'playwright-core'; import { readFileSync, mkdirSync } from 'node:fs';
const [, , sc, out, base = 'http://localhost:4173', q = 'moyen'] = process.argv; mkdirSync(out, { recursive: true });
const b = await chromium.launch({ executablePath: process.env.CHROME ?? '/opt/pw-browsers/chromium', args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); const p = await b.newPage({ viewport: { width: 1120, height: 630 } }); p.setDefaultTimeout(90000);
p.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') console.log('[' + m.type() + ']', m.text().slice(0, 500)); }); p.on('pageerror', e => console.log('[page]', String(e).slice(0, 500)));
await p.goto(`${base}/?test&q=${q}${process.env.SUITE ?? ''}`); await p.waitForFunction(() => window.__jeu?.pret || document.querySelector('#charge').textContent.includes('pas'));
await p.evaluate(() => { window.av = (n, dt = 1 / 60) => { for (let i = 1; i < n; i++) __jeu.image(dt, false); __jeu.image(dt); }; });
const photo = async n => { await p.screenshot({ path: `${out}/${n}.jpg`, type: 'jpeg', quality: 88 }); };
await new Function('p', 'photo', `return (async()=>{${readFileSync(sc, 'utf8')}})()`)(p, photo); await b.close();

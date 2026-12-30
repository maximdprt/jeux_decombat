// Fabrique REYN.html : tout le jeu dans une seule page, à ouvrir d'un double-clic.
import { readFileSync as lire, readdirSync, writeFileSync } from 'node:fs';
const T = { json: 'application/json', bin: 'application/octet-stream', webp: 'image/webp', glb: 'model/gltf-binary' }, f = {};
for (const n of readdirSync('dist/perso')) f[n] = `data:${T[n.split('.').pop()]};base64,` + lire('dist/perso/' + n).toString('base64');
for (const n of readdirSync('dist/mains').filter(n => n.endsWith('.glb'))) f[n] = `data:${T.glb};base64,` + lire('dist/mains/' + n).toString('base64');
const js = lire('dist/assets/' + readdirSync('dist/assets').find(n => n.endsWith('.js')), 'utf8').replaceAll('</script', '<\\/script');
const h = lire('dist/index.html', 'utf8').replace(/<script type="module"[^>]*><\/script>/, '').replace('</body>', () => `<script>window.__fichiers=${JSON.stringify(f)}</script><script type="module">${js}</script></body>`);
writeFileSync('dist/REYN.html', h); console.log('REYN.html', (h.length / 1e6).toFixed(1), 'Mo');

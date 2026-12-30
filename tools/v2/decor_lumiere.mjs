// Exporte volumes et surfaces lumineuses d'une carte pour decor_lumiere.py : node tools/v2/decor_lumiere.mjs ville|zone sortie.json
import fs from 'node:fs'; import { Atelier } from '../../src/client/decor-atelier.js'; import { CARTES } from '../../src/sim/maps.js';
const [id, out] = process.argv.slice(2), c = CARTES[id], A = new Atelier(); (await import(`../../src/client/decor-${id}.js`))[id](A, c);
const occ = c.boites.filter(b => !['air', 'verre', 'asphalte', 'tapis'].includes(b.m) && !b.verre).map(b => [b.x0, b.y0, b.z0, b.x1, b.y1, b.z1]);
if (id === 'ville') for (const b of occ) if (b[4] === 16) b[4] = 10; // façades vues plus basses que leur collision
fs.writeFileSync(out, JSON.stringify({ id, dim: c.dim, occ, rampes: c.rampes, lum: A.lum }));

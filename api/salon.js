import { salons } from './_lib/salons.mjs';
export default async function handler(req, res) {
  res.setHeader('cache-control', 'no-store'); try { const [c, b] = await salons(req.method, req.query || {}, typeof req.body === 'string' ? JSON.parse(req.body || '{}') : req.body); res.status(c).json(b); } catch (e) { console.error(e); res.status(500).json({ erreur: 'Service indisponible.' }); }
}

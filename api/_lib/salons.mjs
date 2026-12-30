// Mise en relation des joueurs : liste des parties + échange des offres WebRTC. Aucune donnée de jeu ne passe ici.
import { getCache } from '@vercel/functions';
const mem = new Map(); let cache = null; if (process.env.VERCEL) { try { cache = getCache({ namespace: 'reyn' }); } catch { /* mémoire locale */ } }
const get = async k => { if (cache) return cache.get(k); const e = mem.get(k); return e && e.x > Date.now() ? e.v : undefined; };
const set = async (k, v, ttl) => { if (cache) return cache.set(k, v, { ttl }); mem.set(k, { v, x: Date.now() + ttl * 1000 }); };
const del = async k => cache ? cache.delete(k) : mem.delete(k);
const txt = (v, n) => String(v ?? '').replace(/[<>\u0000-\u001f]/g, '').slice(0, n), ALPHA = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
const infoOk = i => ({ nom: txt(i?.nom, 24) || 'Partie', mode: txt(i?.mode, 16), carte: txt(i?.carte, 12), n: Math.max(0, Math.min(20, i?.n | 0)), max: Math.max(1, Math.min(20, i?.max | 0)), etat: txt(i?.etat, 10), v: i?.v | 0 });
async function lister(code, info) { const l = (await get('liste')) || {}, now = Date.now(); for (const k in l) if (now - l[k].t > 30000) delete l[k]; if (code) { if (info) l[code] = { ...info, t: now }; else delete l[code]; } if (code) await set('liste', l, 60); return l; }
export async function salons(method, q, body) {
  if (method === 'GET') {
    if (q.liste) { const l = await lister(); return [200, Object.entries(l).map(([code, i]) => ({ code, ...i }))]; }
    if (q.code && q.rep) { const r = await get(`rep:${txt(q.code, 6)}:${txt(q.rep, 24)}`); return [200, r || { attente: true }]; }
    if (q.code) { const r = await get('salon:' + txt(q.code, 6)); return r ? [200, { existe: true, info: r.info }] : [404, { erreur: 'Aucune partie avec ce code.' }]; } }
  if (method === 'POST' && body && JSON.stringify(body).length < 60000) { const code = txt(body.code, 6).toUpperCase(), S = 'salon:' + code;
    if (body.op === 'creer') { let c; for (let i = 0; i < 8; i++) { c = Array.from({ length: 5 }, () => ALPHA[Math.floor(Math.random() * ALPHA.length)]).join(''); if (!(await get('salon:' + c))) break; } const jeton = crypto.randomUUID(), info = infoOk(body.info); await set('salon:' + c, { jeton, info }, 45); if (!body.prive) await lister(c, info); return [200, { code: c, jeton }]; }
    const s = await get(S);
    if (body.op === 'joindre') { if (!s) return [404, { erreur: 'Aucune partie avec ce code.' }]; const id = txt(body.id, 24); if (!id) return [400, { erreur: 'Requête invalide.' }]; const l = ((await get('att:' + code)) || []).filter(e => e.id !== id && Date.now() - e.t < 25000).slice(-12); l.push({ id, offre: typeof body.offre === 'string' ? body.offre.slice(0, 20000) : null, relais: !!body.relais, t: Date.now() }); await set('att:' + code, l, 30); return [200, { ok: true }]; }
    if (!body.jeton || (s && s.jeton !== body.jeton)) return [403, { erreur: 'Accès refusé.' }];
    if (body.op === 'maj') { const info = infoOk(body.info); if (body.battement || !s) { await set(S, { jeton: body.jeton, info }, 45); if (!body.prive) await lister(code, info); } return [200, { attente: (await get('att:' + code)) || [] }]; }
    if (body.op === 'repondre') { await set(`rep:${code}:${txt(body.id, 24)}`, { reponse: typeof body.reponse === 'string' ? body.reponse.slice(0, 20000) : null, relais: !!body.relais, refus: body.refus ? txt(body.refus, 80) : undefined }, 30); return [200, { ok: true }]; }
    if (body.op === 'fermer') { await del(S); await lister(code, null); return [200, { ok: true }]; } }
  return [400, { erreur: 'Requête invalide.' }];
}

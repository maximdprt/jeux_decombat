// Relais de secours : relie deux joueurs quand leur box bloque la connexion directe.
const paires = new Map();
export function relier(ws, url) { const q = new URL(url, 'http://x').searchParams, s = (q.get('s') || '').slice(0, 40), r = q.get('r') === 'h' ? 'h' : 'c'; if (s.length < 8) return ws.close(); const p = paires.get(s) || paires.set(s, {}).get(s); p[r]?.close(); p[r] = ws; const o = r === 'h' ? 'c' : 'h'; let n = 0, t0 = Date.now(); if (p.h && p.c) for (const k of ['h', 'c']) p[k].send('"lie"');
  ws.on('message', (d, bin) => { const t = Date.now(); if (t - t0 > 1000) { t0 = t; n = 0; } if (++n > 240 || d.length > 64000) return; const w = p[o]; if (w && w.readyState === 1) w.send(d, { binary: bin }); });
  ws.on('close', () => { if (p[r] === ws) delete p[r]; if (!p.h && !p.c) paires.delete(s); }); ws.on('error', () => { }); }

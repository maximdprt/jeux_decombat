// Duel à deux : connexion directe entre les deux navigateurs, mise en relation par un code.
import { Peer } from 'peerjs';
import { nouveauCode } from './suivi.js';
export { Suivi, nettoyer, nouveauCode } from './suivi.js';
const PRE = 'reyn-duel-';
/**
 * Deux canaux : « jeu » (ordonné, rien ne se perd) pour les coups et le score, « etat » (sans attente) pour les positions.
 * Une coupure ne ferme pas la partie : on retente tant que le joueur n'a pas quitté.
 */
export class Lien {
  constructor(cb) { this.cb = cb; this.c = {}; this.ouvert = false; this.fini = false; this.dernier = 0; this.essai = 0; }
  heberger(code) { this.hote = true; this.code = code; this.demarrer(PRE + code.toLowerCase()); }
  rejoindre(code) { this.hote = false; this.code = code; this.demarrer(undefined); }
  demarrer(id) {
    const p = this.p = id ? new Peer(id) : new Peer();
    p.on('open', () => { if (this.fini || p !== this.p) return; if (this.hote) this.cb.pret?.(this.code); else this.appeler(); });
    p.on('connection', c => { if (!this.hote) return; if (this.ouvert && c.peer !== this.pair) { c.on('open', () => { c.send({ k: 'plein' }); setTimeout(() => c.close(), 500); }); return; } this.pair = c.peer; this.brancher(c); });
    p.on('disconnected', () => { if (!this.fini && p === this.p && !p.destroyed) setTimeout(() => { if (!this.fini && !p.destroyed && p.disconnected) p.reconnect(); }, 1500); });   // le serveur de rencontre peut tomber sans gêner la partie
    p.on('error', e => {
      if (this.fini || p !== this.p) return;
      if (e.type === 'unavailable-id') { this.code = nouveauCode(); p.destroy(); this.demarrer(PRE + this.code.toLowerCase()); }
      else if (e.type === 'peer-unavailable') { if (this.dejaVu && this.essai < 12) this.plusTard(); else this.cb.erreur?.('Code introuvable. Vérifie que ton pote a toujours le jeu ouvert.'); }
      else if (!this.ouvert && ['network', 'server-error', 'socket-error', 'socket-closed'].includes(e.type)) { if (++this.essai < 5) setTimeout(() => { if (!this.fini && !this.ouvert) { p.destroy(); this.demarrer(this.hote ? PRE + this.code.toLowerCase() : undefined); } }, 1500); else this.cb.erreur?.('Le serveur de rencontre ne répond pas. Réessaie dans un instant.'); }
      else if (e.type === 'browser-incompatible') this.cb.erreur?.('Ce navigateur bloque la connexion entre joueurs (WebRTC).');
    });
  }
  appeler() { if (this.fini || !this.p || this.p.destroyed) return; if (this.p.disconnected) { this.p.reconnect(); return this.plusTard(); } const d = PRE + this.code.toLowerCase(); this.c = {}; this.brancher(this.p.connect(d, { label: 'jeu', reliable: true })); this.brancher(this.p.connect(d, { label: 'etat', reliable: false }));
    clearTimeout(this.tAppel); this.tAppel = setTimeout(() => { if (!this.ouvert && !this.fini) { if (this.dejaVu && this.essai < 12) this.plusTard(); else this.cb.erreur?.('Connexion impossible entre vos deux réseaux. Essaie en partage de connexion ou sur un autre Wi-Fi.'); } }, 14000); }
  plusTard() { this.essai++; clearTimeout(this.tRe); this.tRe = setTimeout(() => this.appeler(), 1800); }
  brancher(c) {
    c.on('open', () => { this.c[c.label] = c; if (this.c.jeu?.open && this.c.etat?.open && !this.ouvert) { this.ouvert = true; this.dejaVu = true; this.essai = 0; this.dernier = performance.now(); clearTimeout(this.tAppel); this.cb.ouvert?.(); } });
    c.on('data', d => { this.dernier = performance.now(); if (d.k === 'plein') { this.fini = true; this.cb.erreur?.('Ce duel est déjà complet.'); return; } if (d.k !== '.') this.cb.message?.(d); });
    c.on('close', () => { if (this.c[c.label] === c) this.perdu(); }); c.on('error', () => {});
  }
  perdu() { if (!this.ouvert || this.fini) return; this.ouvert = false; const a = this.c; this.c = {}; for (const c of Object.values(a)) try { c.close(); } catch { /* déjà fermé */ } this.cb.coupe?.(); if (!this.hote) { this.essai = 0; this.plusTard(); } }
  envoyer(d) { if (this.c.jeu?.open) this.c.jeu.send(d); }
  etat(d) { const c = this.c.etat; if (c?.open && (c.dataChannel?.bufferedAmount ?? 0) < 6000) c.send(d); }
  veiller() { if (this.ouvert && performance.now() - this.dernier > 9000) this.perdu(); }
  fermer() { this.fini = true; clearTimeout(this.tRe); clearTimeout(this.tAppel); this.envoyer({ k: 'bye' }); const p = this.p; setTimeout(() => p?.destroy(), 250); this.ouvert = false; }
}

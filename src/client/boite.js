// Base des liens réseau : tant que personne n'écoute, les messages reçus attendent au lieu d'être perdus.
// Sans cela, le « bonjour » de l'invité disparaissait s'il arrivait sur le premier canal avant l'ouverture du second.
export class Boite {
  attente = []; ecoute = null;
  set onmsg(f) { this.ecoute = f; if (f) while (this.attente.length) f(this.attente.shift()); }
  recevoir(m) { if (this.ecoute) this.ecoute(m); else if (this.attente.length < 200) this.attente.push(m); }
}

// Détection d'un hôte muet, côté invité.
// Construire la carte fige l'onglet, parfois plus de 10 s sur un petit PC, chez l'hôte comme chez l'invité.
// Le silence se compte donc en battements d'horloge (un onglet figé n'en compte qu'un), et la limite courte
// ne s'applique qu'une fois l'hôte chargé et le flux régulier. Une vraie coupure reste signalée par le lien lui-même.
export const SILENCE = { jeuS: 7, chargementS: 90, stableS: 4 };
export class Veille {
  constructor() { this.vide = 0; this.flux = 0; this.recu = false; this.charge = false; }
  message(k) { this.vide = 0; if (k === 'photo') this.recu = true; if (k === 'debut') { this.charge = true; this.pret = false; this.flux = 0; } if (k === 'pret') { this.pret = true; this.flux = 0; } }
  battre() { this.vide++; this.flux = this.recu ? this.flux + 1 : 0; this.recu = false; if (this.charge && this.pret && this.flux >= SILENCE.stableS) this.charge = false; return this.vide > (this.charge ? SILENCE.chargementS : SILENCE.jeuS); }
}

// Toutes les valeurs de jeu sont ici. Unités : mètres, secondes.
export const R = {
  rayon: .34, debout: 1.80, accroupi: 1.20, oeil: 1.66, oeilBas: 1.02,
  gravite: 19.5, saut: 7.15, vitesseMax: 11.2, vitesseBunny: 12.6,                             // plafond ; le second est réservé à Mue
  marche: 4.5, sprint: 7.4, cote: 4.9, bas: 2.4, vise: 3.2,
  accel: 9.5, friction: 7.5, arret: 2.2, monteeSprint: .38,      // la course se lance, elle n'est pas instantanée
  airCap: 1.15, airAccel: 42, airVirage: .5, airVirageDuree: .45, airCote: 3.4, airCoteAccel: 13, // contrôle en l'air
  glisseMin: 5.4, glisseElan: 2.0, glisseMaxElan: 9.6, glisseRecharge: 2.0, glisseFrein: 3.1, glisseFin: 3.0, glisseDirige: 5.5,
  murPousse: 4.7, murHaut: 6.5, murFenetre: .16, murPerte: .90,       // un seul rebond par mur, voir memeMur
  grimpe: 4.3, grimpeTemps: .85, accroche: .9, rebordMax: 2.15, marcheHaut: .46,
  couteau: 1.17,                                                  // on court plus vite couteau en main
  tampon: .11, coyote: .10, graceSol: .07, enchaine: .14, gainBunny: .40,
};
export const AR = {
  nom: 'AR', chargeur: 28, cadence: 10.8, degats: 19, tete: 33, recharge: 2.15, viseTemps: .22,
  dispersion: .021, dispersionVise: .0012, dispersionMouvement: .02,
  // recul appris par cœur : [montée, côté] en degrés, balle après balle
  recul: [[.42,.02],[.55,.05],[.6,-.04],[.58,.12],[.5,.18],[.44,.2],[.38,.14],[.34,-.02],[.32,-.16],[.3,-.24],[.28,-.26],[.28,-.2],[.27,-.06],[.27,.1],[.26,.2],[.26,.24],[.25,.2],[.25,.06],[.25,-.1],[.24,-.2],[.24,-.22],[.24,-.12],[.24,.04],[.24,.16],[.24,.2],[.24,.1],[.24,-.06],[.24,-.1]],
};
export const COUTEAU = {
  nom: 'Couteau', portee: 2.15, angle: .30,
  rapide: { duree: .46, touche: .13, degats: 35 }, lourd: { duree: .95, touche: .43, degats: 75 }, dos: 2,   // dans le dos : dégâts doublés
};

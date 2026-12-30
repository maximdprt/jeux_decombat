// Réglages du jeu. Les déplacements suivent les valeurs relevées dans Apex Legends par la communauté (voir src/mouvement/params.js, réglage « Apex-inspired »).
export const R = {
  rayon: .41, debout: 72 * .0254, accroupi: 47 * .0254, oeil: 60 * .0254, oeilBas: 38 * .0254,
  sprint: 260 * .0254, range: 299 / 260,                            // course arme sortie, et gain quand on a le couteau (arme rangée dans Apex)
  vise: .5,                                                         // part de la vitesse de marche gardée en visant, selon l'arme
};
export const AR = {
  nom: 'AR', chargeur: 28, cadence: 11.2, degats: 18, tete: 32, recharge: 2.15, auto: true, vise: .23, marcheVise: .5, zoom: .70,
  dispersion: .024, dispersionVise: .0008, dispersionMouvement: .02,
  recul: [[.42,.02],[.55,.05],[.6,-.04],[.58,.12],[.5,.18],[.44,.2],[.38,.14],[.34,-.02],[.32,-.16],[.3,-.24],[.28,-.26],[.28,-.2],[.27,-.06],[.27,.1],[.26,.2],[.26,.24],[.25,.2],[.25,.06],[.25,-.1],[.24,-.2],[.24,-.22],[.24,-.12],[.24,.04],[.24,.16],[.24,.2],[.24,.1],[.24,-.06],[.24,-.1]],
};
export const PISTOLET = {
  nom: 'Pistolet', chargeur: 15, cadence: 6.6, degats: 24, tete: 40, recharge: 1.55, auto: false, vise: .15, marcheVise: .85, zoom: .84,
  dispersion: .016, dispersionVise: .0014, dispersionMouvement: .012, recul: [[.95, .06], [.95, -.10], [.9, .12], [.9, -.05]],
};
export const COUTEAU = {
  nom: 'Karambit', portee: 2.15, angle: .30,
  rapide: { duree: .46, touche: .13, degats: 35 }, lourd: { duree: .95, touche: .43, degats: 75 }, dos: 2,
};
/** premières valeurs, à régler ensemble en jouant */
export const POMPE = {
  nom: 'Pompe', chargeur: 6, cadence: 1.15, degats: 11, tete: 15, plombs: 8, portee: [7, 18, .35], recharge: 2.7, auto: false, vise: .20, marcheVise: .62, zoom: .86, meca: [.22, .62],
  dispersion: .090, dispersionVise: .064, dispersionMouvement: .012, recul: [[2.6, .12], [2.6, -.15], [2.5, .10]],
};
export const SNIPER = {
  nom: 'Sniper', chargeur: 5, cadence: .82, degats: 95, tete: 200, recharge: 2.8, auto: false, vise: .30, marcheVise: .35, zoom: .26, meca: [.20, 1.05],
  dispersion: .110, dispersionVise: 0, dispersionMouvement: .05, recul: [[3.2, .2], [3.2, -.2]],
};
export const LONGUES = { fusil: AR, pompe: POMPE, sniper: SNIPER };
export const ARMES = [AR, PISTOLET, COUTEAU];

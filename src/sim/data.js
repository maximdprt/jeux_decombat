// Catalogue et équilibrage. Toutes les valeurs de jeu sont ici : unités dans les noms (S = secondes, M = mètres).
export const VERSION = 1;
export const VIE = { pv: 100, bouclier: 100, fleurPv: 25, pierreBouclier: 25, ramassageS: 1.5, repousseS: 18, petaleUltPv: 15 };
export const MOUV = {
  rayonM: .35, hautDebout: 1.8, hautAccroupi: 1.15, marcheEscalier: .45, vitesseMax: 14.5, bonusCourseMax: 1.4,
  // sol : accélérations en m/s²
  marche: 4.8, sprint: 7.5, accroupi: 2.6, accelSol: 75, freinExces: 13, solGraceS: .05,
  // saut et chute
  gravite: 20, saut: 7.07, chuteMax: 38, tamponSautS: .12, coyoteS: .1, chuteLourdeM: 3, receptionS: .3, receptionFacteur: .65,
  // air : virage en rad/s, tap-strafe = fenêtre de virage serré à chaque changement net de direction
  airAccel: 38, airCap: 1.25, airVirage: 2, tapS: .1, tapVirage: 6.5, tapDelaiS: .4,
  // glissade : impulsion au départ, puis recharge ; sans impulsion pendant la recharge
  glisseMin: 5.8, glisseBoost: 9.4, glisseGainMax: 2.6, glisseMaxS: .95, glisseDelaiS: 1.6, glisseFin: 3.2, glisseFrein: 2, glisseVirage: 1.3, glissePente: 15, glisseDescenteMax: 12.5,
  // rebond mural : tampon = appui avant le contact, coyote = appui après l'avoir quitté
  murPorteeM: .14, murHautMinM: .6, murTamponS: .15, murCoyoteS: .15, murAttenteS: .08, murPousse: 5.8, murSaut: 6.8, murRend: .3, murDirige: 1.8, murBloqueS: .12, murMax: 3, murBaisse: .82,
  // franchissement et super glide (fenêtres avant et après la fin du geste)
  franchMinM: .5, franchMaxM: 1.6, franchS: .35, franchSortie: 6, superGlideFenetreS: .05, superGlideApresS: .034, superGlideEcartS: .034, superGlideVitesse: 12.2, superGlideSaut: 3.4,
};
export const ARMES = {
  Fusil: { nom: 'Fusil', type: 'principale', degats: 20, cadence: 600, chargeur: 30, reserve: 120, rechargeS: 2.1, auto: true, tete: 1.5, porteeM: 120, dispHanche: 1.5, dispVise: .22, dispMouv: 1.1, recul: .42, chute: [30, 65, .7], zoom: 1.35, sortieS: .35 },
  Pompe: { nom: 'Fusil à pompe', type: 'principale', degats: 12, plombs: 8, cadence: 75, chargeur: 6, reserve: 30, rechargeS: .55, parCartouche: true, tete: 1, porteeM: 45, dispHanche: 3.4, dispVise: 2.5, dispMouv: .5, recul: 2.6, chute: [8, 25, .25], zoom: 1.15, sortieS: .4 },
  Sniper: { nom: 'Sniper', type: 'principale', degats: 105, cadence: 45, chargeur: 5, reserve: 25, rechargeS: 2.8, tete: 2, porteeM: 220, dispHanche: 5, dispVise: .02, dispMouv: 1.6, recul: 3.4, chute: null, zoom: 4, lunette: true, sortieS: .5 },
  Pistolet: { nom: 'Pistolet', type: 'secondaire', degats: 26, cadence: 300, chargeur: 12, reserve: 60, rechargeS: 1.4, tete: 1.5, porteeM: 80, dispHanche: 1.1, dispVise: .3, dispMouv: .8, recul: .9, chute: [18, 40, .6], zoom: 1.25, sortieS: .22 },
  Couteaux: { nom: 'Couteau', type: 'melee', degats: 100, dos: 200, poing: 30, cadence: 100, porteeM: 1.8, zoom: 1, sortieS: .2 },
};
export const PRINCIPALES = ['Fusil', 'Pompe', 'Sniper'];
export const SKINS = {
  feu: ['Cerisier', 'Magma', 'Nebuleuse', 'Neon'], couteau: ['Acier', 'Faucheuse', 'Griffe', 'Nebuleuse', 'Neon', 'Papillon'],
  noms: { Nebuleuse: 'Nébuleuse', Neon: 'Néon' }, couleur: { Cerisier: 0xff8cc0, Magma: 0xff7a1e, Nebuleuse: 0xa864ff, Neon: 0x36f0e6, Acier: 0x7fc4ff, Faucheuse: 0x49f0a0, Griffe: 0xff7a1e, Papillon: 0xff9ccf },
};
const c = (nom, valide, regles, p) => ({ nom, valide, regles, ...p });
export const HEROS = {
  Lumen: { skin: 'Sakura', couleur: 0xf39bbb, passif: c('Pétale neuf', 'Régénère ses PV tout seul après quelques secondes sans dégâts.', 'Après 5 s, 8 PV/s jusqu’à 100', { delaiS: 5, pvParS: 8 }),
    tactique: c('Rideau de sakura', 'Un arc de pétales masque la vue. Les balles passent au travers.', '6 s, posé à 4 m', { rechargeS: 18, dureeS: 6, distanceM: 4, largeurM: 5, hautM: 2.4, arcDeg: 100, geste: 'avant' }),
    ultime: c('Jardin partagé', 'Des pétales de soin éclosent au sol. Chaque allié peut les ramasser.', '10 pétales de 15 PV, rayon 6 m, 12 s', { dureeS: 12, nombre: 10, rayonM: 6, geste: 'sol' }) },
  Nacre: { skin: 'Faucon solaire', couleur: 0xe6c275, passif: c('Appui céleste', 'Une plume sous le pied donne un deuxième saut en plein vol.', 'Recharge 12 s', { rechargeS: 12 }),
    tactique: c('Œil du faucon', 'Un petit faucon file tout droit et repère les ennemis. Il peut être détruit.', '12 m, détection à 4 m, signalés 2 s', { rechargeS: 20, distanceM: 12, vitesse: 8, detecteM: 4, signalS: 2, pv: 30, geste: 'avant' }),
    ultime: c('Cinq rémiges', 'Cinq dagues-plumes à tirer depuis l’avant-bras.', '5 plumes de 24 dégâts, 10 s', { dureeS: 10, nombre: 5, degats: 24, vitesse: 40, intervalleS: .22, geste: 'bras' }) },
  Iris: { skin: 'Éclipse', couleur: 0x57b7c4, passif: c('Phase sombre', 'Immobile, elle devient invisible. Le moindre mouvement la révèle.', 'Après 1 s, 9 s maximum, recharge 30 s', { attenteS: 1, dureeS: 9, rechargeS: 30 }),
    tactique: c('Cadre de traces', 'Un carré formé avec les doigts montre les traces de pas ennemies derrière un mur.', 'Mur à 8 m, 4 s, 6 m de profondeur', { rechargeS: 20, porteeM: 8, dureeS: 4, profondeurM: 6, coteM: 2, memoireS: 3, pasM: .6, geste: 'cadre' }),
    ultime: c('Nuit privée', 'Verrouille une cible visible : une lune et la nuit brouillent sa vision.', '20 m, 0,4 s de visée, 4 s', { porteeM: 20, verrouS: .4, dureeS: 4, geste: 'pointe' }) },
  Sirocco: { skin: 'Dune', couleur: 0xf0962e, passif: c('Réception libre', 'Se dirige mieux en l’air et n’est jamais ralenti en atterrissant.', 'Contrôle aérien ×1,5', { air: 1.5 }),
    tactique: c('Double impulsion', 'Deux doigts sur le poignet : il se déplace plus vite.', '+20 % pendant 7 s', { rechargeS: 18, dureeS: 7, vitesse: 1.2, geste: 'poignet' }),
    ultime: c('Surcadence', 'Se déplace, recharge et tire plus vite.', '+25 % vitesse et cadence, recharge ×0,7, 10 s', { dureeS: 10, vitesse: 1.25, recharge: .7, cadence: 1.25, geste: 'poignet' }) },
  Sonar: { skin: 'Singularité', couleur: 0x9a55e8, vide: true },
  Rivet: { skin: 'Basalte', couleur: 0xc8622a, passif: c('Charge lourde', 'Court un peu moins vite, mais a plus de balles par chargeur.', 'Vitesse ×0,93, chargeur ×1,2', { vitesse: .93, chargeur: 1.2 }),
    tactique: c('Trempe', 'Une pression sur le poignet ajoute une couche de bouclier.', '+25 de bouclier pendant 7 s', { rechargeS: 22, dureeS: 7, bouclier: 25, geste: 'poignet' }),
    ultime: c('Scellement', 'Ferme un passage entre deux obstacles. Cède sous les balles ou les coups.', 'Écart de 1 à 4 m, 15 impacts, 20 s', { dureeS: 20, porteeM: 8, ecartMin: 1, ecartMax: 4, hautM: 2.3, pv: 15, geste: 'paume' }) },
  Prisme: { skin: 'Cathédrale', couleur: 0x3f6bf0, passif: c('Attraction', 'Attire de loin les pierres de bouclier et les écrase dans sa main.', 'Jusqu’à 10 m', { porteeM: 10, voyageS: .45 }),
    tactique: c('Miroir de givre', 'Place un miroir de glace qui fait rebondir ses tirs et ceux de ses alliés.', '10 s, pose à 12 m, un rebond', { rechargeS: 20, dureeS: 10, porteeM: 12, largeurM: 1.4, hautM: 1.8, geste: 'avant' }),
    ultime: c('Triangle givré', 'Lance son triangle : des pointes de glace font glisser et blessent.', '2 m², 4 dégâts toutes les 0,5 s, 10 s', { dureeS: 10, porteeM: 15, coteM: 1.414, degats: 4, tickS: .5, geste: 'jet' }) },
  Mue: { skin: 'Carpe écarlate', couleur: 0xe0403c, passif: c('Courant continu', 'Enchaîner les sauts augmente sa vitesse, jusqu’à un plafond.', '+4 % par saut, maximum +16 %', { pas: .04, max: .16, fenetreS: .18, grace: .5 }),
    tactique: c('Écart', 'Une courte accélération instantanée dans la direction choisie.', '3 m, recharge 8 s', { rechargeS: 8, distanceM: 3, dureeS: .16, geste: null }),
    ultime: c('Koï vampire', 'Une carpe l’entoure : ses armes lui rendent de la vie.', '10 % des dégâts pendant 15 s', { dureeS: 15, vol: .1, geste: 'pointe' }) },
  Sourdine: { skin: 'Hermine', couleur: 0xa9e6cc, passif: c('Élan collectif', 'Ses alliés proches vont plus vite, et elle aussi.', '10 m, alliés +8 %, elle +4 % par allié', { rayonM: 10, allie: .08, soi: .04, soiMax: .12 }),
    tactique: c('Émeraude liée', 'Une petite émeraude flotte au-dessus d’un allié et le soigne. Elle peut être cassée.', '3 PV/s pendant 8 s, 18 m', { rechargeS: 18, dureeS: 8, porteeM: 18, pv: 25, pvParS: 3, geste: 'pointe' }),
    ultime: c('Sanctuaire', 'Pose une grande émeraude qui soigne les alliés autour. Elle peut être cassée.', '6 PV/s, rayon 12 m, 15 s, 160 PV', { dureeS: 15, rayonM: 12, pv: 160, pvParS: 6, porteeM: 4, geste: 'sol' }) },
  Trame: { skin: 'Cobra', couleur: 0x5fae3a, vide: true },
};
export const NOMS = Object.keys(HEROS), COMPLETS = NOMS.filter(n => !HEROS[n].vide);
// Héros jouables en partie. Les autres kits restent accessibles à l'entraînement ; ajouter un nom ici suffit à l'ouvrir.
export const ACTIFS = ['Lumen'];
export const ULT = { max: 100, parS: 1, parDegat: .04, parSoin: .04 };
export const MODES = {
  elimination: { nom: 'Élimination', court: '100 kills', taille: 5, score: 100, dureeS: 720, reapS: 3, but: 'La première équipe à 100 éliminations gagne.' },
  zones: { nom: 'Zones', court: 'Zones', taille: 5, score: 250, dureeS: 720, reapS: 4, zoneS: 60, rayonM: 5, but: 'Tenez la zone seuls : 1 point par seconde, premiers à 250.' },
  bombe: { nom: 'Pose de bombe', court: 'Bombe', taille: 5, manches: 7, echange: 6, mancheS: 100, poseS: 3.5, desamorceS: 6, mecheS: 40, manche: true, but: 'Attaquants : posez la bombe. Défenseurs : empêchez-les ou désamorcez-la.' },
  duel: { nom: 'Duel', court: 'Duel', taille: 1, manches: 5, mancheS: 90, manche: true, but: 'Une vie par manche. L’hôte règle tout.' },
  entrainement: { nom: 'Entraînement', court: 'Entraînement', taille: 1, score: 0, dureeS: 0, reapS: 1.5, but: 'Testez tout, sans limite ni recharge.' },
};
export const DIFF = { facile: { nom: 'Facile', reactS: .62, erreur: 5.2, suivi: 3.2, rebond: .08 }, normal: { nom: 'Normal', reactS: .38, erreur: 3, suivi: 5, rebond: .25 }, difficile: { nom: 'Difficile', reactS: .22, erreur: 1.7, suivi: 8, rebond: .45 } };
export const chargeur = (arme, heros) => Math.round(ARMES[arme].chargeur * (heros === 'Rivet' ? HEROS.Rivet.passif.chargeur : 1));

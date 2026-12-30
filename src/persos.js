// Les dix personnages : nom, tenue de combat et capacités, d'après les consignes de Reyn.
export const PERSOS = {
  lumen: { nom: 'Lumen', passif: ['Sève', 'Après 4,5 s sans dégât, sa vie remonte toute seule.'], tact: { nom: 'Rideau de pétales', d: 'Un arc de pétales cache la vue. Les balles passent à travers.', cd: 18 }, ult: { nom: 'Champ de fleurs', d: 'Des fleurs au sol à ramasser pour se soigner.' } },
  nacre: { nom: 'Nacre', passif: ['Second envol', 'Un deuxième saut toutes les 12 s.'], tact: { nom: 'Faucon', d: 'Il file 13 m tout droit et révèle l\'ennemi. Destructible.', cd: 16 }, ult: { nom: 'Dagues plumes', d: 'Cinq plumes à tirer avec le clic gauche.' } },
  iris: { nom: 'Iris', passif: ['Voile', 'Immobile, elle devient invisible jusqu\'à 9 s. Recharge 30 s.'], tact: { nom: 'Fenêtre', d: 'Un trou dans un mur : on voit à travers, d\'un seul côté.', cd: 18 }, ult: { nom: 'Pleine lune', d: 'Verrouille un ennemi en vue et l\'aveugle.' } },
  sirocco: { nom: 'Sirocco', passif: ['Pieds légers', 'Aucun ralentissement à l\'atterrissage, meilleur contrôle en l\'air.'], tact: { nom: 'Coup de vent', d: 'Se déplace plus vite pendant 7 s.', cd: 18 }, ult: { nom: 'Tempête', d: 'Recharge, court et tire plus vite pendant 10 s.' } },
  rivet: { nom: 'Rivet', passif: ['Lourd', 'Court un peu moins vite, mais a 36 balles par chargeur.'], tact: { nom: 'Trempe', d: '25 de bouclier en plus pendant 7 s.', cd: 20 }, ult: { nom: 'Mur de lave', d: 'Bouche le passage entre deux murs. Cède après 15 balles.' } },
  prisme: { nom: 'Prisme', passif: ['Attraction', 'F attire une pierre de bouclier à moins de 10 m.'], tact: { nom: 'Miroir', d: 'Un miroir à orienter à la molette, qui renvoie tes balles.', cd: 16 }, ult: { nom: 'Piège de glace', d: 'Un sol à pics qui fait glisser et blesse.' } },
  mue: { nom: 'Mue', passif: ['Remontée', 'Enchaîner les sauts la fait accélérer.'], tact: { nom: 'Ruée', d: 'Une esquive courte dans n\'importe quelle direction.', cd: 9 }, ult: { nom: 'Carpe koï', d: '10 % des dégâts infligés rendus en vie pendant 15 s.' } },
  sourdine: { nom: 'Sourdine', passif: ['Meute', 'Accélère les alliés proches. Sans effet en 1 contre 1.'], tact: { nom: 'Émeraude', d: 'Une pierre soigne, tant qu\'elle n\'est pas cassée.', cd: 18 }, ult: { nom: 'Grand cristal', d: 'Un cristal soigne à 10 m autour. Destructible.' } },
  sonar: { nom: 'Sonar' }, trame: { nom: 'Trame' },
};
export const ORDRE = ['lumen', 'nacre', 'iris', 'sirocco', 'rivet', 'prisme', 'mue', 'sourdine', 'sonar', 'trame'];

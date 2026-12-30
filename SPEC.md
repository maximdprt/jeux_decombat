> Plan d'origine, issu des 50 questions. Les fiches de pouvoirs reçues ensuite l'ont complété : `src/sim/data.js` et `README.md` font foi.

# REYN : plan du jeu

FPS futuriste en ligne, dans le navigateur : les mouvements d'Apex, des personnages à sorts façon Valorant.

« À valider » signale une proposition de Claude, pas encore confirmée.

## Bases

- Vue à la première personne, sur navigateur PC, en 3D avec Three.js.
- D'abord pour jouer entre potes. Équipe de 2, tout est poussé sur ce dépôt GitHub.
- Site du jeu sur Vercel. Budget presque nul.
- Style dessiné pour tout le jeu, armes comprises (les pistolets actuels, réalistes, sont à aligner).
- Touches ZQSD par défaut, toutes modifiables.

## Mouvements

- Vitesse proche d'Apex : sprint, saut, franchissement, glissade.
- Super glide à la fin d'un franchissement, timing très serré.
- Rebond sur les murs (wall jump), sans course sur mur. L'image de référence qui montre un appui au mur sert pour le rebond.
- Glissade : élan au départ, court délai avant le suivant, accélère en descente.
- Air strafe et bunny hop, sans double saut ni grappin.
- On tire un peu moins précisément en bougeant ; viser réduit la pénalité.

## Armes

- On porte 1 arme principale (fusil, pompe ou sniper), 1 pistolet et 1 couteau, choisis à chaque réapparition.
- Marqueur, son et chiffres de dégâts quand on touche.

| Arme | Règle | Valeurs de départ (à valider) |
|---|---|---|
| Fusil | Automatique, tue en environ 1 s | 14 dégâts, 10 tirs par seconde |
| Sniper | 1 tir à la tête, 2 au corps | 160 tête, 80 corps |
| Couteau | 1 coup dans le dos, 2 de face | 150 dos, 75 face |
| Pompe | À régler en test | |
| Pistolet | À régler en test | |

## Vie et bouclier

- 100 PV et 50 de bouclier. Rien ne remonte tout seul (à valider).
- **Pierre :** enfoncée dans le sol. Le personnage la ramasse et l'écrase dans sa main : bouclier.
- **Fleur :** le personnage la cueille, arrache un pétale, le mange, puis jette le reste : vie.
- Chaque animation dure environ 1,5 s et doit rester fluide.
- À valider : on peut marcher pendant l'animation mais pas tirer, tirer l'annule, et l'objet repousse en 20 s.

## Personnages

- 1 sort, 1 passif et 1 ultime chacun. Le sort se recharge avec le temps, l'ultime avec les kills.
- Objectif de 10 personnages ; 5 sont en cours de création par l'équipe.
- Un personnage ne peut être pris qu'une fois par équipe : il en faut au moins 5 pour le 5v5.
- Sorts surtout utilitaires. Ceux qui blessent font peu de dégâts et demandent de l'adresse.

### Sorts retenus

- **Cadre :** il forme un carré avec ses doigts et voit les ennemis à travers les murs.
- **Papillon :** lancé depuis la main, il fait un tour rapide autour du joueur. À valider : lancer en 0,3 s, rayon de 12 m, tour en 1 s, ennemis marqués 1,5 s, destructible.
- **Disque de vent :** part tout droit en tanguant, sans contrôle. S'il touche, il bloque les deux pieds de l'ennemi 1 à 2 s. À valider : 10 dégâts.
- **Portail lunaire :** marque lancée à courte distance. Dès qu'elle touche le sol, on a 3 s pour s'y téléporter en rappuyant sur la touche du sort, ou l'ignorer.
- **Arc de pétales :** petit mur en arc de cercle qui bloque la vue 5 s, mais pas les balles.

### Ultimes retenus

- **Jardin sacré :** des pétales tombent du ciel et font pousser des fleurs de soin.
- **Ligne de vent :** ligne d'environ 10 m qui, après 3 s, ramène vers elle les joueurs des deux côtés, sans les étourdir. À valider : ligne visible au sol pendant les 3 s, aucun dégât, évitable avec un rebond ou une glissade.

### À définir

- Passifs, et répartition des sorts entre les personnages.

## Modes, par ordre de construction

1. **100 kills, 5v5 :** première équipe à 100, limite de 12 min, réapparition en 3 s. Au temps, le meilleur score gagne.
2. **Duels 1v1 et 2v2 :** l'hôte règle tout.
3. **Zones, 5v5 :** une zone qui change chaque minute, 1 point par seconde, première équipe à 250, bloquée si les deux équipes y sont.
4. **Pose de bombe, 5v5 :** 2 sites, manches de 1 min 40, première équipe à 7, changement de côté après 6 manches, armes libres à chaque manche.

Le mode zones remplace la capture de drapeau. L'ordre des modes 2 à 4 est à valider.

## Carte

- La Ville en premier : place centrale, passerelle, deux escaliers, bus, kiosque, cerisiers, nuit pluvieuse et lune brisée.
- La Zone en montagne ensuite.

## En ligne

- Un joueur héberge la partie ; s'il part, elle s'arrête.
- On crée une partie avec un code, et une liste montre toutes les parties créées.
- Pas de compte, juste un pseudo.
- Des bots remplacent les joueurs manquants.
- À valider : Supabase pour la liste des parties et la mise en relation des joueurs.

## Skins

- Cerisier, Magma, Néon et Nébuleuse pour les 4 armes à feu ; 6 couteaux.
- Tous débloqués au début.
- Chaque skin change le look, les tirs, les sons et l'effet de kill, sans aucun avantage.

## Plus tard

- Ranked (demandera un serveur dédié, plus juste qu'un joueur hôte), progression, Zone en montagne.

## Première version réussie si

- Deux personnes sur deux ordinateurs rejoignent la même partie avec un code.
- Elles jouent un 100 kills complet sur la Ville, complété par des bots, jusqu'à l'écran de victoire.
- Glissade, rebond, bunny hop et super glide fonctionnent.
- Les 5 types d'armes, les fleurs, les pierres et 5 personnages fonctionnent.
- Le jeu tient 60 images par seconde sur un PC portable récent.

## Étapes

1. Mouvements et tir sur une carte grise.
2. Carte Ville, armes 3D et skins.
3. Soins, personnages et sorts.
4. Bots et mode 100 kills.
5. Parties en ligne, code et liste.
6. Mise en ligne sur Vercel, puis les autres modes.

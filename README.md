# REYN

FPS en équipe dans le navigateur : mouvements rapides, pouvoirs de personnages, parties en ligne avec un code. Three.js, Vite et Vercel.

## Jouer

- **Contre des bots** : Jouer → Partie rapide → un personnage → une arme → Déployer.
- **Avec des amis** : En ligne avec des amis → Créer, puis envoyer le code ou le lien. On peut rejoindre en cours de partie.
- **Entraînement** : pouvoirs sans recharge, cibles, mur plein, passage à fermer, haies, tour de 4 m. Les outils sont dans la pause (Échap).

| Action | AZERTY | QWERTY |
|---|---|---|
| Bouger (la course est automatique), marcher | ZQSD, Maj | WASD, Maj |
| Sauter, repousser un mur | Espace | Espace |
| Grimper et s'accrocher, lâcher | Z contre un mur, S | W contre un mur, S |
| Glisser en courant, s'accroupir à l'arrêt, se relever | Ctrl ou C (une pression) | C (Ctrl + W ferme l'onglet) |
| Couteau : coup rapide, coup lourd | Clic gauche, clic droit | idem |
| Tactique, ultime | A, X | Q, X |
| Ramasser, poser, désamorcer | E | E |
| Inspecter, coup de poing, recharger | F, V, R | F, V, R |
| Armes | 1, 2, 3 ou molette | idem |
| Changer de personnage, scores | B, Tab | B, Tab |

Tout est modifiable dans Options. Glissade parfaite : accroupi dans les 0,22 s autour de la fin d'un rebord. On court plus vite au couteau.

Les mouvements, la tenue des armes et les gestes au couteau reprennent les règles et les réglages du prototype REYN de Celestin (reyn-celestin.vercel.app).

## Lancer le projet

Node 22 :

```bash
npm install
npm run dev      # http://localhost:5173, avec les API de mise en relation
npm test         # 69 essais des règles
npm run build    # version de production dans dist/
```

Essai à deux navigateurs (Chrome installé, serveur lancé) : `node tests/enligne.mjs`, puis `node tests/enligne.mjs --relais`.

## Où changer quoi

| Fichier | Contenu |
|---|---|
| `src/sim/data.js` | Tout l'équilibrage : armes, mouvements, pouvoirs, modes, bots |
| `src/sim/maps.js` | Volumes, rampes, ressources, départs, zones et sites des cartes |
| `src/sim/move.js` | Contrôleur de mouvement |
| `src/sim/sim.js` | Dégâts, pouvoirs, manches, scores (tourne chez l'hôte) |
| `src/sim/bots.js` | Comportement des bots |
| `src/client/` | Rendu, bras, effets, sons, interface, réseau |
| `api/` | Liste des parties, mise en relation, relais de secours |
| `tools/` | Scripts Blender et images |

### Remplacer un modèle 3D

- Personnage : `public/assets/perso/Nom.glb` et `Nom.webp`. Garder les os `bassin, torse, tete, brasG, avantG, mainG, cuisseG, tibiaG, piedG` (et `D`), `tissu`, et leurs positions dans `rigs.json`.
- Arme : `public/assets/armes/Type_Finition.glb`, origine à la poignée, canon vers -Z.
- Régénérer depuis les images : `pip install bpy rembg onnxruntime opencv-python-headless scipy scikit-image`, puis les scripts `tools/1_…` à `5_…` dans l'ordre.

## Choix faits quand deux consignes se contredisaient

| Sujet | Retenu | Raison |
|---|---|---|
| Modes | 100 éliminations et zones à 250 en 5 contre 5, bombe, duels, entraînement | Réponses de l'équipe, plus précises que la V1 proposée |
| Doublons | Un personnage par équipe, sauf à l'entraînement | Réponse de l'équipe |
| Couteau | 1 coup dans le dos, 2 de face | Réponse de l'équipe |
| Points de vie | 100 PV et 100 de bouclier | Dernières fiches de pouvoirs |
| Soins | Fleur mangée et pierre écrasée en 1,5 s ; pétales de l'ultime de Lumen au contact | Les deux demandes |

## Limites connues

- L'hôte fait tourner la partie dans son onglet : s'il ferme, elle s'arrête, et il n'a aucune latence. Ce n'est pas adapté à du classé.
- L'hôte vérifie tirs, dégâts, munitions, pouvoirs et vitesse maximale. La position vient du joueur : un tricheur motivé garde une marge.
- Connexion directe entre joueurs ; si une box la bloque, un relais Vercel prend la suite, avec plus de latence.
- Les modèles sont sculptés automatiquement depuis les planches 2D. Ils sont fidèles de face, de dos et de profil, plus simples entre les deux.
- Les bots de Prisme n'utilisent pas le miroir.
- Sonar et Trame n'ont pas de pouvoirs : ils sont réservés à l'entraînement.
- Les images par seconde n'ont pas été mesurées sur une vraie carte graphique. Trois niveaux de qualité sont disponibles.

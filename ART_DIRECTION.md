# Direction artistique REYN

Style retenu : compétitif stylisé, lumineux, adulte. Textures simples comme `01_FPS`, volumes comme `02_Marina`, silhouettes comme `03_Agents`. Fil conducteur : cobalt, orange, et les deux barres obliques « // ».

État : scène Marina validée dans les grandes lignes, devenue le rendu par défaut. Dix agents, quatre armes, quatre couteaux et tous les pouvoirs sont à ce style. Le menu et la carte Ville restent à refaire.

## Essayer

- Le jeu s'ouvre sur la Marina. L'ancien rendu reste là : menu, « Rendu », ou `?da=ancien`.
- En local : `npm install`, `npm run dev`, puis `http://localhost:5173/`.
- Comparer les tons : `&ton=neutre` (choisi), `&ton=aces`, `&ton=agx`, `&ton=aucun`.

## Ce qui ne bouge pas

Le plan `src/arene_plan.js` reste la seule source des collisions. La Marina habille chacun de ses blocs sans en ajouter, en déplacer ni en agrandir. Déplacements, recul et dégâts de l'AR et du pistolet, durées des pouvoirs et commandes sont communs aux deux versions. Seule différence de jeu, demandée le 30/12 : dans la Marina, l'adversaire est 10 % plus grand et ses zones de touche 18 % plus larges.

## Références et fichiers

| Planche | Ce qu'on en tire | Fichiers |
|---|---|---|
| 01_FPS | Pavés crème et lavande, hôtel corail, pont cobalt, ombres nettes de palmiers, ciel peint, fusil ivoire | `src/marina.js`, `outils/blender/marina/marina.py`, `tex.py`, `ciel.py`, `fusil.py` |
| 02_Marina | Arcades, balustres, tuiles, bougainvillées, blocs crème à triangle orange, cubes cobalt | `outils/blender/marina/marina.py` |
| 03_Agents | Silhouettes des dix agents | `public/perso/*_da*`, `src/perso.js` |
| 04_Capacites | Matières et formes des effets ; aucun pouvoir n'en est déduit | `src/pouvoirs_da.js`, `src/portail.js` (Fenêtre d'Iris) |
| 05_Menu | Couleurs seulement ; la mise en page est reportée après validation | `index.html` |
| 06_HUD | Portraits, score, plan rond, vie, pouvoirs, munitions | `src/hud_da.js` |
| 07_Arsenal | AR, pistolet, pompe, précision, quatre couteaux | `outils/blender/marina/armes_da.py`, `src/couteaux.js` |

## Couleurs (sRGB)

| Rôle | Valeur |
|---|---|
| Cobalt | `#1735B8` (interface), `#1F45CC` (décor au soleil) |
| Orange | `#FF720A` |
| Ivoire | `#F3F1E9` |
| Graphite | `#192130` (interface), `#2B3040` (armes) |
| Corail | `#F2947E` |
| Cyan (Iris) | `#22D9DF`, `#5DF2F4` |
| Danger | `#FF405C` |

## Matières et lumière

- Couleurs peintes et bords chanfreinés. Aucune texture photo, aucun contour noir.
- Rugosité : enduit 0,84 ; pavés 0,74 ; peinture lisse et coques 0,44 à 0,52.
- Soleil chaud (`#FFF4E2` environ, intensité 4,2) à 46° de hauteur. Son ombre sur le décor est dessinée une seule fois, en 4096 points, au chargement.
- Lumière douce du ciel et rebonds colorés précalculés dans Blender : image pour les grandes surfaces, valeur par sommet pour les détails.
- Pas de halo, de grain, de flou de mouvement, de vignettage ni de reflet d'objectif.
- Textures de couleur en sRGB ; relief, rugosité et lumière en données brutes.

## Correspondance des blocs du jeu

| Bloc de collision | Habillage |
|---|---|
| Passages surélevés | Ponts cobalt, avec arcs dans la hauteur libre |
| Plateforme centrale et ses rampes | Terrasse de pierre, escalier qui suit la pente |
| Longues pentes | Pente de pierre lisse à bandes peintes |
| Conteneurs | Caisses cobalt ou orange marquées « // » |
| Murets | Blocs crème à triangle orange |
| Petites caisses | Cubes cobalt |
| Murs intermédiaires | Murs crème ou corail à arcs aveugles, tuiles et volets |
| Murs du fond et de gauche | Hôtel corail, maisons à arcades |
| Murs côté mer | Balustrade, piliers et coupe-vent vitré, à l'emplacement exact du mur |

Le garde-corps du pont et les plantes au sol dans l'aire de jeu ont été écartés : ils auraient fait croire à un abri qui n'existe pas.

## Mesures (30/12/2026)

Site en ligne, qualité haute, 1920 × 1080, NVIDIA RTX 4060 Ti, navigateur intégré de l'application Claude (Direct3D 11). Mêmes caméras, 200 images par point de vue, carte graphique attendue à chaque image.

| Point de vue | Avant, médiane (95e centile) | Après, médiane (95e centile) | Dessins | Triangles |
|---|---|---|---|---|
| À découvert | 1,5 ms (1,7) | 1,8 ms (2,2) | 30 → 33 | 254 000 → 338 000 |
| Sous le pont | 1,4 ms (1,6) | 1,7 ms (2,0) | 33 → 36 | 254 000 → 339 000 |
| Plateforme | 1,3 ms (1,5) | 1,6 ms (1,8) | 30 → 33 | 254 000 → 338 000 |

Après l'ajout des dix agents, des armes et des pouvoirs (même machine, mêmes réglages) : 2,5 ms de médiane face à un adversaire (95e centile 3,8), 4,5 ms avec la Fenêtre d'Iris ouverte (95e centile 5,3, pire image 7,5), car la scène est alors dessinée deux fois.

Aucune mesure n'existe encore sur une carte graphique plus faible.

## Écarts avec les planches

- Le pont n'a ni garde-corps ni grande arche : la hauteur libre du jeu est de 3 m et un garde-corps ferait croire à un abri.
- Pas d'eau, de fontaine ni de plantes dans l'aire de jeu : elles changeraient le plan.
- Côté mer, un coupe-vent vitré marque le mur de jeu.
- Dos et côtés des agents : déduits de la seule vue de face disponible.
- Contour ennemi : prévu pour l'adversaire ; le jeu n'a pas encore d'alliés.

## Agents : du dessin au volume

1. Volume dense tiré du dessin (`tsg_da.py`, `etapes.py`, `dec1.py`, `dec2.py`), puis allégé à 26 000 triangles (`alleger.py`).
2. Repères dessin ↔ volume (`reperes_*.py`), peinture projetée, dos déduit (`habiller3.py`, réglages par agent dans `fiches8.py`).
3. Relief fin du volume dense reporté en carte de normales (`relief.py`).
4. Squelette, puis séparation bras / corps par coupe minimale dans les creux, trous rebouchés (`squelette_da.py`, `export_perso_da.py`). `pose.py` montre le résultat plié.

## Valeurs à confirmer

Le fusil à pompe et le fusil de précision sont nouveaux : dégâts, cadence et portée (`src/reglages.js`, `POMPE` et `SNIPER`) sont une première proposition, pas une décision.

## Ressources provisoires

- Dos des dix agents : déduit de la vue de face, faute de dessin de dos.
- Carte Ville et menu : ancien style.

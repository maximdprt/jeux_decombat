# Direction artistique REYN

Style retenu : compétitif stylisé, lumineux, adulte. Textures simples comme `01_FPS`, volumes comme `02_Marina`, silhouettes comme `03_Agents`. Fil conducteur : cobalt, orange, et les deux barres obliques « // ».

État : phases 1 et 2 seulement (scène témoin). Les autres cartes, agents, armes et menus attendent la validation du rendu.

## Essayer

- Nouvelle scène : ajouter `?da=marina` à l'adresse.
- Ancien rendu : la même adresse sans ce mot. Rien n'y change.
- En local : `npm install`, `npm run dev`, puis `http://localhost:5173/?da=marina`.
- Comparer les tons : `&ton=neutre` (choisi), `&ton=aces`, `&ton=agx`, `&ton=aucun`.

## Ce qui ne bouge pas

Le plan `src/arene_plan.js` reste la seule source des collisions. La Marina habille chacun de ses blocs sans en ajouter, en déplacer ni en agrandir. Déplacements, recul, cadence, dégâts, durées, réseau et commandes sont les mêmes fichiers dans les deux versions.

## Références et fichiers

| Planche | Ce qu'on en tire | Fichiers |
|---|---|---|
| 01_FPS | Pavés crème et lavande, hôtel corail, pont cobalt, ombres nettes de palmiers, ciel peint, fusil ivoire | `src/marina.js`, `outils/blender/marina/marina.py`, `tex.py`, `ciel.py`, `fusil.py` |
| 02_Marina | Arcades, balustres, tuiles, bougainvillées, blocs crème à triangle orange, cubes cobalt | `outils/blender/marina/marina.py` |
| 03_Agents | Silhouettes d'Iris et de Rivet | `public/perso/*_da*`, `src/perso.js` |
| 04_Capacites | Matières et formes des effets ; aucun pouvoir n'en est déduit | `src/capacites.js` (`fenetreDA`) |
| 05_Menu | Reporté après validation | `index.html` |
| 06_HUD | Portraits, score, plan rond, vie, pouvoirs, munitions | `src/hud_da.js` |
| 07_Arsenal | Reporté après validation | aucun |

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

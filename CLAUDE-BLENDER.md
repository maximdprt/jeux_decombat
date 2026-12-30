# REYN — Mission Claude + Blender • personnages, mains, armes et décors

Tu as accès à Blender et au dépôt https://github.com/maximdprt/jeux_decombat.git. Pars du dernier main, vérifie le statut Git et travaille sur une branche dédiée. Fais le travail dans Blender, exporte, intègre dans le navigateur, teste et livre les sources. Je veux une vraie refonte artistique du FPS existant. Conserve les changements de mouvement et le gameplay déjà en place. Ne réinitialise pas le dépôt. Ne déploie pas sur Vercel.

## 1. Ce qui compte le plus

Sur une capture de gameplay, mes yeux vont d’abord aux doigts et à la manche du bras de soutien, au dessus de l’arme et au viseur. En combat, je dois identifier un héros de dos en moins d’une seconde. Au menu, un tour complet du modèle doit résister à une inspection de profil. Priorise ces trois situations dans cet ordre. Vise la fluidité d’un FPS de mouvement moderne et une anatomie crédible, dans l’identité propre à REYN. Ne copie aucun héros, modèle, son ou animation d’Apex. N’importe pas de mannequin Unreal sans droits vérifiés pour un jeu Three.js distribué sur le Web. Crée une base originale ou documente la provenance et la licence d’une base autorisée.

Les archives de références facultatives REYN-Claude-Complet.zip et REYN-FX.zip contiennent des images, films de concept et d’anciennes consignes. Traite-les comme références visuelles. Les modes, les cartes, les stats et les contrôles du dépôt actuel priment sur les anciens documents. Les valeurs d’équilibrage ne sont pas à modifier. Ne crée pas de kit pour Sonar ou Trame.

## 2. Audit et contrat à conserver

1. Lis README.md, SPEC.md, package.json, vercel.json, tools/2_personnages.py, tools/3_armes_mains.py, tools/4_decor.py ainsi que src/client/rig.js, suit.js, armes.js, weapon-model.js, jeu.js, vitrine.js, monde.js et textures.js. Inspecte au moins Lumen, Nacre et Rivet dans Blender. Lis les données de public/assets/perso/rigs.json et public/assets/armes/armes.json. Rends un état initial du nombre de triangles, os, matériaux, dimensions et poids en octets.
2. Le projet est un FPS navigateur Three.js et Vite avec simulation partagée et réseau. Garde son moteur, ses identifiants, ses menus en français, les salons, le relais et le fonctionnement local. Préserve les matchs, le HUD, les huit kits complets, les dix personnages d’entraînement et les équipements sélectionnés. Ne modifie pas les collisions pour masquer un problème de rendu.
3. Les silhouettes existantes ont des détails peints, parfois étirés latéralement et des ombres déjà incorporées. Repars de volumes anatomiques, coupe les vêtements en vraies pièces, refais les UV et les matériaux. Ne relance pas simplement les anciens scripts de génération.
4. Le client charge actuellement /assets/perso/{nom}.glb, {nom}.webp et rigs.json. Le constructeur Hero clone le squelette avec SkeletonUtils, cherche rig et mémorise les os. Il remplace les matériaux et suppose un maillage principal. L’équipement procédural de suit.js utilise ce squelette. Si tu ajoutes plusieurs meshes ou des shaders PBR, crée un chemin v2 explicite pour ne pas écraser leurs matériaux et ne pas doubler les accessoires. Adapter également contours, invisibilité, éclairage, aperçu et libération mémoire pour tous les meshes.
5. Conserve bassin, torse, tete, brasG/D, avantG/D, mainG/D, cuisseG/D, tibiaG/D, piedG/D et tissu quand présent. Inspecte les axes de repos. Ajoute clavicule, cou, torsion, doigts et vêtements via une table de correspondance versionnée. Réexporte les positions en espace de repos de chaque personnage et vérifie l’IK. Ne renomme pas silencieusement les os. Conserve les limites de portée du squelette. Après import Three.js, +Y est vertical, une unité vaut un mètre et l’arme vise vers -Z. Évite une double conversion Blender/glTF.
6. L’arme actuelle est un Mesh racine avec geometry.boundingBox et userData.id, muzzle et len. makeWeapon() et animateAction() utilisent une pièce mobile enfant. Les armes à feu sont procédurales, les couteaux utilisent leurs GLB. Un nouveau GLB ne sera donc pas affiché en le copiant simplement dans public. Prévois un adaptateur chargé à la demande, calcule la boîte englobante locale de l’ensemble et remplace les hypothèses children[0] par des nœuds nommés. Conserve le modèle procédural si le fichier v2 manque. Aucun doublon mesh de repli + mesh final. Ne déclenche jamais une requête 404 volontaire à chaque changement d’arme.
7. Utilise un manifeste avec version, nom exact, URL, LOD, matériaux, points d’attache, clips et échelle. Dans public ne livre que les fichiers utiles au runtime. Place les .blend, textures de travail et exports lourds hors public. Ne remplace les anciens fichiers qu’après comparaison. Ne publie pas les .blend volumineux dans Git sans stratégie de stockage approuvée.

## 3. Premier lot jouable obligatoire

Termine d’abord Lumen + fusil Cerisier + bras FPS sur Zone et Ville. Crée un fichier .blend organisé, une scène d’éclairage neutre, un rendu 360°, une exportation reproductible en mode headless, un import réel dans le jeu et une capture de profil, vue FPS et visée. Compare avec l’ancienne version. Corrige tous les doigts traversants, le flottement et les problèmes de scale. Étends ensuite aux neuf autres personnages et à toutes les familles. Ne livre pas uniquement ce premier lot si le reste peut être produit.

### Bras et gestes

- Squelette FPS indépendant du corps distant. Inclure une partie du bras au-delà de l’épaule hors champ, une manche fermée, une couture intérieure, les os radius et ulna suggérés par les volumes, le pli du poignet, le pouce opposable et les phalanges. Ajouter des boucles de déformation au coude et à chaque articulation. Vérifier la flexion forte sans perte de volume. Séparer gant, peau, cuir, métal et textile.
- Placer sur chaque arme des repères grip_R, support_L, muzzle, sight, magazine, ejection et action. Paume dominante en prise sur la poignée, pouce enveloppant, index au repos le long du corps puis fléchi au tir. Main faible sous le garde-main, coude dirigé vers le bas. Pistolet tenu à deux mains, lame tenue par la poignée. Sur le pompe, la main suit la pièce coulissante. Éviter la symétrie artificielle. En visée, aligner l’œil, le viseur et la cible du HUD à tous les formats.
- Fabrique idle respiré, marche, sprint, entrée/sortie de glissade, décollage, chute, réception, franchissement, appui mural, passage hanche/visée, tir isolé et rafale, changement d’arme, inspection, recharge tactique et vide, mêlée et gestes des pouvoirs. Le coude amortit, l’épaule accompagne, la caméra ne prend pas tout le recul de l’arme.
- Synchronise événements visuels avec les durées des données du jeu. Le changement de chargeur doit montrer la main quitter le garde-main, saisir l’ancien, le sortir, aligner le nouveau, verrouiller, reprendre l’appui. Vérifier interruption, changement d’arme, mort, lag, rafale et bonus de vitesse. Aucun ajout de munition, dégâts ou déplacement piloté par l’animation. Prévoir des transitions de 60 à 160 ms selon le geste.
- Revoir chaque pose en 16:9, 21:9 et 4:3, FOV bas et haut, en mouvement et contre un mur. Aucun poignet vide, doigt détaché, canon dans le cadre supérieur ou bras qui masque le réticule. Contrôler à vitesse 0,25× puis réelle.

## 4. Personnages et costumes

Crée un squelette de référence partagé et plusieurs proportions compatibles. Garde les visages, couleurs de peau, morphologies et coiffures propres à chaque héros. La face des planches fait foi si un accessoire change de côté. Modélise les paupières, lèvres, oreilles, verres de visière légèrement teintés, attaches, relief des cheveux et semelles. Gérer les mèches par volumes et cartes alpha testées. Éviter la transparence triée en cascade. Donner de l’épaisseur aux capes et une doublure visible en mouvement.

| Personnage | Travail distinctif | Vérification animée |
|---|---|---|
| Lumen | Haori blanc et rose, pétales en couches aux épaules, obi tressé, branches de cerisier brodées, visière rose. | Aucun pétale dans les joues en visée. Les bras restent lisibles lors des soins. |
| Nacre | Ivoire et or brossé, rémiges articulées, armure de hanches, tresse lestée. | Cinq dagues au départ. L’avant-bras opposé soutient le tir. |
| Iris | Croissant argenté, combinaison pétrole, cape étoilée asymétrique et bagues. | Deux L des doigts forment le cadre. Le mur reste opaque et seules les empreintes sont révélées. |
| Sirocco | Mousseline safran, pantalon drapé, bandes de mollet et peau visible. | L’écharpe suit l’élan et s’amortit en réception. Pas de choc lourd. |
| Sonar | Disque d’accrétion noir et violet, épaules orbitales, tresses. | Le vide central reste noir en plein jour et l’anneau demeure décoratif. |
| Rivet | Tablier fendu bordeaux, épaulière de basalte massive, cuivre et barbe grise. | Cuisses libres en glissade, poignet accessible au déclenchement du surplus. |
| Prisme | Vitrail bleu enchâssé, long manteau structuré, monocle et triangle de poitrine détachable. | Enlever le triangle au lancer et le restaurer au bon moment. |
| Mue | Carpe brodée, panneau laqué rouge, pans-nageoires, cheveux argent. | Réaction secondaire au dash et aux sauts, pas de cape à travers les jambes. |
| Sourdine | Fausse fourrure claire, mèches groupées, manchettes menthe facettées. | Aucun écrêtage de la visière en visée, main de ciblage lisible. |
| Trame | Cobra émeraude enroulé, large col à écailles, bordures or et cheveux roux. | Le col accompagne le torse sans tourner avec la tête. Aucun pouvoir ajouté. |

Produis les animations à la troisième personne avec bassin moteur, transfert d’appuis, contre-rotation des épaules, pieds plantés, foulées avant/arrière et latérales, rotation sur place, variation de hauteur, IK des mains, transition saut-glissade, chute et mort. Le déplacement mondial appartient à la simulation. Les clips restent sur place. Ne mélange pas deux systèmes concurrents sur les mêmes os. Tester deux clones du même héros qui exécutent des gestes différents.

## 5. Armes et décors

Les familles prioritaires sont Pistolet, Fusil, Pompe, Sniper et Couteaux. Garde une silhouette réaliste sous les motifs. Donner une véritable profondeur au boîtier, au garde-main, aux mires, aux vis, au caoutchouc et aux pièces mobiles. Un seul modèle de haute qualité par famille avec emplacements de personnalisation, puis les quatre finitions Cerisier, Magma, Nebuleuse, Neon. Conserver les six variantes existantes de couteaux. Les films de REYN-FX donnent l’intention du dragon, du vortex, des pétales et de l’énergie cyan. Éviter les motifs de face étirés sur le dessus. Utiliser des UV dédiées, des masques d’émission et de petits volumes sculptés. Les effets ne doivent révéler personne ni masquer la vue.

Zone doit faire sentir le poids du béton préfabriqué, l’usure directionnelle des rampes, les joints, grilles et chants peints. Ville doit gagner en profondeur par les vitrines, la pluie, le métal humide, les reflets localisés, les cerisiers, le bus et la passerelle. Réutilise les coordonnées de src/sim/maps.js et la génération de monde.js. Garde une lecture claire des limites franchissables. Un détail décoratif n’introduit pas de nouvelle couverture invisible. Prépare des modules avec pivots au sol, matériaux partagés et instances.

## 6. Budgets Web et validation

Objectifs initiaux à confirmer par profilage. Viser 35–55 k triangles par héros proche, 15–25 k à distance moyenne et 5–9 k loin, hors bras FPS. Limiter les appels de rendu par matériaux et regrouper les surfaces opaques. Prévoir 20–35 k triangles pour les deux bras et 15–35 k pour l’arme FPS. Simplifier la version portée par les adversaires. Atlas 2K pour le premier plan, 1K ou moins ailleurs. Base color et émission en sRGB, données normales, AO, rugosité et métal en linéaire. Pas de lumière directionnelle peinte dans l’albédo. Éviter le blanc pur et le métal sur tout le textile. Ne pas compresser en KTX2, Draco ou Meshopt sans installer et vérifier le décodeur dans le build Vercel.

- Au chargement, ne pas précharger tous les modèles haut niveau. Afficher un LOD léger puis remplacer sans saut de pose. Partager géométries et textures mais pas les squelettes animés. Libérer les ressources non partagées au retour menu.
- Automatiser les exports avec un script Python Blender. Valider dimensions, présence des os, points d’attache, valeurs finies, poids normalisés, normales, tangentes, matériaux et clips. Réimporter le GLB dans un projet vide puis dans Three.js.
- Exécuter npm ci avec Node 22, npm test, npm run build, puis node tools/dev-server.mjs --dist. Dans un second terminal exécuter node tests/entrainement.mjs puis node tests/enligne.mjs et node tests/enligne.mjs --relais avec Chrome. Vérifier sur chaque carte la console, les 404, le salon, le tir, la recharge, les ombres, le camouflage et deux retours au menu.
- Fournir un comparatif avant/après à caméra identique, une vidéo FPS et un tour de chaque tenue, plus les mesures machine, résolution, temps de chargement, appels de rendu et temps d’image médian et p95 sur une vraie carte graphique. Ne pas confondre rendu logiciel de test et GPU réel. Annoncer les limites et les tâches restantes.

## 7. Livraison

Donne le chemin des .blend, les scripts d’export, les GLB testés, le manifeste des licences, les captures et la procédure pour revenir au chemin précédent. Fais des commits séparés pour le chargeur, les bras et armes, les personnages et les décors. Ne supprime pas le chemin de secours avant validation. Travaille jusqu’à une version effectivement jouable en local. Si un asset manque, poursuis les lots indépendants et indique précisément ce qui manque. Ne présente pas un rendu Blender comme une preuve du résultat dans le jeu.

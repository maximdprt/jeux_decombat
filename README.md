# REYN

FPS navigateur en three.js. Branche `da-marina` : la refonte `celestin` avec la nouvelle direction artistique (voir `ART_DIRECTION.md`).

```bash
git clone -b da-marina https://github.com/maximdprt/jeux_decombat.git
cd jeux_decombat && npm install
npm run dev          # jouer en local
npm test             # vérifier les déplacements
npm run un-fichier   # fabriquer dist/REYN.html, à ouvrir d'un double-clic
```

- `src/reglages.js` : armes et réglages. `src/persos.js`, `src/capacites.js` : personnages et capacités.
- `src/physique.js` : relie le jeu au moteur de déplacement de `src/mouvement/` (valeurs relevées sur Apex Legends).
- `src/arene_plan.js` : plan de l'arène, commun aux collisions et à Blender. `src/arene.js` : affichage.
- `src/vue.js`, `src/bras.js` : bras, armes et animations à la première personne.
- `src/couteaux.js` : les quatre couteaux, leur physique et leurs inspections.
- `src/pouvoirs_da.js`, `src/portail.js` : dessin des pouvoirs, vue à travers le mur d'Iris.
- `src/touches.js`, `src/son.js` : marqueurs, dégâts chiffrés, sons.
- `src/perso.js` : animation des personnages. `src/reseau.js` : duel en ligne par code.
- `outils/blender/` : scripts Blender (arène et sa lumière, armes, prise des mains, personnage).
- `CREDITS.md` : auteurs et licences des modèles utilisés.

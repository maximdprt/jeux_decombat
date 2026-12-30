# REYN

FPS navigateur en three.js. Branche `celestin` : refonte complète, sans rien reprendre de l'ancienne version.

```bash
git clone -b celestin https://github.com/maximdprt/jeux_decombat.git
cd jeux_decombat && npm install
npm run dev          # jouer en local
npm test             # vérifier les déplacements
npm run un-fichier   # fabriquer dist/REYN.html, à ouvrir d'un double-clic
```

- `src/reglages.js` : vitesses, saut, glissade, murs, recul, dégâts.
- `src/physique.js` : déplacements. `src/reseau.js` : duel en ligne par code.
- `src/persos.js` : noms, passifs, capacités et temps de recharge. `src/capacites.js` : murs, miroirs, pièges, soins, faucon, etc.
- `src/ville.js` : la place de nuit. `src/decor.js` : terrain d'entraînement.
- `src/vue.js` et `src/mains.js` : bras, fusil et karambit à la première personne. `src/arme.js` : modèles des armes.
- `src/perso.js` : animation des personnages. `outils/sculpter_perso.py` les fabrique à partir des vues Face, Profil et Dos, avec une fiche dans `outils/fiches/`.
- `public/mains/` : modèle de main libre (licence MIT, projet webxr-input-profiles).

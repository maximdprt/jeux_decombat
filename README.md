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
- `src/reseau.js` : duel en ligne par code. `src/vue.js` : mains, fusil et couteau à la première personne.
- `src/physique.js` : déplacements. `src/decor.js` : terrain. `src/arme.js` : fusil. `src/perso.js` : animation des personnages.
- `outils/sculpter_perso.py` : fabrique un personnage 3D à partir de ses vues Face, Profil et Dos, avec une fiche dans `outils/fiches/`.
- `outils/sculpter_mains.py` : fabrique les mains gantées.

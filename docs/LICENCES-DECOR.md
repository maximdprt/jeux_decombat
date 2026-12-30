# Décors : sources et licences

Rien n'est chargé depuis un service extérieur : tout est dans `public/assets/decor/`.

| Fichier | Source | Licence |
|---|---|---|
| `pbr/Asphalt025C_*`, `Asphalt031_*`, `Concrete034_*`, `Ground103_*`, `Metal055A_*`, `Metal063_*`, `Plaster007_*` | ambientCG (ambientcg.com), réduits en 1K, canaux occlusion, rugosité et métal réunis dans `_arm` | CC0 1.0 |
| `ciel_ville.webp`, `ciel_zone.webp` : nuages | Poly Haven, HDRI `kloppenheim_06_puresky` | CC0 1.0 |
| `ciel_zone.webp` : montagnes, falaises, cascades, forêt, anneau | Terrain généré et rendu avec Blender Cycles par `tools/v2/decor_pano_zone.py`, textures ambientCG `Rock058`, `Rock063`, `Ground037`, `Plaster007` | Création du projet, textures CC0 |
| `ciel_ville.webp` : lune | Extraite de l'image de référence REYN (`tools/v2/sources/lune.webp`) | Fournie par le projet |
| `ciel_ville.webp` : tours au loin | Générées par `tools/v2/decor_assemble.py` | Création du projet |
| `interieurs.webp`, `feuillage.webp`, `nature.glb`, `enseignes.webp`, `bruit.webp` | Scripts `tools/v2/decor_*.py` (bois `Wood094`, `Wood095`, brique `Bricks097`, béton `Concrete034` d'ambientCG) | Création du projet, textures CC0 |
| `*_vis.webp`, `*_lum.webp`, `*_vol.json` | Lumière calculée depuis `src/sim/maps.js` | Création du projet |
| `decor.glb` | Déjà présent dans le projet | Création du projet |

## Refaire les fichiers

```bash
python tools/v2/decor_nature.py rameaux public/assets/decor/feuillage.webp
python tools/v2/decor_nature.py modeles public/assets/decor/nature.glb
python tools/v2/decor_interieurs.py public/assets/decor/interieurs.webp DOSSIER_PBR
python tools/v2/decor_enseignes.py public/assets/decor/enseignes.webp atlas.json   # puis recopier atlas.json dans src/client/decor-atlas.js
python tools/v2/decor_bruit.py public/assets/decor/bruit.webp
python tools/v2/decor_pano_zone.py DOSSIER DOSSIER_PBR 6144 24
python tools/v2/decor_assemble.py zone DOSSIER/zone.exr DOSSIER/zone_z.exr public/assets/decor/ciel_zone.webp 6144 kloppenheim_06_puresky_2k.hdr
python tools/v2/decor_assemble.py ville - - public/assets/decor/ciel_ville.webp 6144 kloppenheim_06_puresky_2k.hdr tools/v2/sources/lune.webp
```

**Après toute modification de `src/sim/maps.js` ou des lumières de `decor-ville.js` et `decor-zone.js`**, recalculer la lumière (environ 2 minutes par carte) :

```bash
node tools/v2/decor_lumiere.mjs ville ville.json && python tools/v2/decor_lumiere.py ville.json public/assets/decor
node tools/v2/decor_lumiere.mjs zone zone.json && python tools/v2/decor_lumiere.py zone.json public/assets/decor
```

Modules Python : `bpy`, `numpy`, `scipy`, `numba`, `opencv-python-headless`, `OpenEXR`.

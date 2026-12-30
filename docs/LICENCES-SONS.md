# Sons : sources et licences

Tous les enregistrements livrés dans `public/assets/sons` sont en CC0 : usage commercial et modification permis, sans obligation de crédit. Ils viennent de la copie locale `fps-asset-kit/sfx`.

| Fichiers | Prises d'origine | Source | Auteurs | Licence |
|---|---|---|---|---|
| `fusil1` à `fusil4` | AK-47, `C_28P.wav`, 4 tirs | [The Free Firearm Sound Library](https://opengameart.org/content/the-free-firearm-sound-library) | Ben Jaszczak, Brian Nelson, Kevin Heras, Matthew Nanney | CC0 |
| `pistolet1` à `pistolet3` | Walther PPQ, `X_39P.wav`, 3 tirs | idem | idem | CC0 |
| `pompe1`, `pompe2` | Benelli Nova, `O_21P.wav`, 2 tirs | idem | idem | CC0 |
| `pompe3`, `pompe4` | Winchester Model 12, `K_22P.wav`, 2 tirs | idem | idem | CC0 |
| `sniper1`, `sniper2` | Tikka T3, `W_29P.wav`, 2 tirs | idem | idem | CC0 |
| `pas_beton1` à `6` | `Fantozzi-Stone` L1, R1, L2, R2, L3, R3 | [Fantozzi's Footsteps](https://opengameart.org/content/fantozzis-footsteps-grasssand-stone) | Fantozzi, publié par qubodup | CC0 |
| `pas_sol1` à `6` | `Fantozzi-Sand` L1, R1, L2, R2, L3, R3 | idem | idem | CC0 |

## Traitement

- Tirs : passage en mono 48 kHz, coupe 2 ms avant l'attaque, coupe-bas à 35 Hz, saturation douce pour remonter le corps du tir, graves renforcés sous 140 Hz, fondu de sortie (0,4 à 1,4 s selon l'arme), pic à −1 dB, MP3 160 kbit/s.
- Pas : coupe-bas à 60 Hz, 0,32 s au plus, pic à −3 dB, MP3 96 kbit/s.
- Format MP3, car tous les navigateurs le lisent. Le court silence qu'il ajoute est sauté à la lecture.

Les autres sons (recharges, pouvoirs, impacts, interface, culasses et pompes) sont synthétisés dans `src/client/son.js` et originaux. La synthèse remplace aussi un tir ou un pas dont le fichier manquerait.

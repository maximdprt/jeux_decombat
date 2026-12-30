// Racine du site : le jeu marche à la racine d'un domaine comme dans un sous-dossier.
export const BASE = new URL('.', location.href).pathname;

// VITE_SOLO : version d'essai hébergée hors de Vercel, noms de fichiers stables.
const fixe = process.env.VITE_SOLO ? { rollupOptions: { output: { entryFileNames: 'assets/jeu.js', assetFileNames: 'assets/[name][extname]' } } } : {};
export default { base: './', build: { chunkSizeWarningLimit: 1600, ...fixe } };

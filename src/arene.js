// L'arène : maquette et lumière viennent de Blender (outils/blender). Le jeu ne calcule que l'ombre des personnages.
import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { plan, REPERES, DEPARTS, PIERRES } from './arene_plan.js'; import { texture, adresse } from './bras.js'; import { Monde } from './physique.js';
export const SOLEIL = new T.Vector3(.55, .72, .42).normalize();
const SOL_VUE = { value: new T.Vector3() };
/** la lumière est lue dans l'image cuite ; aucune lampe n'est calculée, sauf l'ombre des joueurs */
function fixe(m) {
  m.onBeforeCompile = s => {
    s.uniforms.solVue = SOL_VUE;
    s.fragmentShader = s.fragmentShader.replace('void main() {', '#include <shadowmask_pars_fragment>\nuniform vec3 solVue;\nvoid main() {')
      .replace('#include <lights_fragment_begin>', 'vec3 geometryPosition=-vViewPosition;vec3 geometryNormal=normal;vec3 geometryViewDir=normalize(vViewPosition);vec3 geometryClearcoatNormal=vec3(0.);vec3 iblIrradiance=vec3(0.);vec3 irradiance=vec3(0.);vec3 radiance=vec3(0.);vec3 clearcoatRadiance=vec3(0.);')
      .replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
        iblIrradiance=vec3(0.); float clair=dot(irradiance,vec3(.3333)); radiance*=clamp(clair*.42,.05,1.);
        irradiance*=clamp(1.+1.1*(dot(normal,solVue)-dot(nonPerturbedNormal,solVue)),.35,1.7); irradiance*=mix(.42,1.,getShadowMask());`);
  }; m.customProgramCacheKey = () => 'fixe'; return m;
}
export async function chargerArene(rendu) {
  const noms = ['sol', 'mur', 'beton', 'conteneur', 'conteneur2', 'metal'], g = new T.Group(), rel = { sol: [.9, .8], mur: [1, .8], beton: [1, 1], conteneur: [1.2, 1], conteneur2: [1.2, 1], metal: [.8, 1] };
  const [glb, lm, cielT, ...tex] = await Promise.all([new GLTFLoader().loadAsync(adresse('arene/arene.glb')), texture('arene/lumiere.webp', true), texture('arene/ciel.webp', true), ...noms.map(n => Promise.all([texture(`arene/${n}_c.webp`, true), texture(`arene/${n}_n.webp`), texture(`arene/${n}_r.webp`)]))]);
  lm.flipY = false; lm.channel = 1; lm.wrapS = lm.wrapT = T.ClampToEdgeWrapping; lm.generateMipmaps = false; lm.minFilter = T.LinearFilter; lm.needsUpdate = true; const commun = { lightMap: lm, lightMapIntensity: Math.PI * 4 }, M = {};
  noms.forEach((n, i) => { const [map, normalMap, r] = tex[i]; for (const t of tex[i]) { t.flipY = false; t.needsUpdate = true; } M[n] = fixe(new T.MeshStandardMaterial({ map, normalMap, roughnessMap: r, metalness: 0, roughness: 1, normalScale: new T.Vector2(rel[n][0], rel[n][0]), envMapIntensity: rel[n][1], ...commun })); });
  M.orange = fixe(new T.MeshStandardMaterial({ color: new T.Color(.86, .24, .035), roughness: .62, normalMap: tex[2][1], normalScale: new T.Vector2(.5, .5), ...commun })); M.acier = fixe(new T.MeshStandardMaterial({ color: new T.Color(.42, .44, .46), roughness: .42, metalness: 0, ...commun })); M.lampe = new T.MeshBasicMaterial({ color: new T.Color(2.6, 2.1, 1.5) });
  glb.scene.updateMatrixWorld(true); glb.scene.traverse(o => { if (!o.isMesh) return; const n = o.material.name.split('.')[0], x = new T.Mesh(o.geometry, M[n] ?? M.beton); x.receiveShadow = n !== 'lampe'; x.matrixAutoUpdate = false; g.add(x); });
  const pm = new T.PMREMGenerator(rendu), eq = cielT.clone(); eq.mapping = T.EquirectangularReflectionMapping; eq.needsUpdate = true; const env = pm.fromEquirectangular(eq).texture; pm.dispose();
  const c = new T.Mesh(new T.SphereGeometry(180, 32, 16), new T.MeshBasicMaterial({ map: cielT, side: T.BackSide, fog: false, toneMapped: false, depthWrite: false })); cielT.repeat.x = -1; c.renderOrder = -5; c.frustumCulled = false; g.add(c);
  const sol = new T.DirectionalLight(0xffe0ba, 2.5); sol.castShadow = true; Object.assign(sol.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5, near: 1, far: 40 }); sol.shadow.bias = -.0006; sol.shadow.normalBias = .02; sol.shadow.radius = 4; g.add(sol, sol.target);
  const v = l => l.map(p => new T.Vector3(...p));
  return { g, env, sol, monde: new Monde(plan()), suivre(p, cam) { sol.position.copy(p).addScaledVector(SOLEIL, 18); sol.target.position.copy(p); SOL_VUE.value.copy(SOLEIL).transformDirection(cam.matrixWorldInverse); }, decor: { nom: 'arene', reperes: v(REPERES), departs: v(DEPARTS), pierres: v(PIERRES), depart: v(DEPARTS)[0], lacet: Math.atan2(DEPARTS[0][0], DEPARTS[0][2]) } };
}

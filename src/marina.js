// Marina : la nouvelle direction artistique, posée sur le plan de jeu existant (arene_plan.js). Aucune collision n'est définie ici.
// Le soleil est une vraie lampe dont l'ombre du décor est calculée une seule fois ; la lumière douce est précalculée dans Blender (outils/blender/marina).
import * as T from 'three';
import { plan, REPERES, DEPARTS, PIERRES } from './arene_plan.js'; import { texture, adresse } from './bras.js'; import { Monde } from './physique.js';
export const SOLEIL = new T.Vector3(.55, .72, .42).normalize(), TEINTE_SOLEIL = new T.Color(1, .91, .76);
const TY = { uint16: Uint16Array, uint8: Uint8Array, int8: Int8Array, float16: Uint16Array }, NORME = { position: true, color: true, normal: true, uv1: true, lum: true };
async function lireDecor(nom) {
  const r = await fetch(adresse(nom)); if (!r.ok) throw new Error(nom + ' ' + r.status); let b = new Uint8Array(await r.arrayBuffer());
  if (b[0] === 0x1f && b[1] === 0x8b) b = new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());   // certains serveurs décompressent déjà
  const l = new DataView(b.buffer).getUint32(0, true), h = JSON.parse(new TextDecoder().decode(b.subarray(4, 4 + l))), d = b.slice(4 + l).buffer;
  return h.m.map(e => {
    const g = new T.BufferGeometry(); g.setIndex(new T.BufferAttribute(new Uint32Array(d, e.i, e.ni), 1));
    for (const [k, [o, t, n]] of Object.entries(e.a)) {
      const p = n === 3 ? 4 : n, v = new TY[t](d, o, e.nv * p);
      if (k === 'position') { const f = new Float32Array(e.nv * 3); for (let i = 0; i < e.nv; i++) for (let j = 0; j < 3; j++) f[i * 3 + j] = e.lo[j] + v[i * 4 + j] / 65535 * e.et[j]; g.setAttribute(k, new T.BufferAttribute(f, 3)); }
      else g.setAttribute(k === 'color' ? 'teinte' : k, t === 'float16' ? new T.Float16BufferAttribute(v, p) : new T.BufferAttribute(v, p, NORME[k]));
    }
    g.computeBoundingSphere(); return { ...e, g };
  });
}
/** deux ombres se cumulent : celle du décor, figée, et celle des joueurs */
function deuxOmbres() {
  const c = T.ShaderChunk.lights_fragment_begin; if (c.includes('ombre du décor')) return; const l = c.split('\n'), i = l.findIndex(x => x.includes('directionalShadowMap[ i ]'));
  l.splice(i + 1, 0, '#if NUM_DIR_LIGHT_SHADOWS > 1 // ombre du décor et ombre des joueurs', l[i].replace('directionalShadowMap[ i ]', 'directionalShadowMap[ 1 - UNROLLED_LOOP_INDEX ]').replace('vDirectionalShadowCoord[ i ]', 'vDirectionalShadowCoord[ 1 - UNROLLED_LOOP_INDEX ]'), '#endif'); T.ShaderChunk.lights_fragment_begin = l.join('\n');
}
const TEMPS = { value: 0 };
function peinte(m, { carte, vent } = {}) {
  m.onBeforeCompile = s => {
    s.uniforms.temps = TEMPS; if (carte) s.uniforms.lumiere = { value: carte };
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nattribute vec4 teinte;varying vec3 vT;uniform float temps;\n${carte ? 'attribute vec2 uv1;varying vec2 vL;' : 'attribute vec4 lum;varying vec3 vL;'}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\nvT=teinte.rgb*teinte.rgb;${carte ? 'vL=uv1;' : 'vL=lum.rgb*lum.rgb*2.;'}${vent ? 'float ve=smoothstep(2.,8.,position.y)*.05+.008;transformed.xz+=ve*vec2(sin(temps*1.3+position.x*.8+position.y*.7),cos(temps*1.1+position.z*.9));' : ''}`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vT;${carte ? 'uniform sampler2D lumiere;varying vec2 vL;' : 'varying vec3 vL;'}`)
      .replace('#include <color_fragment>', 'diffuseColor.rgb*=vT;')
      .replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>\niblIrradiance=vec3(0.);${carte ? 'vec3 li=texture2D(lumiere,vL).rgb;li*=li*2.;' : 'vec3 li=vL;'}${vent ? 'li+=vec3(.30,.27,.17);' : ''}irradiance+=li*PI;radiance*=clamp(dot(li,vec3(.5)),.15,1.);`);
  }; m.customProgramCacheKey = () => 'marina' + !!carte + !!vent; return m;
}
const EAU = {
  vertexShader: 'varying vec3 vP;void main(){vec4 p=modelMatrix*vec4(position,1.);vP=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}',
  fragmentShader: `varying vec3 vP;uniform float temps;uniform vec3 soleil;
  float rides(vec2 p,float t){vec2 i=p;float c=1.;for(int n=0;n<4;n++){float k=t*(1.-(3.5/float(n+1)));i=p+vec2(cos(k-i.x)+sin(k+i.y),sin(k-i.y)+cos(k+i.x));c+=1./length(vec2(p.x/(sin(i.x+k)/.005),p.y/(cos(i.y+k)/.005)));}c/=4.;c=1.17-pow(c,1.4);return pow(abs(c),8.);}
  void main(){vec3 V=normalize(cameraPosition-vP);float d=length(cameraPosition.xz-vP.xz);vec2 q=vP.xz;
    float r=rides(mod(q*.62,6.28318)-250.,temps*.55),g=rides(mod(q*.17+1.7,6.28318)-250.,temps*.35);
    float cote=max(q.x-29.8,q.y-24.8);float prof=smoothstep(0.,46.,cote);
    vec3 c=mix(vec3(.10,.66,.70),vec3(.030,.39,.66),prof);c=mix(c,vec3(.05,.46,.72),smoothstep(60.,300.,d));
    c+=vec3(.55,.75,.72)*min(r,1.2)*.42*(1.-smoothstep(20.,85.,d));c+=vec3(.25,.42,.45)*min(g,1.)*.55*(1.-smoothstep(70.,260.,d));
    float ec=smoothstep(.55,.0,cote)*(.55+.45*sin(q.x*2.1+q.y*1.7+temps*1.4+sin(q.x*.9-temps)));c=mix(c,vec3(.92,.98,.97),clamp(ec,0.,1.)*.75);
    vec2 di=normalize(-V.xz+1e-5);float al=max(dot(di,normalize(soleil.xz)),0.);float et=pow(al,26.)*smoothstep(9.,60.,d);float s=sin(q.x*3.1+temps*1.7)*sin(q.y*3.7-temps*1.3)+sin((q.x+q.y)*1.9-temps*2.1)*.6;c+=vec3(1.,.95,.82)*et*smoothstep(.75,1.15,s)*1.1;
    float f=pow(1.-max(V.y,0.),5.);c=mix(c,vec3(.44,.78,.93),f*.62);c=mix(c,vec3(.61,.86,.94),1.-exp(-max(d-120.,0.)/620.));
    gl_FragColor=vec4(c,1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }` };
export async function chargerMarina(rendu, qual) {
  deuxOmbres(); const g = new T.Group();
  const [L, lm, cielT, pave, pierre, stuc] = await Promise.all([lireDecor('marina/decor.bin'), texture('marina/lumiere.webp'), texture('marina/ciel.webp', true), ...['pave', 'pierre', 'stuc'].map(n => texture(`marina/${n}.webp`, true))]);
  lm.flipY = false; lm.wrapS = lm.wrapT = T.ClampToEdgeWrapping; lm.generateMipmaps = false; lm.minFilter = T.LinearFilter; lm.needsUpdate = true;
  for (const t of [pave, pierre, stuc]) { t.flipY = true; t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = Math.min(8, rendu.capabilities.getMaxAnisotropy()); t.needsUpdate = true; }
  const std = o => new T.MeshStandardMaterial({ metalness: 0, roughness: .84, envMapIntensity: .35, ...o }), REG = { pave: { map: pave, roughness: .74 }, pierre: { map: pierre, roughness: .82 }, peint: { map: stuc }, lisse: { roughness: .44, envMapIntensity: .8 }, feuille: { side: T.DoubleSide, roughness: .7 } };
  for (const e of L) {
    let m; if (e.m === 'loin') { m = new T.MeshBasicMaterial({ fog: false }); m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 teinte;varying vec3 vT;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvT=teinte.rgb*teinte.rgb;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vT;').replace('#include <color_fragment>', 'diffuseColor.rgb*=vT;'); }; }
    else if (e.m === 'verre') m = new T.MeshBasicMaterial({ color: 0xe4f8ff, transparent: true, opacity: .075, depthWrite: false, side: T.DoubleSide });
    else m = peinte(std(REG[e.m]), { carte: e.lm ? lm : null, vent: e.m === 'feuille' });
    const x = new T.Mesh(e.g, m); x.name = e.n; x.matrixAutoUpdate = false; x.castShadow = !['loin', 'verre'].includes(e.m); x.receiveShadow = x.castShadow; if (e.m === 'verre') x.renderOrder = 3; g.add(x);
  }
  const eau = new T.Mesh(new T.PlaneGeometry(3000, 3000).rotateX(-Math.PI / 2), new T.ShaderMaterial({ ...EAU, uniforms: { temps: TEMPS, soleil: { value: SOLEIL } } })); eau.position.y = -1.35; eau.updateMatrix(); eau.matrixAutoUpdate = false; g.add(eau);
  // reflets et lumière ambiante des personnages : le ciel, et la pierre chaude en bas
  const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 512; const cx = cv.getContext('2d'); cx.drawImage(cielT.image, 0, 0, 1024, 512); const gr = cx.createLinearGradient(0, 250, 0, 512); gr.addColorStop(0, '#e9dccb'); gr.addColorStop(1, '#b9aaa4'); cx.fillStyle = gr; cx.fillRect(0, 262, 1024, 250);
  const eq = new T.CanvasTexture(cv); eq.colorSpace = T.SRGBColorSpace; eq.mapping = T.EquirectangularReflectionMapping; const pm = new T.PMREMGenerator(rendu), env = pm.fromEquirectangular(eq).texture; pm.dispose();
  const c = new T.Mesh(new T.SphereGeometry(180, 48, 24), new T.MeshBasicMaterial({ map: cielT, side: T.BackSide, fog: false, depthWrite: false, toneMapped: false })); cielT.repeat.x = -1; c.renderOrder = -5; c.frustumCulled = false; g.add(c);
  // le soleil : une ombre figée pour tout le décor, une petite ombre mobile pour les joueurs
  const fixe = new T.DirectionalLight(TEINTE_SOLEIL, 4.2); fixe.position.copy(SOLEIL).multiplyScalar(60); fixe.castShadow = true; Object.assign(fixe.shadow.camera, { left: -31, right: 31, top: 27, bottom: -27, near: 8, far: 120 }); const om = Math.min(rendu.capabilities.maxTextureSize, qual === 'bas' ? 2048 : 4096); fixe.shadow.mapSize.set(om, om); fixe.shadow.bias = -.0004; fixe.shadow.normalBias = .02; fixe.shadow.radius = 1.4; g.add(fixe, fixe.target);
  const sol = new T.DirectionalLight(0xffffff, 0); sol.castShadow = true; Object.assign(sol.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5, near: 1, far: 40 }); sol.shadow.bias = -.0006; sol.shadow.normalBias = .02; sol.shadow.radius = 2; g.add(sol, sol.target);
  let fige = false; const v = l => l.map(p => new T.Vector3(...p)), monde = new Monde(plan());
  return {
    g, env, sol, fixe, monde, soleil: SOLEIL, teinte: TEINTE_SOLEIL, marina: true, texture: { stuc },
    /** dessine l'ombre du décor seule, une fois pour toutes */
    figer(scene, cam) { if (fige) return; const cache = []; scene.traverse(o => { if (o.isMesh && o.castShadow && !o.matrixAutoUpdate === false) { cache.push(o); o.castShadow = false; } }); const m = sol.castShadow; fixe.shadow.needsUpdate = true; rendu.shadowMap.needsUpdate = true; const d = rendu.getRenderTarget(), r = new T.WebGLRenderTarget(4, 4); rendu.setRenderTarget(r); rendu.render(scene, cam); rendu.setRenderTarget(d); r.dispose(); for (const o of cache) o.castShadow = true; g.traverse(o => { if (o.isMesh) o.castShadow = false; }); fixe.shadow.autoUpdate = false; sol.castShadow = m; fige = true; },
    suivre(p, cam, dt = .016) { TEMPS.value += dt; sol.position.copy(p).addScaledVector(SOLEIL, 18); sol.target.position.copy(p); },
    /** le joueur est-il au soleil ? sert à éclairer les bras */
    soleilSur(p) { return !monde.rayon(p, SOLEIL, 40); },
    decor: { nom: 'marina', reperes: v(REPERES), departs: v(DEPARTS), pierres: v(PIERRES), depart: v(DEPARTS)[0], lacet: Math.atan2(DEPARTS[0][0], DEPARTS[0][2]) },
  };
}

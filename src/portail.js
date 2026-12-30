// Fenêtre d'Iris : on redessine le monde depuis le même œil, en coupant tout ce qui est devant la face arrière du mur, et on l'affiche dans le cadre. Rien n'est dessiné pour qui se trouve de l'autre côté.
import * as T from 'three'; import { U } from './arene_plan.js';
const V = () => new T.Vector3(), a = V(), b = V(), pl = new T.Plane(), cl = new T.Vector4(), q = new T.Vector4();
/** épaisseur du mur derrière le point touché ; null s'il n'y a rien à voir derrière (bord de la carte, bloc trop épais) */
export function epaisseur(monde, p, n) {
  const dedans = v => monde.w.brushes.some(B => B.kind !== 'ciel' && B.planes.every(k => k.n[0] * v.x / U + k.n[1] * v.y / U + k.n[2] * v.z / U <= k.d + .01));
  for (let s = .06; s < 7; s += .04) { a.copy(p).addScaledVector(n, -s); if (Math.abs(a.x) > 911 * U || Math.abs(a.z) > 711 * U) return null; if (!dedans(a)) return s; } return null;
}
export function creerPortail(rendu, scene) {
  const cible = new T.WebGLRenderTarget(4, 4, { type: T.HalfFloatType, samples: 4 }), cam2 = new T.PerspectiveCamera(), taille = new T.Vector2(); cam2.matrixAutoUpdate = false;
  const mat = new T.ShaderMaterial({ uniforms: { vue: { value: cible.texture }, taille: { value: taille }, t: { value: 0 } }, vertexShader: 'varying vec2 vU;void main(){vU=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `uniform sampler2D vue;uniform vec2 taille;uniform float t;varying vec2 vU;
    void main(){vec3 c=texture2D(vue,gl_FragCoord.xy/taille).rgb;float bord=smoothstep(.80,1.03,max(abs(vU.x),abs(vU.y)));float r=fract((vU.x-vU.y*.42)*.35-t*.22);float f=smoothstep(.0,.02,r)*(1.-smoothstep(.06,.08,r))+smoothstep(.11,.13,r)*(1.-smoothstep(.15,.17,r));c=mix(c,vec3(.10,.75,.85),bord*.45+f*.05);gl_FragColor=vec4(c,1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    }` });
  const face = (o, cam) => a.copy(cam.position).sub(o.portail.P).dot(o.portail.N) > .04;
  return {
    mat,
    /** à appeler avant l'image principale ; rend vrai si un passage a été dessiné */
    dessiner(cam, objets, dt) {
      mat.uniforms.t.value += dt; const L = objets.filter(o => o.portail && o.t < o.duree), o = L.find(x => { if (!face(x, cam)) return false; b.copy(x.portail.P).project(cam); return a.copy(x.portail.P).sub(cam.position).dot(cam.getWorldDirection(V())) > -1.6; }); if (!o) return false;
      rendu.getDrawingBufferSize(taille); if (cible.width !== taille.x || cible.height !== taille.y) cible.setSize(taille.x, taille.y);
      // rectangle utile à l'écran
      let x0 = 1, y0 = 1, x1 = -1, y1 = -1, tout = false; o.g.updateMatrixWorld(true); for (const [x, y] of [[-1.15, -1.15], [1.15, -1.15], [1.15, 1.15], [-1.15, 1.15]]) { b.set(x, y, .05).applyMatrix4(o.g.matrixWorld); a.copy(b).applyMatrix4(cam.matrixWorldInverse); if (a.z > -.06) { tout = true; break; } b.project(cam); x0 = Math.min(x0, b.x); x1 = Math.max(x1, b.x); y0 = Math.min(y0, b.y); y1 = Math.max(y1, b.y); }
      if (tout) { x0 = y0 = -1; x1 = y1 = 1; } x0 = Math.max(-1, x0); y0 = Math.max(-1, y0); x1 = Math.min(1, x1); y1 = Math.min(1, y1); if (x1 <= x0 || y1 <= y0) return false;
      const w = taille.x, h = taille.y; cible.scissorTest = true; cible.scissor.set(Math.floor((x0 * .5 + .5) * w), Math.floor((y0 * .5 + .5) * h), Math.ceil((x1 - x0) * .5 * w) + 2, Math.ceil((y1 - y0) * .5 * h) + 2);
      cam2.matrixWorld.copy(cam.matrixWorld); cam2.matrixWorldInverse.copy(cam.matrixWorldInverse); cam2.projectionMatrix.copy(cam.projectionMatrix); cam2.near = cam.near; cam2.far = cam.far;
      // plan de coupe oblique : le bord avant de la vue est la face arrière du mur
      a.copy(o.portail.N).negate(); b.copy(o.portail.P).addScaledVector(o.portail.N, -o.portail.e - .055); pl.setFromNormalAndCoplanarPoint(a, b).applyMatrix4(cam2.matrixWorldInverse); cl.set(pl.normal.x, pl.normal.y, pl.normal.z, pl.constant); const m = cam2.projectionMatrix.elements; q.set((Math.sign(cl.x) + m[8]) / m[0], (Math.sign(cl.y) + m[9]) / m[5], -1, (1 + m[10]) / m[14]); cl.multiplyScalar(2 / cl.dot(q)); m[2] = cl.x; m[6] = cl.y; m[10] = cl.z + 1; m[14] = cl.w; cam2.projectionMatrixInverse.copy(cam2.projectionMatrix).invert();
      for (const x of L) x.g.visible = false; const d = rendu.getRenderTarget(), au = scene.matrixWorldAutoUpdate; rendu.setRenderTarget(cible); rendu.clear(); rendu.render(scene, cam2); rendu.setRenderTarget(d); scene.matrixWorldAutoUpdate = au; for (const x of L) x.g.visible = true; return true;
    },
    /** compile tout au chargement, pour que la première fenêtre ne fasse pas d'à-coup */
    chauffer(cam) { cam2.matrixWorld.copy(cam.matrixWorld); cam2.matrixWorldInverse.copy(cam.matrixWorldInverse); cam2.projectionMatrix.copy(cam.projectionMatrix); cible.setSize(8, 8); rendu.setRenderTarget(cible); rendu.clear(); rendu.render(scene, cam2); rendu.setRenderTarget(null); },
  };
}

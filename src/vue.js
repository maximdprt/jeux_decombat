// Vue à la première personne : le fusil a une masse, tout passe par des ressorts.
import * as T from 'three';
import { chargerBin, lien } from './perso.js';
import { fusil } from './arme.js';
class Ressort { constructor(k, a) { this.x = 0; this.v = 0; this.k = k; this.a = a; } maj(c, dt) { const n = Math.ceil(dt * 240); for (let i = 0; i < n; i++) { this.v += ((c - this.x) * this.k - this.v * this.a) * dt / n; this.x += this.v * dt / n; } return this.x; } }
async function matiereMain() {
  const l = new T.TextureLoader(), [cuir, toile] = await Promise.all(['cuir', 'toile'].map(n => l.loadAsync(lien(n + '.webp')))); for (const t of [cuir, toile]) { t.wrapS = t.wrapT = T.RepeatWrapping; t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; }
  const m = new T.MeshStandardMaterial({ roughness: .6, envMapIntensity: 1 }); m.onBeforeCompile = s => {
    s.uniforms.cuir = { value: cuir }; s.uniforms.toile = { value: toile };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float mat;varying float vM;varying vec3 vL;varying vec3 vN2;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvM=mat;vL=position;vN2=normal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
uniform sampler2D cuir,toile;varying float vM;varying vec3 vL;varying vec3 vN2;
vec3 tri(sampler2D t,float e){vec3 w=pow(abs(vN2),vec3(5.));w/=w.x+w.y+w.z;return texture2D(t,vL.zy*e).rgb*w.x+texture2D(t,vL.xz*e).rgb*w.y+texture2D(t,vL.xy*e).rgb*w.z;}`)
      .replace('#include <map_fragment>', 'vec3 tx; float rg; if(vM<.5){tx=tri(cuir,14.)*.62;rg=.47;}else if(vM<1.5){tx=tri(toile,30.);tx=vec3(dot(tx,vec3(.33)))*.34;rg=.85;}else if(vM<2.5){float r=.8+.2*sin(vL.y*2600.)*sin(vL.z*2600.);tx=vec3(.40,.215,.05)*r;rg=.8;}else{tx=tri(toile,11.)*1.0;rg=.92;} diffuseColor.rgb=tx;')
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=rg-dot(tx,vec3(.33))*.3;')
      .replace('#include <normal_fragment_maps>', `{float h=dot(tx,vec3(.33))*(vM<.5?.0048:.0013);vec3 sx=dFdx(-vViewPosition),sy=dFdy(-vViewPosition);vec3 r1=cross(sy,normal),r2=cross(normal,sx);float dt=dot(sx,r1);vec3 gr=sign(dt)*(dFdx(h)*r1+dFdy(h)*r2);normal=normalize(abs(dt)*normal-gr);}`);
  }; return m;
}
const S = x => x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x), mix = (a, b, t) => a + (b - a) * t;
/** suite de poses [temps, x,y,z, rx,ry,rz] */
function piste(p, t) { if (t <= p[0][0]) return p[0].slice(1); for (let i = 1; i < p.length; i++) if (t < p[i][0]) { const u = S((t - p[i - 1][0]) / (p[i][0] - p[i - 1][0])); return p[i].slice(1).map((v, k) => mix(p[i - 1][k + 1], v, u)); } return p.at(-1).slice(1); }
export async function creerVue(env) {
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(52, 1, .01, 6); scene.environment = env; scene.environmentIntensity = 1.0;
  const soleil = new T.DirectionalLight(0xfff0dd, 1.5); soleil.position.set(-.5, 1, .35); scene.add(soleil, soleil.target); const cont = new T.DirectionalLight(0xffa15c, .5); cont.position.set(1, .2, -.4); scene.add(cont);
  soleil.castShadow = true; soleil.shadow.mapSize.set(1024, 1024); Object.assign(soleil.shadow.camera, { left: -.5, right: .5, top: .5, bottom: -.6, near: .1, far: 3 }); soleil.shadow.bias = -.0008; soleil.shadow.normalBias = .002;
  const corps = new T.Group(), arme = fusil(); corps.add(arme); scene.add(corps);
  const mm = await matiereMain(), mains = {}; for (const c of 'DG') { const { a } = await chargerBin('main' + c), g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(a.pos.t, 3)); g.setAttribute('normal', new T.BufferAttribute(a.nor.t, 3)); g.setAttribute('mat', new T.BufferAttribute(a.mat.t, 1)); g.setIndex(new T.BufferAttribute(a.idx.t, 1)); const o = new T.Mesh(g, mm); o.castShadow = o.receiveShadow = true; mains[c] = new T.Group(); mains[c].add(o); corps.add(mains[c]); }
  // éclair de bouche
  const feu = new T.Group(), tf = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); const g = x.createRadialGradient(64, 64, 0, 64, 64, 62); g.addColorStop(0, '#fffbe9'); g.addColorStop(.18, '#ffd58a'); g.addColorStop(.42, '#ff8a2a55'); g.addColorStop(1, '#ff600000'); x.fillStyle = g; x.beginPath(); for (let i = 0; i < 14; i++) { const a = i / 14 * 6.283, r = i % 2 ? 34 : 42 + (i * 37 % 20); x.lineTo(64 + Math.cos(a) * r, 64 + Math.sin(a) * r); } x.fill(); return new T.CanvasTexture(c); })();
  const mf = new T.MeshBasicMaterial({ map: tf, transparent: true, blending: T.AdditiveBlending, depthWrite: false, side: 2, color: new T.Color(3, 2.4, 1.8) }); for (let i = 0; i < 3; i++) { const p = new T.Mesh(new T.PlaneGeometry(.10, .10), mf); if (i) { p.scale.set(1.5, .7, 1); p.position.z = -.05; p.rotation.set(i === 1 ? Math.PI / 2 : 0, i === 2 ? Math.PI / 2 : 0, 0); } feu.add(p); } feu.position.copy(arme.userData.bouche); feu.position.z -= .02; arme.add(feu); feu.visible = false; const lf = new T.PointLight(0xffb060, 0, 1.6); lf.position.copy(feu.position); arme.add(lf);
  // réticule : placé loin devant, il reste sur la cible quel que soit le décalage de l'œil
  const cr = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); x.strokeStyle = x.fillStyle = '#ff3a1e'; x.lineWidth = 4; x.beginPath(); x.arc(64, 64, 46, 0, 7); x.stroke(); x.beginPath(); x.arc(64, 64, 4.5, 0, 7); x.fill(); for (const [a, b, d, e] of [[64, 8, 64, 24], [64, 104, 64, 120], [8, 64, 24, 64], [104, 64, 120, 64]]) { x.beginPath(); x.moveTo(a, b); x.lineTo(d, e); x.stroke(); } return new T.CanvasTexture(c); })();
  const ret = new T.Mesh(new T.PlaneGeometry(.0155, .0155), new T.MeshBasicMaterial({ map: cr, transparent: true, depthWrite: false, toneMapped: false, color: new T.Color(1.6, 1.6, 1.6) })); ret.position.set(0, arme.userData.yVisee, arme.userData.zVisee - .001); arme.add(ret);

  const r = { x: new Ressort(120, 15), y: new Ressort(120, 15), rx: new Ressort(110, 13), ry: new Ressort(110, 13), rz: new Ressort(90, 12), rec: new Ressort(330, 24), recR: new Ressort(260, 19), recT: new Ressort(200, 14), chute: new Ressort(150, 15) };
  const e = { vise: 0, course: 0, glisse: 0, mur: 0, pas: 0, t: 0, feu: 0, vit: 0, rech: -1, sortie: 0 };
  const yV = arme.userData.yVisee; const chargeur = arme.userData.chargeur;
  return {
    scene, cam, arme, e, corps,
    tirer() { r.rec.v += 1.05 * (1 - e.vise * .45); r.recR.v += 1.5 * (1 - e.vise * .62); r.recT.v += (Math.random() - .5) * 2.4 * (1 - e.vise * .6); e.feu = .045; feu.rotation.z = Math.random() * 6; feu.scale.setScalar(.75 + Math.random() * .6); },
    atterrir(f) { r.chute.v -= Math.min(1.5, f * .085); }, sauter() { r.chute.v += .35; }, pousser(x) { r.rz.v += x; },
    maj(dt, j, o) {      // o : visée voulue, mouvement souris, recharge 0..1 ou -1
      e.t += dt; const L = (v, c, k) => v + (c - v) * (1 - Math.exp(-k * dt)); const surSol = j.sol && !j.glisse, vh = j.vh;
      e.vise = Math.max(0, Math.min(1, e.vise + (o.vise ? 1 : -1) * dt / .20)); const V = S(e.vise);
      e.course = L(e.course, surSol && vh > 5.6 && !o.vise && !o.tire && o.rech < 0 ? 1 : 0, 9); e.glisse = L(e.glisse, j.glisse ? 1 : 0, 11); e.mur = L(e.mur, j.grimpette || j.enGrimpe ? 1 : 0, 15); e.vit = L(e.vit, surSol ? vh : 0, 10);
      e.pas += dt * (surSol ? (.95 + vh * .115) : 0) * Math.PI * 2; const p = e.pas, m = Math.min(1, e.vit / 6) * (1 - V * .82), c = e.course;
      const loc = o.vLocale; const sx = r.x.maj(-loc.x * .0022 - o.dx * .010, dt), sy = r.y.maj(o.dy * .008 - Math.max(-6, Math.min(6, j.v.y)) * .0024 * (j.sol ? 0 : 1), dt), rx = r.rx.maj(-o.dy * .055, dt), ry = r.ry.maj(-o.dx * .060, dt), rz = r.rz.maj(-loc.x * .011 - o.dx * .05, dt), ch = r.chute.maj(0, dt), rec = r.rec.maj(0, dt), recR = r.recR.maj(0, dt), recT = r.recT.maj(0, dt);
      const F = 1 - V * .80; const resp = Math.sin(e.t * 1.35) * .0012 * F;
      // positions de base : hanche, œil, course, glissade
      let x = mix(.150, 0, V), y = mix(-.120, -yV, V), z = mix(-.275, -.215, V), a = mix(.030, 0, V), b = mix(.165, 0, V), g = mix(-.05, 0, V);
      x += c * -.028; y += c * -.030; z += c * .035; a += c * -.16; b += c * .62; g += c * .10;
      const gl = e.glisse * (1 - V); x += gl * -.01; y += gl * .012; g += gl * .34; b += gl * .08;
      x += Math.sin(p) * (.0075 + c * .016) * m + sx * F; y += -Math.abs(Math.cos(p)) * (.0095 + c * .013) * m + .006 * m + sy * F + ch * .055 + resp; g += Math.sin(p) * (.012 + c * .035) * m; a += Math.cos(p * 2) * (.006 + c * .012) * m; b += Math.sin(p) * c * .05;
      a += rx * F + recR * .62 + ch * .16; b += ry * F + recT * .10; g += rz * F + recT * .22; z += rec * .62; y += recR * .012 * F;
      const M = e.mur; y -= M * .20; a -= M * .55; g += M * .3;
      // recharge
      chargeur.position.set(0, 0, 0); chargeur.rotation.set(0, 0, 0); chargeur.visible = true; const G = mains.G; G.position.set(0, 0, 0); G.rotation.set(0, 0, 0);
      if (o.rech >= 0) { const t = o.rech, i = S(t / .10) * (1 - S((t - .86) / .14)); g += i * .42; a += i * .20; b += i * .10; y += i * .030; x -= i * .030; const cou = Math.exp(-(((t - .635) / .022) ** 2)), ver = Math.exp(-(((t - .80) / .02) ** 2)); y += cou * .012 - ver * .006; a += cou * .05 - ver * .035;
        const h = piste([[0, 0, 0, 0, 0, 0, 0], [.15, .010, -.135, .215, .25, .10, .15], [.22, .010, -.135, .215, .25, .10, .15], [.38, -.10, -.42, .34, .5, .2, .2], [.46, -.10, -.42, .34, .5, .2, .2], [.60, .010, -.162, .222, .25, .10, .15], [.64, .010, -.133, .215, .25, .10, .15], [.72, .0, -.10, .22, .2, .05, .1], [.79, .012, -.012, .262, .1, -.1, -.1], [.83, .012, -.012, .262, .1, -.1, -.1], [.96, 0, 0, 0, 0, 0, 0]], t); G.position.set(h[0], h[1], h[2]); G.rotation.set(h[3], h[4], h[5]);
        if (t > .20 && t < .64) { const q = t < .42 ? piste([[.20, 0, 0, 0, 0, 0, 0], [.27, 0, -.055, .006, 0, 0, 0], [.38, -.11, -.36, .13, .4, 0, .3]], t) : piste([[.44, -.11, -.36, .13, .4, 0, .3], [.58, 0, -.034, .004, .03, 0, 0], [.64, 0, 0, 0, 0, 0, 0]], t); chargeur.position.set(q[0], q[1], q[2]); chargeur.rotation.set(q[3], q[4], q[5]); } }
      corps.position.set(x, y, z); corps.rotation.set(a, b, g, 'YXZ'); mains.D.rotation.z = 0;
      ret.visible = e.vise > .55; ret.material.opacity = S((e.vise - .55) / .4);
      e.feu -= dt; feu.visible = e.feu > 0; lf.intensity = feu.visible ? .35 : 0; const taille = V * .55; feu.children.forEach(o => o.material.opacity = 1 - taille);
    },
  };
}

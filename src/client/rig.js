import { suit } from './suit.js';
import { BASE } from './base.js';
// Personnages riggés dans Blender : chargement, habillage et animation procédurale (IK à deux os).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';

export const gltf = new GLTFLoader();
const texLoader = new THREE.TextureLoader();
export const loadTex = (u, srgb = true) => new Promise((res, rej) => texLoader.load(u, t => { if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.flipY = false; res(t); }, undefined, rej));
export const loadGLB = u => new Promise((res, rej) => gltf.load(u, res, undefined, rej));

const cache = new Map(); let rigs = null, rigs2 = null;
// héros v2 : corps modélisé, trois niveaux de détail, matières PBR séparées (peau/tissu et verre)
const V2 = new Set(['Lumen']), U2 = BASE + 'assets/v2/';
async function loadV2(name) {
  rigs2 ||= fetch(U2 + 'rigs.json').then(r => r.json());
  const [a, b, c, map, orm, nor, R] = await Promise.all([0, 1, 2].map(i => loadGLB(`${U2}${name}_${i}.glb`)).concat([loadTex(`${U2}${name}_c.webp`), loadTex(`${U2}${name}_orm.webp`, false), loadTex(`${U2}${name}_n.webp`, false), rigs2]));
  const geo = g => { const o = {}; g.scene.traverse(m => { if (m.isSkinnedMesh) o[m.name] = m.geometry; }); return o; };
  return { name, v2: true, scene: a.scene, lods: [geo(a), geo(b), geo(c)], map, orm, nor, rig: R[name] };
}
const verre = new THREE.MeshPhysicalMaterial({ color: 0xd8486f, metalness: .55, roughness: .08, transparent: true, opacity: .82, clearcoat: 1, clearcoatRoughness: .04, envMapIntensity: 1.6, side: THREE.DoubleSide });
export async function loadHero(name) {
  if (cache.has(name)) return cache.get(name);
  if (V2.has(name)) { const p = loadV2(name); cache.set(name, p); return p; }
  const p = (async () => {
    rigs ||= fetch(BASE + 'assets/perso/rigs.json').then(r => r.json());
    const [g, map, R] = await Promise.all([loadGLB(`${BASE}assets/perso/${name}.glb`), loadTex(`${BASE}assets/perso/${name}.webp`), rigs]);
    return { name, scene: g.scene, map, rig: R[name] };
  })();
  cache.set(name, p); return p;
}

export function heroMaterial(map, rim = 0x000000, rimPower = 0, def = null) {
  const m = def?.v2 ? new THREE.MeshStandardMaterial({ map, aoMap: def.orm, roughnessMap: def.orm, metalnessMap: def.orm, normalMap: def.nor, roughness: 1, metalness: 1, normalScale: new THREE.Vector2(.8, .8), side: THREE.DoubleSide }) : new THREE.MeshStandardMaterial({ map, roughness: .78, metalness: .05, emissive: 0xffffff, emissiveMap: map, emissiveIntensity: .16 });
  m.userData.rim = { value: new THREE.Color(rim) }; m.userData.rimP = { value: rimPower * (def?.v2 ? .4 : 1) };
  m.onBeforeCompile = s => {
    s.uniforms.uRim = m.userData.rim; s.uniforms.uRimP = m.userData.rimP;
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uRim; uniform float uRimP;')
      .replace('#include <opaque_fragment>', `outgoingLight=clamp(outgoingLight,vec3(0.),vec3(60.)); float fr=pow(1.-saturate(dot(normalize(vViewPosition),normal)),2.6);
       outgoingLight+=uRim*fr*uRimP+outgoingLight*smoothstep(.55,.95,fr)*${def?.v2 ? '.12' : '.35'};
       #include <opaque_fragment>`);
  };
  return m;
}
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion();
const a1 = V(), a2 = V(), a3 = V(), q1 = Q(), q2 = Q(), q3 = Q(), e1 = new THREE.Euler();

export class Hero {
  constructor(def, opts = {}) {
    this.def = def; this.root = new THREE.Group(); this.inner = new THREE.Group(); this.inner.rotation.y = Math.PI; this.root.add(this.inner);
    const sc = SkeletonUtils.clone(def.scene); this.inner.add(sc);
    this.mat = heroMaterial(def.map, opts.rim, opts.rimPower ?? 0, def); this.niveaux = [[]]; this.lod = 0;
    sc.traverse(o => { if (o.isSkinnedMesh) { if (def.v2 && o.name === 'verre') { o.material = verre; o.castShadow = false; } else { this.mesh = o; o.material = this.mat; o.castShadow = true; } o.receiveShadow = !!def.v2; o.frustumCulled = false; this.niveaux[0].push(o); } });
    if (def.v2) for (const i of [1, 2]) this.niveaux.push(Object.entries(def.lods[i]).map(([k, g]) => { const m = new THREE.SkinnedMesh(g, k === 'verre' ? verre : this.mat); m.bind(this.mesh.skeleton, this.mesh.bindMatrix); m.frustumCulled = false; m.castShadow = k !== 'verre'; m.receiveShadow = true; m.visible = false; this.mesh.parent.add(m); return m; }));
    else this.suit = suit(def, this.mesh);
    if (opts.outline) {
      const om = new THREE.MeshBasicMaterial({ color: opts.outline, side: THREE.BackSide, depthWrite: !def.v2 });
      om.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', 'vec3 transformed=position+normal*.013;'); };
      this.outline = new THREE.SkinnedMesh(def.v2 ? def.lods[1].corps : this.mesh.geometry, om); this.outline.bind(this.mesh.skeleton, this.mesh.bindMatrix); this.outline.frustumCulled = false; this.mesh.parent.add(this.outline);
      if (def.v2) { this.outline.renderOrder = 5; for (const l of this.niveaux) for (const m of l) if (m.material !== verre) m.renderOrder = 6; }
    }
    this.b = {}; sc.updateMatrixWorld(true); const inv = sc.matrixWorld.clone().invert();
    const arm = sc.getObjectByName('rig') || sc;
    for (const n of Object.keys(def.rig)) {
      const o = sc.getObjectByName(n); if (!o) continue;
      const m = new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld), p = V(), q = Q(), s = V(); m.decompose(p, q, s);
      this.b[n] = { o, p, q, lp: o.position.clone(), dir: V(0, 1, 0).applyQuaternion(q), cur: q.clone(), parent: o.parent?.name };
    }
    const d = (a, b) => this.b[a].p.distanceTo(this.b[b].p);
    this.len = { arm: d('brasG', 'avantG'), fore: d('avantG', 'mainG'), thigh: d('cuisseG', 'tibiaG'), shin: d('tibiaG', 'piedG') };
    // doigts : flexion autour de l'axe perpendiculaire à la paume, dans le repère de chaque os
    this.doigts = []; for (const c of ['G', 'D']) for (const [n, k] of [['doigts', 1], ['bouts', 1.15], ['pouce', .45]]) { const b = this.b[n + c]; if (!b) continue; const paume = V(c === 'G' ? 1 : -1, 0, n === 'pouce' ? -.8 : 0), ax = V().crossVectors(b.dir, paume).normalize().applyQuaternion(b.q.clone().invert()); this.doigts.push([b.o, b.o.quaternion.clone(), ax, k, c]); }
    this.hold = new THREE.Group(); this.inner.add(this.hold); this.phase = Math.random() * 6; this.k = { crouch: 0, slide: 0, air: 0, run: 0, lean: 0, gest: 0, dead: 0, land: 0 };
    this.vis = 1; this.grounded = true; this.ventilation = 0; this.preview = !opts.outline;
  }
  static oeil = null;
  niveau() { if (this.niveaux.length < 2) return; const e = Hero.oeil; let n = 0; if (e && !this.preview) { const d = this.root.position.distanceTo(e); n = d < 9 ? 0 : d < 26 ? 1 : 2; if (n < this.lod && d > (this.lod === 1 ? 8 : 24)) n = this.lod; } if (n !== this.lod) { this.lod = n; } this.niveaux.forEach((l, i) => { for (const m of l) m.visible = i === this.lod; }); if (this.vis < 1) for (const l of this.niveaux) for (const m of l) if (m.material === verre) m.visible = false; }
  setWeapon(obj) { this.hold.clear(); if (obj) this.hold.add(obj); this.weapon = obj; }
  _set(n, qModel) { const b = this.b[n]; b.cur.copy(qModel); const p = this.b[b.parent]; b.o.quaternion.copy(p ? q3.copy(p.cur).invert().multiply(qModel) : qModel); }
  _aim(n, dir, twist) { const b = this.b[n]; q1.setFromUnitVectors(b.dir, dir); if (twist) q1.premultiply(twist); q2.copy(q1).multiply(b.q); this._set(n, q2); }
  _ik(u, l, e, S, T, l1, l2, pole, endDir) {
    a1.subVectors(T, S); let d = a1.length(); const mx = (l1 + l2) * .995; if (d > mx) { a1.multiplyScalar(mx / d); d = mx; T = S.clone().add(a1); }
    a1.normalize(); const c = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), h = Math.sqrt(Math.max(0, 1 - c * c)) * l1;
    a2.copy(pole).addScaledVector(a1, -pole.dot(a1)).normalize(); const E = S.clone().addScaledVector(a1, c * l1).addScaledVector(a2, h);
    this._aim(u, a3.subVectors(E, S).normalize()); this._aim(l, a3.subVectors(T, E).normalize()); this._aim(e, endDir || a3.subVectors(T, E).normalize());
  }
  // s : {speed, mx, mz (direction locale, avant=+z), grounded, slide, crouch, pitch, gesture, gt, dead, reload, wtype, landed}
  update(dt, s) {
    const k = this.k, lerp = (n, v, r = 10) => k[n] += (v - k[n]) * (1 - Math.exp(-dt * r));
    lerp('crouch', s.crouch && !s.slide ? 1 : 0, 12); lerp('slide', s.slide ? 1 : 0, 14); lerp('air', s.grounded ? 0 : 1, 12); lerp('run', Math.min(1, s.speed / 7)); lerp('gest', s.gesture ? 1 : 0, 16); lerp('dead', s.dead ? 1 : 0, 6); if (s.landed || (!this.grounded && s.grounded && k.air > .5)) k.land = this.def.name === 'Sirocco' ? .13 : .7;
    this.grounded = !!s.grounded;
    lerp('land', 0, 9);
    this.ventilation += dt * 2.2;
    this.phase += dt * Math.min(16, 5 + s.speed * 1.35); const ph = this.phase, run = k.run * (1 - k.slide) * (1 - k.air), B = this.b;
    const drop = k.crouch * .36 + k.slide * .62 + k.land * .16 + run * .054 + Math.abs(Math.sin(ph)) * .035 * run + Math.sin(this.ventilation) * .006;
    const P = B.bassin.p.clone(); P.y -= drop; P.z -= k.slide * .12;
    const fwd = V(s.mx || 0, 0, s.mz ?? 1); if (fwd.lengthSq() < .01) fwd.set(0, 0, 1); fwd.normalize();
    // bassin et torse
    const Rp = Q().setFromEuler(e1.set(run * .12 * fwd.z - k.slide * .5 + k.crouch * .15, Math.sin(ph) * .12 * run + fwd.x * .35 * run, 0));
    this._set('bassin', q2.copy(Rp).multiply(B.bassin.q).clone()); B.bassin.o.position.copy(P);
    const spine = V().subVectors(B.torse.p, B.bassin.p).applyQuaternion(Rp).add(P), pitch = s.pitch || 0;
    const Rt = Q().setFromEuler(e1.set(run * .2 - k.slide * .28 + k.crouch * .22 + k.air * .1 - pitch * .55, .22 * (1 - k.gest), -fwd.x * run * .08, 'YXZ'));
    this._set('torse', q2.copy(Rt).multiply(B.torse.q).clone());
    this._set('tete', q2.setFromEuler(e1.set(-pitch * .85, 0, 0)).multiply(B.tete.q).clone());
    if (B.tissu) { const w = Math.sin(ph * .5) * .1; this._set('tissu', q2.setFromEuler(e1.set(run * .75 + k.air * .5 + k.slide * .3 + w * .5, w * .4, w * .3)).premultiply(q1.copy(Rt).slerp(Q(), .4)).multiply(B.tissu.q).clone()); }
    // jambes
    for (const [c, sd] of [['G', -1], ['D', 1]]) {
      const hip = V().subVectors(B['cuisse' + c].p, B.bassin.p).applyQuaternion(Rp).add(P), rest = B['pied' + c].p, f = ph + (sd > 0 ? Math.PI : 0), T = rest.clone(); T.x = T.x * (1 - run * .55);
      const st = (.43 - k.crouch * .09) * run;
      T.addScaledVector(fwd, Math.sin(f) * st);
      const swing = Math.max(0, Math.cos(f));
      T.y += swing * swing * (.29 - .12 * k.crouch) * run;
      if (sd < 0) T.z += .12 * (1 - run); else T.z -= .10 * (1 - run);
      if (k.air > .01) { const A = V(rest.x * .6, hip.y - .52 + (sd > 0 ? .16 : -.05), sd > 0 ? .28 : -.24); T.lerp(A, k.air); }
      if (k.slide > .01) { const A = sd > 0 ? V(rest.x * .5, .10, .74) : V(rest.x * .9, .10, -.02); T.lerp(A, k.slide); }
      const tilt = run * swing * (Math.sin(f) < 0 ? .9 * -Math.sin(f) : -.35 * Math.sin(f)) + k.air * (sd > 0 ? .1 : .8) - k.slide * (sd > 0 ? .9 : -.6); const fd = B['pied' + c].dir.clone().applyAxisAngle(a3.set(1, 0, 0), tilt);
      this._ik('cuisse' + c, 'tibia' + c, 'pied' + c, hip, T, this.len.thigh, this.len.shin, V(sd * .12, .1, 1), fd);
    }
    // bras et arme
    const sh = c => V().subVectors(B['bras' + c].p, B.torse.p).applyQuaternion(Rt).add(spine), SR = sh('G'), SL = sh('D');
    const reload = s.reload ? Math.sin(Math.PI * s.reload) : 0;
    // Le canon pointe en -Z local. Poignets et arme partagent un même repère.
    const ready = this.preview ? .48 : .19 * run;
    this.hold.quaternion.setFromEuler(e1.set(pitch - .35 * reload - ready, Math.PI + (this.preview ? .76 : 0), .25 * reload, 'YXZ'));
    const aim = V(0,0,-1).applyQuaternion(this.hold.quaternion);
    const up = V(0,1,0).applyQuaternion(this.hold.quaternion);
    const wt = s.wtype || 'Fusil', bob = Math.sin(ph * 2) * .012 * run;
    const off = wt === 'Pistolet' ? .46 : wt === 'Couteaux' ? .36 : wt === 'Pompe' ? .19 : .21;
    const G = V((SR.x + SL.x) / 2 - .09, (SR.y + SL.y) / 2 - (wt === 'Pompe' ? .24 : .15) + bob, SR.z * .5 + SL.z * .5).addScaledVector(aim, off + .06).addScaledVector(up, -.02);
    if (s.reload) G.y -= .08 * Math.sin(s.reload * Math.PI);
    this.hold.position.copy(G);
    let L = G.clone().addScaledVector(aim, wt === 'Pistolet' ? .03 : wt === 'Pompe' ? .29 : wt === 'Couteaux' ? .1 : .265).addScaledVector(up, .0); if (wt === 'Pistolet') L.add(V(.04, -.03, 0));
    if (wt === 'Couteaux') L = V(SL.x + .05, SL.y - .32, SL.z + .3);
    if (s.reload) L.lerp(V(SL.x * .5, spine.y + .05, .3), Math.sin(s.reload * Math.PI));
    let R = G.clone(), hold = 1; const g = k.gest, gs = s.gesture || this.lastG; this.lastG = gs;
    if (g > .01) {
      const GP = {
        avant: [V(SR.x, SR.y - .02, .5), V(SL.x * .9, SL.y - .02, .52)], paume: [V(SR.x - .04, SR.y - .3, .28), V(SL.x * .4, SL.y + .02, .55)], poignet: [V(-.02, SR.y - .22, .36), V(.08, SL.y - .2, .4)],
        cadre: [V(-.11, SR.y + .10, .46), V(.12, SL.y + .04, .46)], bras: [V(.02, SR.y - .02, .52), V(.1, SL.y - .12, .3)], jet: [V(SR.x - .1, SR.y + .22, .3), V(SL.x, SL.y - .1, .4)], sol: [V(SR.x, spine.y - .35, .42), V(SL.x, spine.y - .25, .42)], pointe: [V(SR.x * .6, SR.y + .02, .6), V(SL.x, SL.y - .35, .2)], bouche: [V(-.02, SR.y + .14, .24), V(SL.x, SL.y - .35, .2)],
      }[gs] || [G, L]; R.lerp(GP[0], g); L.lerp(GP[1], g); hold = 1 - g;
    }
    this.hold.visible = hold > .5 && !s.dead && this.vis > .5;
    if (!this.weapon && g < .01) {
      R.copy(SR).add(V(-.105,-.485,.095)); L.copy(SL).add(V(.105,-.485,.095));
    }
    const hd = !this.weapon && g < .01 ? V(0,-1,0) : a3.copy(aim).multiplyScalar(.9).addScaledVector(up, -.2).normalize().clone();
    this._ik('brasG', 'avantG', 'mainG', SR, R.addScaledVector(hd, -.07), this.len.arm, this.len.fore, V(-.7, -1, -.25), hd);
    this._ik('brasD', 'avantD', 'mainD', SL, L.addScaledVector(hd, -.07), this.len.arm, this.len.fore, V(.6, -1, -.1), hd);
    const serre = this.weapon && this.hold.visible ? 1.15 : .32; for (const [o, q, a, f] of this.doigts) o.quaternion.copy(q).multiply(q1.setFromAxisAngle(a, serre * f));
    this.niveau();
    // mort : bascule
    this.inner.rotation.x = -k.dead * 1.45; this.inner.position.y = k.dead * .14;
  }
  setFade(v) { if (this.vis === v) return; this.vis = v; if (this.suit) this.suit.visible = v >= 1; const t = v < 1; if (this.mat.transparent !== t) { this.mat.transparent = t; this.mat.needsUpdate = true; } this.mat.opacity = v; if (this.outline) this.outline.visible = !t; for (const l of this.niveaux) for (const m of l) m.castShadow = !t && m.material !== verre; this.root.visible = v > .01; }
  dispose() { this.suit?.material.dispose(); this.mat.dispose(); this.outline?.material.dispose(); this.root.removeFromParent(); }
}

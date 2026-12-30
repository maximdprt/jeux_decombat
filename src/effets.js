// Impacts, traçantes, douilles, poussière.
import * as T from 'three';
const lin = new T.Vector3(), Z = new T.Vector3(0, 0, 1), Y = new T.Vector3(0, 1, 0), q = new T.Quaternion(), m = new T.Matrix4(), un = new T.Vector3(1, 1, 1);
const toile = (f, n = 128) => { const c = document.createElement('canvas'); c.width = c.height = n; f(c.getContext('2d'), n); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; };
export function effets(scene, monde) {
  const trou = toile((x, n) => { for (let i = 0; i < 26; i++) { const a = i / 26 * 6.283, r = 20 + Math.random() * 26; x.strokeStyle = `rgba(210,205,195,${.10 + Math.random() * .28})`; x.lineWidth = 2 + Math.random() * 6; x.beginPath(); x.moveTo(64, 64); x.lineTo(64 + Math.cos(a) * r, 64 + Math.sin(a) * r); x.stroke(); } const g = x.createRadialGradient(64, 64, 2, 64, 64, 19); g.addColorStop(0, '#050505'); g.addColorStop(.55, '#0d0c0be8'); g.addColorStop(1, '#1a181500'); x.fillStyle = g; x.fillRect(0, 0, n, n); });
  const NT = 90, trous = new T.InstancedMesh(new T.PlaneGeometry(.13, .13), new T.MeshStandardMaterial({ map: trou, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, roughness: .95 }), NT); trous.count = 0; trous.frustumCulled = false; scene.add(trous); let it = 0;
  const fum = toile((x, n) => { const g = x.createRadialGradient(64, 64, 0, 64, 64, 62); g.addColorStop(0, '#fff9'); g.addColorStop(.5, '#fff4'); g.addColorStop(1, '#fff0'); x.fillStyle = g; x.fillRect(0, 0, n, n); });
  const nuages = Array.from({ length: 44 }, () => { const s = new T.Sprite(new T.SpriteMaterial({ map: fum, transparent: true, depthWrite: false, color: 0xb0aaa0 })); s.visible = false; scene.add(s); return { s, v: new T.Vector3(), t: 0, d: 1 }; }); let inu = 0;
  const ND = 150, eclats = new T.InstancedMesh(new T.TetrahedronGeometry(.013), new T.MeshStandardMaterial({ color: 0x8d8a82, roughness: .9 }), ND), de = Array.from({ length: ND }, () => ({ p: new T.Vector3(0, -50, 0), v: new T.Vector3(), t: 0, s: 1 })); eclats.frustumCulled = false; scene.add(eclats); let ie = 0;
  const NC = 40, douilles = new T.InstancedMesh(new T.CylinderGeometry(.0036, .0036, .030, 8), new T.MeshStandardMaterial({ color: 0xc08a3a, metalness: .95, roughness: .3 }), NC), dc = Array.from({ length: NC }, () => ({ p: new T.Vector3(0, -50, 0), v: new T.Vector3(), a: 0, t: 0 })); douilles.frustumCulled = false; scene.add(douilles); let ic = 0;
  const traits = Array.from({ length: 14 }, () => { const o = new T.Mesh(new T.CylinderGeometry(.006, .010, 1, 5, 1, true).rotateX(Math.PI / 2), new T.MeshBasicMaterial({ color: new T.Color(4, 2.6, 1.2), transparent: true, opacity: .5, blending: T.AdditiveBlending, depthWrite: false })); o.visible = false; scene.add(o); return { o, a: new T.Vector3(), d: new T.Vector3(), L: 0, t: 0 }; }); let itr = 0;
  const lum = new T.PointLight(0xffb070, 0, 9); scene.add(lum);
  const nuage = (p, v, d, a, c = 0xb0aaa0) => { const n = nuages[inu++ % nuages.length]; n.s.position.copy(p); n.v.copy(v); n.t = 0; n.d = d; n.a = a; n.s.visible = true; n.s.material.color.set(c); n.s.material.rotation = Math.random() * 6; };
  return {
    impact(p, n, trouer = true) { if (trouer) { q.setFromUnitVectors(Z, n); m.compose(lin.copy(p).addScaledVector(n, .004), q.multiply(new T.Quaternion().setFromAxisAngle(Z, Math.random() * 6)), un.clone().multiplyScalar(.8 + Math.random() * .5)); trous.setMatrixAt(it % NT, m); it++; trous.count = Math.min(it, NT); trous.instanceMatrix.needsUpdate = true; }
      for (let i = 0; i < 3; i++) nuage(p, n.clone().multiplyScalar(.5 + i * .7).add(new T.Vector3((Math.random() - .5) * .6, Math.random() * .3, (Math.random() - .5) * .6)), .55 + i * .2, .5);
      for (let i = 0; i < 8; i++) { const e = de[ie++ % ND]; e.p.copy(p).addScaledVector(n, .02); e.v.copy(n).multiplyScalar(1.5 + Math.random() * 3.5).add(new T.Vector3((Math.random() - .5) * 3, Math.random() * 2.4, (Math.random() - .5) * 3)); e.t = 0; e.s = .4 + Math.random() * 1.1; } },
    sang(p, d) { for (let i = 0; i < 4; i++) nuage(p, d.clone().multiplyScalar(1.2 * Math.random()).add(new T.Vector3((Math.random() - .5) * .8, Math.random() * .4, (Math.random() - .5) * .8)), .32, .45, 0x6a1410); },
    poussiere(p, n, f) { for (let i = 0; i < n; i++) nuage(p.clone().add(new T.Vector3((Math.random() - .5) * .4, .05, (Math.random() - .5) * .4)), new T.Vector3((Math.random() - .5) * f, .25, (Math.random() - .5) * f), .7, .16); },
    trace(a, b) { const t = traits[itr++ % traits.length]; t.a.copy(a); t.d.copy(b).sub(a); t.L = t.d.length(); if (t.L < 3) return; t.d.divideScalar(t.L); t.t = 0; t.o.visible = true; t.o.quaternion.setFromUnitVectors(Z, t.d); },
    douille(p, v) { const d = dc[ic++ % NC]; d.p.copy(p); d.v.copy(v); d.t = 0; d.a = Math.random() * 6; }, eclair(p) { lum.position.copy(p); lum.intensity = 26; },
    maj(dt) {
      lum.intensity = Math.max(0, lum.intensity - dt * 520);
      for (const n of nuages) if (n.s.visible) { n.t += dt; const u = n.t / n.d; if (u >= 1) { n.s.visible = false; continue; } n.s.position.addScaledVector(n.v, dt); n.v.multiplyScalar(1 - 3.2 * dt); n.s.scale.setScalar(.10 + .62 * Math.sqrt(u)); n.s.material.opacity = n.a * (1 - u) ** 1.6; }
      const chute = (l, o, r, f) => { l.forEach((e, i) => { e.t += dt; if (e.p.y > -5 && e.t < 6 && e.v.lengthSq() > .001) { const L = e.v.length() * dt, h = monde.rayon(e.p, lin.copy(e.v).normalize(), L + .01); if (h) { const n = h.face.normal; const k = e.v.dot(n); if (k < 0) e.v.addScaledVector(n, -1.38 * k).multiplyScalar(.55); if (e.v.lengthSq() < .12) e.v.set(0, 0, 0); } else e.p.addScaledVector(e.v, dt); e.v.y -= 13 * dt; e.a = (e.a ?? 0) + dt * 22 * Math.min(1, e.v.length()); } f(e, i); }); o.instanceMatrix.needsUpdate = true; };
      chute(de, eclats, 0, (e, i) => { q.setFromAxisAngle(Y, e.a ?? 0); m.compose(e.p, q, lin.set(1, 1, 1).multiplyScalar(e.t > 3 ? 0 : e.s)); eclats.setMatrixAt(i, m); });
      chute(dc, douilles, 0, (e, i) => { q.setFromEuler(new T.Euler(1.57, e.a, e.a * .6)); m.compose(e.p, q, un); douilles.setMatrixAt(i, m); });
      for (const t of traits) if (t.o.visible) { t.t += dt * 210; const l = Math.min(5, t.L * .4); if (t.t > t.L) { t.o.visible = false; continue; } t.o.position.copy(t.a).addScaledVector(t.d, Math.min(t.L - l / 2, t.t + l / 2)); t.o.scale.set(1, 1, l); }
    },
  };
}

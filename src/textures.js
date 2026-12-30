// Matières fabriquées par le code : couleur, relief et rugosité cohérents entre eux.
import * as T from 'three';
const N = 1024;
let graine = 5; const al = () => (graine = (graine * 16807) % 2147483647) / 2147483647;
function bruit(cases, oct = 5, sx = 1, sy = 1) {                       // bruit raccordable
  const r = new Float32Array(N * N); let amp = 1, tot = 0;
  for (let o = 0; o < oct; o++) {
    const cx = cases * sx * 2 ** o, cy = cases * sy * 2 ** o; if (cx > N || cy > N) break; const g = new Float32Array(cx * cy); for (let i = 0; i < g.length; i++) g[i] = al();
    for (let y = 0; y < N; y++) { const fy = y / N * cy, y0 = fy | 0, ty = fy - y0, uy = ty * ty * (3 - 2 * ty), a = y0 * cx, b = ((y0 + 1) % cy) * cx;
      for (let x = 0; x < N; x++) { const fx = x / N * cx, x0 = fx | 0, tx = fx - x0, ux = tx * tx * (3 - 2 * tx), x1 = (x0 + 1) % cx; const p = g[a + x0] + (g[a + x1] - g[a + x0]) * ux, q = g[b + x0] + (g[b + x1] - g[b + x0]) * ux; r[y * N + x] += (p + (q - p) * uy) * amp; } }
    tot += amp; amp *= .5;
  }
  for (let i = 0; i < r.length; i++) r[i] /= tot; return r;
}
function texture(donnees, srgb, rep) { const c = document.createElement('canvas'); c.width = c.height = N; c.getContext('2d').putImageData(new ImageData(donnees, N, N), 0, 0); const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; t.repeat.set(rep, rep); if (srgb) t.colorSpace = T.SRGBColorSpace; return t; }
function matiere(f, haut, force, taille, extra = {}) {               // taille : mètres couverts par la texture
  const c = new Uint8ClampedArray(N * N * 4), n = new Uint8ClampedArray(N * N * 4), r = new Uint8ClampedArray(N * N * 4), o = [0, 0, 0, 0];
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const i = y * N + x, k = i * 4; f(i, x, y, o); c[k] = o[0]; c[k + 1] = o[1]; c[k + 2] = o[2]; c[k + 3] = 255; r[k + 1] = o[3] * 255; r[k] = 255; r[k + 3] = 255;
    const dx = (haut[y * N + (x + 1) % N] - haut[y * N + (x + N - 1) % N]) * force, dy = (haut[((y + 1) % N) * N + x] - haut[((y + N - 1) % N) * N + x]) * force, l = 1 / Math.hypot(dx, dy, 1); n[k] = (-dx * l * .5 + .5) * 255; n[k + 1] = (dy * l * .5 + .5) * 255; n[k + 2] = (l * .5 + .5) * 255; n[k + 3] = 255; }
  const rep = 1 / taille; return new T.MeshStandardMaterial({ map: texture(c, true, rep), normalMap: texture(n, false, rep), roughnessMap: texture(r, false, rep), ...extra });
}
/** casse la répétition : mélange à grande échelle calculé en coordonnées du monde */
export function varier(m, force = .22) {
  m.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vMonde;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvMonde=(modelMatrix*vec4(position,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vMonde;
float h3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float br(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}`)
      .replace('#include <map_fragment>', `#include <map_fragment>\n float gros=br(vMonde*.55)*.6+br(vMonde*1.7)*.4; diffuseColor.rgb*=1.+(gros-.5)*${(force * 2).toFixed(2)};
 float pied=smoothstep(.55,.0,vMonde.y)*step(.01,vMonde.y); diffuseColor.rgb*=1.-pied*.28*(.5+gros);`);
    m.userData.apres?.(s);
  }; return m;
}
export function matieres() {
  const g = bruit(4, 7), fin = bruit(128, 3), tache = bruit(3, 4), coul = bruit(6, 5, 4, 1), coul2 = bruit(24, 4, 4, 1); const pores = new Float32Array(N * N);
  for (let i = 0; i < 330; i++) { const x = al() * N, y = al() * N, r = .8 + al() ** 5 * 4; for (let a = -8; a <= 8; a++) for (let b = -8; b <= 8; b++) { const d = Math.hypot(a, b); if (d < r + 1) { const k = ((y + a + N | 0) % N) * N + ((x + b + N | 0) % N); pores[k] = Math.max(pores[k], Math.min(1, r + 1 - d)); } } }
  const hb = new Float32Array(N * N); const joints = new Float32Array(N); for (let k = 0; k < 6; k++) { const x0 = Math.round(k * N / 6 + (al() - .5) * 12 + N) % N; for (let d = -1; d <= 1; d++) joints[(x0 + d + N) % N] = 1 - Math.abs(d) * .45; }
  for (let i = 0; i < hb.length; i++) hb[i] = g[i] * .5 + fin[i] * .10 - pores[i] * .3 - joints[i % N] * .10 * (.4 + coul[i]);
  const beton = matiere((i, x, y, o) => { let v = 150 + (g[i] - .5) * 52 + (fin[i] - .5) * 20 + (coul[i] - .5) * 24 + (coul2[i] - .5) * 14; v -= pores[i] * 50 + joints[x] * 18 * coul[i]; if (tache[i] > .62) v -= (tache[i] - .62) * 70; o[0] = v * 1.01; o[1] = v * .995; o[2] = v * .955; o[3] = .80 + (g[i] - .5) * .25; }, hb, 4.2, 3);
  // dalles de caoutchouc : 2 x 2 dalles d'un mètre, flaques là où le bruit est bas
  const hs = new Float32Array(N * N), grain = bruit(256, 2), gg = bruit(8, 5), eclat = new Float32Array(N * N); for (let i = 0; i < 9000; i++) eclat[al() * N * N | 0] = al(); const D = N / 2;
  const jt = (x, y) => { const a = Math.min(x % D, D - x % D), b = Math.min(y % D, D - y % D), d = Math.min(a, b); return d < 2.5 ? 1 : d < 5 ? .35 : 0; };
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const i = y * N + x; hs[i] = grain[i] * .42 + gg[i] * .3 - jt(x, y) * .9; }
  const sol = matiere((i, x, y, o) => { const dalle = [0, 5, -4, 3][(x / D | 0) + 2 * (y / D | 0)]; let v = 47 + dalle + (grain[i] - .5) * 34 + (gg[i] - .5) * 30 + eclat[i] * 60; v *= 1 - jt(x, y) * .65; o[0] = v; o[1] = v * 1.005; o[2] = v * 1.03; o[3] = .74 + (gg[i] - .5) * .2; }, hs, 3.2, 2);
  sol.userData.apres = s => { s.fragmentShader = s.fragmentShader.replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n float fl=br(vec3(vMonde.xz*.42,3.))*.62+br(vec3(vMonde.xz*1.3,8.))*.28+br(vec3(vMonde.xz*4.,1.))*.1; float eau=smoothstep(.585,.615,fl), humide=smoothstep(.44,.60,fl); roughnessFactor=mix(mix(roughnessFactor,.42,humide),.035,eau); diffuseColor.rgb*=mix(1.,.55,humide);`)
    .replace('#include <normal_fragment_maps>', `vec3 plat=normal;\n#include <normal_fragment_maps>\n normal=normalize(mix(normal,plat,eau));`); };
  const hp = new Float32Array(N * N); for (let i = 0; i < hp.length; i++) hp[i] = g[i] * .35 + fin[i] * .15;
  const usure = bruit(12, 6);
  const peint = (r, v, b, us, taille = 2) => matiere((i, x, y, o) => { const u = usure[i] > us ? Math.min(1, (usure[i] - us) * 14) : 0, k = .86 + g[i] * .3; o[0] = r * k * (1 - u) + 112 * u; o[1] = v * k * (1 - u) + 110 * u; o[2] = b * k * (1 - u) + 104 * u; o[3] = .62 + u * .25; }, hp, .7, taille);
  const orange = peint(206, 84, 24, .66, 3), peinture = peint(214, 84, 20, .60); peinture.polygonOffset = true; peinture.polygonOffsetFactor = -2; orange.polygonOffset = true; orange.polygonOffsetFactor = -1;
  const acier = matiere((i, x, y, o) => { const v = 142 + (g[i] - .5) * 60 + (fin[i] - .5) * 20; o[0] = v; o[1] = v * 1.01; o[2] = v * 1.03; o[3] = .36 + g[i] * .28; }, hp, 1.6, 1, { metalness: .85 });
  const metal = matiere((i, x, y, o) => { const v = 78 + (g[i] - .5) * 40; o[0] = v; o[1] = v; o[2] = v * 1.03; o[3] = .5 + g[i] * .25; }, hp, 2, 1, { metalness: .7 });
  const caoutchouc = matiere((i, x, y, o) => { const v = 36 + (g[i] - .5) * 26 + (fin[i] - .5) * 10; o[0] = v; o[1] = v; o[2] = v * 1.04; o[3] = .5 + g[i] * .25; }, hp, 2.5, .9);
  const facade = (r, v, b) => matiere((i, x, y, o) => { const fx = (x / N * 3) % 1, fy = (y / N * 3) % 1, vit = fx > .22 && fx < .78 && fy > .28 && fy < .78, k = .8 + g[i] * .35; if (vit) { const q = 26 + 30 * tache[i]; o[0] = q * .85; o[1] = q; o[2] = q * 1.15; o[3] = .12; } else { o[0] = r * k; o[1] = v * k; o[2] = b * k; o[3] = .85; } }, hp, 3, 9);
  const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); x.strokeStyle = '#fff'; x.lineWidth = 11; x.beginPath(); for (const k of [-128, 0, 128]) { x.moveTo(k, 0); x.lineTo(k + 128, 128); x.moveTo(k + 128, 0); x.lineTo(k, 128); } x.stroke(); const ga = new T.CanvasTexture(c); ga.wrapS = ga.wrapT = T.RepeatWrapping; ga.anisotropy = 8;
  const grillage = new T.MeshStandardMaterial({ color: 0x8d949a, metalness: .8, roughness: .45, alphaMap: ga, transparent: true, side: T.DoubleSide, depthWrite: false });
  for (const m of [beton, sol, orange, peinture]) varier(m);
  return { beton, sol, orange, peinture, acier, metal, caoutchouc, grillage, facade: facade(150, 146, 136), facade2: facade(112, 118, 124), blanc: new T.MeshStandardMaterial({ color: 0xdfe3e6, roughness: .5, emissive: 0xfff1d8, emissiveIntensity: .25 }) };
}
/** matière d'arme : métal ou polymère, avec micro-rayures */
export function matiereArme(r, v, b, metalness, rug, taille = .16) {
  const g = bruit(8, 6), grain = bruit(256, 2), h = new Float32Array(N * N), ray = new Float32Array(N * N);
  for (let k = 0; k < 130; k++) { let x = al() * N, y = al() * N; const a = al() * 6.28, l = 20 + al() * 130, f = al(); for (let i = 0; i < l; i++) { const q = ((y | 0) + N) % N * N + ((x | 0) + N) % N; ray[q] = Math.max(ray[q], f); x += Math.cos(a); y += Math.sin(a); x = (x + N) % N; y = (y + N) % N; } }
  for (let i = 0; i < h.length; i++) h[i] = grain[i] * (metalness > .5 ? .10 : .26) + g[i] * .1 - ray[i] * .08;
  return matiere((i, x, y, o) => { const k = .8 + g[i] * .4 + ray[i] * .5; o[0] = r * k; o[1] = v * k; o[2] = b * k; o[3] = Math.min(1, rug + (g[i] - .5) * .34 - ray[i] * .1); }, h, 2.4, taille, { metalness, vertexColors: true });
}

/** matières de la place, la nuit sous la pluie */
export function matieresVille(base) {
  const g = bruit(5, 6), fin = bruit(180, 3), us = bruit(10, 6), D = N / 4, h = new Float32Array(N * N), jt = (x, y) => { const r = (y / D | 0), ox = (x + (r % 2) * D / 2) % N, a = Math.min(ox % D, D - ox % D), b = Math.min(y % D, D - y % D), d = Math.min(a, b); return d < 2 ? 1 : d < 4.5 ? .4 : 0; };
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) h[y * N + x] = fin[y * N + x] * .10 + g[y * N + x] * .16 - jt(x, y) * .5;
  const dalle = matiere((i, x, y, o) => { const r = y / D | 0, c = ((x + (r % 2) * D / 2) % N) / D | 0, t = ((c * 7 + r * 13) % 9) * 2.6; let v = 52 + t + (g[i] - .5) * 34 + (fin[i] - .5) * 12; v *= 1 - jt(x, y) * .6; o[0] = v; o[1] = v * 1.01; o[2] = v * 1.05; o[3] = .30 + (g[i] - .5) * .16; }, h, 1.7, 3.2); varier(dalle, .16);
  dalle.userData.apres = s => { s.uniforms.tRef = dalle.userData.tRef; s.uniforms.mRef = dalle.userData.mRef; s.uniforms.kRef = dalle.userData.kRef; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform mat4 mRef;varying vec4 vRef;').replace('#include <project_vertex>', '#include <project_vertex>\nvRef=mRef*vec4(vMonde,1.);');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D tRef;uniform float kRef;varying vec4 vRef;').replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n float fl=br(vec3(vMonde.xz*.35,3.))*.62+br(vec3(vMonde.xz*1.2,8.))*.38; float eau=smoothstep(.52,.62,fl); roughnessFactor=mix(roughnessFactor,.05,eau); diffuseColor.rgb*=mix(1.,.6,eau);')
      .replace('#include <normal_fragment_maps>', 'vec3 plat=normal;\n#include <normal_fragment_maps>\n normal=normalize(mix(normal,plat,eau*.92));')
      .replace('#include <opaque_fragment>', `if(kRef>0.){ vec3 nv=normalize((vec4(normal,0.)*viewMatrix).xyz); vec2 u=vRef.xy/vRef.w+nv.xz*mix(.050,.012,eau); vec3 re=vec3(0.); float fl2=mix(.020,.004,eau); for(int i=0;i<6;i++){float a=float(i)-2.5; re+=texture2D(tRef,u+vec2(a*fl2*.18,a*fl2)).rgb;} re/=6.; float co=max(dot(normalize(vViewPosition),plat),0.); float fr=mix(.17,1.,pow(1.-co,3.4)); outgoingLight=mix(outgoingLight,re,clamp(fr*mix(.62,1.05,eau),0.,.92)*kRef); }\n#include <opaque_fragment>`); };
  dalle.userData.tRef = { value: null }; dalle.userData.mRef = { value: new T.Matrix4() }; dalle.userData.kRef = { value: 0 }; dalle.map.repeat.setScalar(.3125);
  const hp = new Float32Array(N * N); for (let i = 0; i < hp.length; i++) hp[i] = g[i] * .3 + fin[i] * .1;
  const laque = (r, v, b, ru, f = .3) => matiere((i, x, y, o) => { const u = us[i] > .68 ? Math.min(1, (us[i] - .68) * 9) * f : 0, k = .85 + g[i] * .3; o[0] = r * k * (1 - u) + 60 * u; o[1] = v * k * (1 - u) + 56 * u; o[2] = b * k * (1 - u) + 52 * u; o[3] = ru + (g[i] - .5) * .18 + u * .3; }, hp, .8, 3);
  const hr = new Float32Array(N * N); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) hr[y * N + x] = Math.abs(Math.sin(y / N * Math.PI * 26)) * .9 + g[y * N + x] * .1; const rid = matiere((i, x, y, o) => { const v = 74 + (g[i] - .5) * 40 + hr[i] * 14; o[0] = v * .82; o[1] = v; o[2] = v * 1.02; o[3] = .42; }, hr, 3, 3, { metalness: .4 });
  const hb = new Float32Array(N * N), bq = (x, y) => { const H = N / 24, r = y / H | 0, L = N / 8, ox = (x + (r % 2) * L / 2) % N; return Math.min(Math.min(ox % L, L - ox % L), Math.min(y % H, H - y % H)) < 2.6 ? 0 : 1; }; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) hb[y * N + x] = bq(x, y) * .6 + fin[y * N + x] * .25; const brique = matiere((i, x, y, o) => { const b = bq(x, y), t = (((x / (N / 8) | 0) * 5 + (y / (N / 24) | 0) * 11) % 7) * 4; if (b) { o[0] = 78 + t + (g[i] - .5) * 36; o[1] = 56 + t * .6 + (g[i] - .5) * 26; o[2] = 52 + t * .5 + (g[i] - .5) * 24; o[3] = .55; } else { o[0] = o[1] = o[2] = 58; o[3] = .8; } }, hb, 2.6, 2.6); varier(brique, .2);
  const fen = (cols, li, part) => { const c = document.createElement('canvas'), e = document.createElement('canvas'); c.width = c.height = e.width = e.height = 1024; const a = c.getContext('2d'), b = e.getContext('2d'); a.fillStyle = '#23262d'; a.fillRect(0, 0, 1024, 1024); b.fillStyle = '#000'; b.fillRect(0, 0, 1024, 1024); const w = 1024 / cols, q = 1024 / li; for (let y = 0; y < li; y++) for (let x = 0; x < cols; x++) { a.fillStyle = '#0c1016'; a.fillRect(x * w + w * .16, y * q + q * .2, w * .68, q * .58); if (al() < part) { b.fillStyle = ['#ffc987', '#ffb566', '#ffe2b8', '#a8d4ff'][al() * 4 | 0]; b.globalAlpha = .35 + al() * .65; b.fillRect(x * w + w * .16, y * q + q * .2, w * .68, q * .58); b.globalAlpha = 1; } a.fillStyle = '#30343c'; a.fillRect(0, y * q, 1024, 5); } const t = [c, e].map(k => { const z = new T.CanvasTexture(k); z.wrapS = z.wrapT = T.RepeatWrapping; z.repeat.setScalar(1 / 14); z.colorSpace = T.SRGBColorSpace; z.anisotropy = 8; return z; }); return new T.MeshStandardMaterial({ map: t[0], emissiveMap: t[1], emissive: 0xffffff, emissiveIntensity: .95, roughness: .5 }); };
  const neon = (c, k) => new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(k) });
  const af = document.createElement('canvas'); af.width = 256; af.height = 420; { const x = af.getContext('2d'), q = x.createLinearGradient(0, 0, 0, 420); q.addColorStop(0, '#f28fb1'); q.addColorStop(1, '#5a1e46'); x.fillStyle = q; x.fillRect(0, 0, 256, 420); x.fillStyle = '#fff'; x.beginPath(); x.arc(128, 160, 62, 0, 7); x.fill(); x.font = '700 58px sans-serif'; x.textAlign = 'center'; x.fillText('REYN', 128, 330); } const aft = new T.CanvasTexture(af); aft.colorSpace = T.SRGBColorSpace; aft.wrapS = aft.wrapT = T.RepeatWrapping; aft.repeat.set(1 / 1.1, 1 / 1.8); aft.offset.set(.05, -.277);
  const beton = base.beton.clone(); beton.color.setRGB(.60, .62, .68); beton.roughness = .75; varier(beton, .2);
  return { dalle, beton, acier: base.acier, metal: base.metal, bus: laque(206, 108, 22, .22), busN: laque(26, 27, 30, .35), turq: laque(26, 118, 118, .4, .8), brique, rideau: rid, terre: laque(30, 24, 20, .9), ecorce: laque(44, 34, 32, .85), bandes: laque(200, 130, 30, .5, .8), tour: fen(8, 8, .34),
    busV: new T.MeshStandardMaterial({ color: 0x14181d, roughness: .08, metalness: .6, emissive: 0xffc27a, emissiveIntensity: .07 }), verre: new T.MeshPhysicalMaterial({ color: 0xbfd2dc, transparent: true, opacity: .20, roughness: .06, metalness: .3, side: T.DoubleSide, depthWrite: false }), vitrine: new T.MeshStandardMaterial({ color: 0x20160c, emissive: 0xffb45e, emissiveIntensity: .30, roughness: .1 }), affiche: new T.MeshBasicMaterial({ map: aft }),
    chaud: neon(0xffb768, 3.2), blanc: neon(0xfff0d8, 3), blanc2: neon(0xffe6c0, 4), neonRose: neon(0xff3d92, 3.4), neonCyan: neon(0x2ce8e2, 2.6), neonRouge: neon(0xff2a1a, 2.6) };
}

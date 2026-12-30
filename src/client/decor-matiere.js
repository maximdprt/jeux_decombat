// Matériaux du décor : photos PBR en coordonnées monde, joints, usure, coulures, eau, lumière précalculée et reflets du sol mouillé.
import * as THREE from 'three';
export const vide3D = (r, g, b) => { const t = new THREE.Data3DTexture(new Uint8Array([r, g, b, 255]), 1, 1, 1); t.format = THREE.RGBAFormat; t.needsUpdate = true; return t; };
export const NB = 40, NR = 34; // volumes et surfaces lumineuses vus par les reflets du sol
export function uniformes() { return { uT: { value: 0 }, uVis: { value: vide3D(255, 128, 128) }, uLumV: { value: vide3D(0, 0, 0) }, uVMin: { value: new THREE.Vector3(-50, 0, -50) }, uVTai: { value: new THREE.Vector3(100, 20, 100) }, uVMax: { value: 1 }, uBruit: { value: null }, uCiel: { value: null }, uCielK: { value: 1 }, uCielE: { value: new THREE.Vector2(-16, 74) }, uAtlas: { value: null }, uBas: { value: new THREE.Color(0x333333) },
  uBmin: { value: Array.from({ length: NB }, () => new THREE.Vector4(1e4, 1e4, 1e4, 0)) }, uBmax: { value: Array.from({ length: NB }, () => new THREE.Vector4(1e4, 1e4, 1e4, 0)) }, uRo: { value: Array.from({ length: NR }, () => new THREE.Vector4(1e4, 0, 0, 0)) }, uRu: { value: Array.from({ length: NR }, () => new THREE.Vector4(1, 0, 0, 0)) }, uRv: { value: Array.from({ length: NR }, () => new THREE.Vector4(0, 1, 0, 0)) }, uRt: { value: Array.from({ length: NR }, () => new THREE.Vector4(0, 0, 0, 0)) }, uRc: { value: Array.from({ length: NR }, () => new THREE.Vector4(0, 0, 0, 0)) } }; }

export const GLSL_VOL = /* glsl */`
uniform highp sampler3D uVis; uniform highp sampler3D uLumV; uniform vec3 uVMin, uVTai; uniform float uVMax;
vec3 volLum(vec3 p){ vec3 c = texture(uLumV, (p - uVMin) / uVTai).rgb; return c * c * uVMax; }
vec3 volVis(vec3 p){ return texture(uVis, (p - uVMin) / uVTai).rgb; }
`;
// À la place de aomap_fragment : occlusion du ciel et néons précalculés, avec une direction dominante pour garder le relief.
const GLSL_LUM = /* glsl */`
{ vec3 gW = normalize(vNm), nW = transformNormalByInverseViewMatrix(geometryNormal, viewMatrix); vec3 pe = vPm + gW * .34;
  vec3 vi = volVis(pe); float cote = min(1., vi.g * 1.9); float ao = nW.y > 0. ? mix(cote, vi.r, nW.y) : mix(cote, vi.b * .9, -nW.y); ao = mix(ao, 1., .06) * aoM;
  reflectedLight.indirectDiffuse *= ao;
  float so = clamp(pow(saturate(dot(geometryNormal, geometryViewDir)) + ao, exp2(-16. * material.roughness - 1.)) - 1. + ao, 0., 1.);
  #ifndef REFLET
  reflectedLight.indirectSpecular *= so;
  #endif
  vec3 L0 = volLum(pe);
  #ifndef LEGER
  const vec3 lu = vec3(.4, .4, .2); float l0 = dot(L0, lu); vec3 gr = vec3(dot(volLum(pe + vec3(.7, 0., 0.)), lu), dot(volLum(pe + vec3(0., .7, 0.)), lu), dot(volLum(pe + vec3(0., 0., .7)), lu)) - l0;
  float cn = saturate(length(gr) / (l0 + .002) * 1.7); vec3 dL = normalize(gr + gW * (l0 * .35 + .0005)); float w = mix(1., saturate(dot(nW, dL) * 1.25 + .12) * 1.25, cn);
  reflectedLight.indirectDiffuse += L0 * w * BRDF_Lambert(material.diffuseContribution) * mix(1., aoM, .6);
  vec3 dV = normalize((viewMatrix * vec4(dL, 0.)).xyz); reflectedLight.directSpecular += L0 * cn * .55 * saturate(dot(geometryNormal, dV)) * BRDF_GGX(dV, geometryViewDir, geometryNormal, material);
  #else
  reflectedLight.indirectDiffuse += L0 * BRDF_Lambert(material.diffuseContribution);
  #endif
}`;
const VERT_P = 'attribute vec4 det;varying vec4 vDet;varying vec3 vPm;varying vec3 vNm;\n';
const lier = (sh, u) => { for (const k in u) sh.uniforms[k] = u[k]; };

// Accessoires (bus, arbres…) : le matériau d'origine reçoit la même lumière que le décor.
export function brancher(m, U, o = {}) {
  if (!m.isMeshStandardMaterial || m.userData.lie === U) return m; m.userData.lie = U;
  m.onBeforeCompile = sh => { lier(sh, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vPm;varying vec3 vNm;uniform float uT;' + (o.vent ? 'float vent(vec3 p){return sin(uT*1.3+p.x*.7+p.z*.9)*.5+sin(uT*2.7+p.x*2.1+p.y*1.7)*.25;}' : '')).replace('#include <project_vertex>', `${o.vent ? 'transformed.xz += vent(instanceMatrix[3].xyz + position) * ' + o.vent + ' * smoothstep(.8, 3., position.y);' : ''}
      vec4 pmW = vec4(transformed, 1.); vec3 nmW = objectNormal;
      #ifdef USE_INSTANCING
      pmW = instanceMatrix * pmW; nmW = mat3(instanceMatrix) * nmW;
      #endif
      vPm = (modelMatrix * pmW).xyz; vNm = normalize(mat3(modelMatrix) * nmW);
      #include <project_vertex>`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vPm;varying vec3 vNm;\n' + (o.leger ? '#define LEGER\n' : '') + GLSL_VOL).replace('#include <aomap_fragment>', 'float aoM = 1.;\n' + (o.ao ? 'aoM = vColor.r; ' : '') + GLSL_LUM);
    if (o.ao) sh.fragmentShader = sh.fragmentShader.replace('#include <color_fragment>', '');
    if (o.translucide) sh.fragmentShader = sh.fragmentShader.replace('#include <lights_fragment_begin>', '#include <lights_fragment_begin>\n reflectedLight.directDiffuse += directionalLights.length() > 0 ? .0 * diffuseColor.rgb : vec3(0.);'); };
  m.customProgramCacheKey = () => 'lie' + JSON.stringify(o); m.needsUpdate = true; return m;
}

const GLSL_REFLET = /* glsl */`
uniform vec4 uBmin[${NB}]; uniform vec4 uBmax[${NB}]; uniform vec4 uRo[${NR}]; uniform vec4 uRu[${NR}]; uniform vec4 uRv[${NR}]; uniform vec4 uRt[${NR}]; uniform vec4 uRc[${NR}];
uniform sampler2D uCiel; uniform sampler2D uAtlas; uniform float uCielK; uniform vec2 uCielE; uniform vec3 uBas;
vec3 cielDir(vec3 d, float lod){ float e = degrees(asin(clamp(d.y, -1., 1.))); vec2 t = vec2(.5 + atan(d.x, -d.z) * .15915494, (e - uCielE.x) / (uCielE.y - uCielE.x)); return textureLod(uCiel, vec2(t.x, clamp(t.y, .004, .996)), lod).rgb * uCielK; }
// Rayon réfléchi contre les volumes de la carte et les surfaces lumineuses ; le flou suit la rugosité et la distance.
vec3 reflet(vec3 p, vec3 d, float ru){ float t = 1e4; vec3 nh = vec3(0.); vec3 id = 1. / (d + vec3(equal(d, vec3(0.))) * 1e-5); int bh = -1;
  for (int i = 0; i < NBV; i++) { vec3 a = (uBmin[i].xyz - p) * id, b = (uBmax[i].xyz - p) * id, lo = min(a, b), hi = max(a, b); float n = max(lo.x, max(lo.y, lo.z)), f = min(hi.x, min(hi.y, hi.z)); if (n > .02 && n < f && n < t) { t = n; nh = -sign(d) * step(lo.yzx, lo.xyz) * step(lo.zxy, lo.xyz); bh = i; } }
  float fl = ru * 5.5; vec3 c; if (bh < 0) c = cielDir(d, 2. + fl * 1.6);
  else { vec3 h = p + d * t; c = uBmin[bh].w * vec3(1., .98, .95) * (volLum(h + nh * .4) * .30 + volVis(h + nh * .4).g * uBas * 2.); c *= 1. - .25 * step(.94, fract(h.y * .28)); }
  vec3 e = vec3(0.);
  for (int i = 0; i < NRV; i++) { vec3 u = uRu[i].xyz, v = uRv[i].xyz, n = cross(u, v); float dn = dot(d, n); if (dn > -.001) continue; float k = dot(uRo[i].xyz - p, n) / dn; if (k < 0. || k > t + .45) continue; vec3 q = p + d * k - uRo[i].xyz; float hw = uRu[i].w, hh = uRv[i].w, x = dot(q, u), y = dot(q, v), bl = .015 + ru * (.08 + k * .13), by = bl * 5.5;
    float m = smoothstep(-bl, bl, hw - abs(x)) * smoothstep(-by, by, hh - abs(y)); m *= min(1., hh * 2. / by); if (m < .004) continue; vec3 col = uRc[i].rgb;
    if (uRt[i].z > 0.) { vec2 w = clamp(vec2(x / hw, y / hh) * .5 + .5, 0., 1.); col *= textureLod(uAtlas, uRt[i].xy + uRt[i].zw * w, min(6., log2(1. + bl * 110. / hh))).rgb; }
    e += col * m; }
  return c + e; }
`;
const FAUSSE = { value: null };
/* o : c, n, arm (textures), c2/n2/arm2 (seconde matière du sol), ech (mètres par répétition), pan [l, h] taille de panneau en mètres,
   drapeaux : joint, trous, coulure, mouille (0-1), sol ('ville' | 'zone'), leger, reflet, relief, metal, teinte */
export function matiere(U, o) {
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, metalness: 1, vertexColors: true, envMapIntensity: o.env ?? 1, ...(o.mat || {}) }); m.defines = { STANDARD: '' };
  const u = { tC: { value: o.c }, tN: { value: o.n }, tA: { value: o.arm }, tC2: { value: o.c2 || o.c }, tN2: { value: o.n2 || o.n }, tA2: { value: o.arm2 || o.arm }, uEch: { value: o.ech || 2.4 }, uEch2: { value: o.ech2 || o.ech || 2.4 }, uPan: { value: new THREE.Vector2(...(o.pan || [2.4, 2.4])) }, uTei: { value: new THREE.Color(...(o.teinte || [1, 1, 1])) }, uRel: { value: o.relief ?? 1 }, uRug: { value: new THREE.Vector2(...(o.rug || [1, 0])) }, uMet: { value: o.metal ?? 0 }, uMou: { value: o.mouille ?? 0 }, uJl: { value: o.joint || .007 }, uSat: { value: o.sat ?? 1 }, uCou: { value: o.coulure ?? 1 } };
  const D = []; if (o.leger) D.push('LEGER'); if (o.joint) D.push('JOINT'); if (o.trous) D.push('TROUS'); if (o.coulure) D.push('COULURE'); if (o.sol) D.push('SOL_' + o.sol.toUpperCase()); if (o.reflet) D.push('REFLET'); if (o.usure) D.push('USURE'); if (o.peinture) D.push('PEINTURE'); if (o.pastilles) D.push('PASTILLES'); if (o.metalTex) D.push('METALTEX');
  const def = D.map(d => `#define ${d}\n`).join('') + (o.reflet ? `#define NBV ${o.nbv || NB}\n#define NRV ${o.nrv || NR}\n` : '');
  m.onBeforeCompile = sh => { lier(sh, U); lier(sh, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n' + VERT_P).replace('#include <project_vertex>', '#include <project_vertex>\nvDet = det; vPm = (modelMatrix * vec4(transformed, 1.)).xyz; vNm = normalize(mat3(modelMatrix) * objectNormal);');
    let f = sh.fragmentShader;
    f = f.replace('#include <common>', `#include <common>\n${def}varying vec4 vDet;varying vec3 vPm;varying vec3 vNm;uniform float uT;uniform sampler2D uBruit,tC,tN,tA;uniform float uCou,uEch,uEch2,uRel,uMet,uMou,uJl,uSat;uniform vec2 uPan,uRug;uniform vec3 uTei;
      ${o.sol ? 'uniform sampler2D tC2,tN2,tA2;' : ''}${GLSL_VOL}${o.reflet ? GLSL_REFLET : ''}
      float hh(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      vec2 hh2(vec2 p){ return vec2(hh(p), hh(p + 17.3)); }
      // deux prélèvements d'échelles différentes, mélangés selon un bruit large : la répétition ne se voit plus
      void lire(sampler2D C, sampler2D N, sampler2D A, vec2 uv, float k, out vec3 c, out vec2 n, out vec3 a){ vec2 dx = dFdx(uv), dy = dFdy(uv);
        c = textureGrad(C, uv, dx, dy).rgb; n = textureGrad(N, uv, dx, dy).xy * 2. - 1.; a = textureGrad(A, uv, dx, dy).rgb;
        #ifndef LEGER
        vec2 v = uv * .617 + vec2(.37, .71); c = mix(c, textureGrad(C, v, dx * .617, dy * .617).rgb, k); n = mix(n, textureGrad(N, v, dx * .617, dy * .617).xy * 2. - 1., k); a = mix(a, textureGrad(A, v, dx * .617, dy * .617).rgb, k);
        #endif
      }
      ${o.sol === 'ville' ? /* glsl */`
      float bt(vec2 p, vec2 b, float r){ vec2 q = abs(p) - b + r; return length(max(q, 0.)) + min(max(q.x, q.y), 0.) - r; }
      // chaussée : avenue centrale interrompue par la place, et deux rues latérales
      float route(vec2 p){ vec2 q = p * (p.x < 0. ? -1. : 1.); float a = bt(q - vec2(34., 0.), vec2(20.5, 7.2), 3.5); float b = bt(q - vec2(43.6, 0.), vec2(3.4, 60.), .5); vec2 z = p * (p.y < 0. ? 1. : -1.); return min(a, b); }
      vec2 onde(vec2 p, float e, float dec){ vec2 c = floor(p * e), f = fract(p * e) - .5; vec2 h = hh2(c + dec); f -= (h - .5) * .5; float t = fract(uT * .9 + h.x * 7.), d = length(f), k = sin((d - t * .42) * 62.) * smoothstep(.07, 0., abs(d - t * .42)) * (1. - t) * step(h.y, .55); return f / (d + .001) * k; }` : ''}`);
    f = f.replace('#include <map_fragment>', /* glsl */`
      vec3 Nf = normalize(vNm), aN = abs(Nf), Tm, Bm; vec2 uvM;
      if (aN.y > .62) { uvM = vec2(vPm.x, -vPm.z); Tm = normalize(vec3(1., 0., 0.) - Nf * Nf.x); Bm = cross(Nf, Tm); } else if (aN.x > aN.z) { uvM = vec2(-vPm.z * sign(Nf.x), vPm.y); Tm = normalize(vec3(0., 0., -sign(Nf.x)) - Nf * -sign(Nf.x) * Nf.z); Bm = cross(Nf, Tm); } else { uvM = vec2(vPm.x * sign(Nf.z), vPm.y); Tm = normalize(vec3(sign(Nf.z), 0., 0.) - Nf * sign(Nf.z) * Nf.x); Bm = cross(Nf, Tm); }
      float loin = length(vViewPosition), sol = smoothstep(.55, .8, Nf.y); vec4 bL = texture2D(uBruit, uvM * .021 + .13), bM = texture2D(uBruit, uvM * .11), bF = texture2D(uBruit, uvM * .9);
      vec3 cM, aM; vec2 nM; vec2 dec = vec2(0.);
      #if defined(JOINT) && !defined(PASTILLES)
      dec = hh2(floor(vDet.xy) + floor(vNm.xz * 3.)) * 5.;
      #endif
      { vec2 g = uvM / uEch; lire(tC, tN, tA, g + dec, smoothstep(.42, .58, bL.r), cM, nM, aM); }
      float aoM = aM.r, ruM = aM.g, meM = 0.; vec2 nJ = vec2(0.); vec3 vc = vColor.rgb;
      #ifdef METALTEX
      meM = aM.b;
      #endif
      float surJoint = 0., eau = 0.;
      #ifdef SOL_VILLE
      { float r = route(vPm.xz); vec3 c2, a2; vec2 n2; vec2 dl = vPm.xz; vec2 dalle = vec2(1.2, 1.2); vec2 idd = floor(dl / dalle); float rang = mod(idd.y, 2.); vec2 pd = vec2(dl.x / dalle.x + rang * .5, dl.y / dalle.y); vec2 id2 = floor(pd);
        lire(tC2, tN2, tA2, uvM / uEch2 + hh2(id2) * 3., smoothstep(.4, .6, bL.g), c2, n2, a2); float aw = max(fwidth(dl.x), fwidth(dl.y)); float mr = smoothstep(-aw, aw, r);
        vec2 dj = abs(fract(pd + .5) - .5) * dalle; float j = 1. - smoothstep(.006, .010 + aw * 1.3, min(dj.x, dj.y)); j *= min(1., .02 / aw); vec2 bz = (fract(pd + .5) - .5) * dalle; vec2 pe = vec2(0.); pe.x = smoothstep(.02, .006, dj.x) * sign(bz.x); pe.y = -smoothstep(.02, .006, dj.y) * sign(bz.y);
        c2 *= (.80 + .34 * hh(id2 + 3.)) * vec3(.44, .43, .425); c2 *= 1. - .7 * j;
        // bordure de granit et caniveau
        float bo = smoothstep(.0, aw, r) * smoothstep(.30 + aw, .30, r), ca = smoothstep(-.34 - aw, -.34, r) * smoothstep(aw, 0., r); vec2 lb = vec2(vPm.x + vPm.z, 0.); float jb = 1. - smoothstep(.005, .01 + aw, abs(fract(lb.x / 1.1) - .5) * 1.1 ); c2 = mix(c2, vec3(.30, .295, .29) * (.8 + .5 * bM.g) * (1. - .6 * jb), bo); pe *= 1. - bo; j *= 1. - bo;
        cM *= vec3(.215, .22, .235) * (.75 + .6 * bL.g); cM = mix(cM, vec3(.10, .10, .105) * (.8 + .4 * bM.r), ca); float fi = smoothstep(.030, .0, abs(texture2D(uBruit, uvM * .045 + bM.rg * .018).b - .5)) * smoothstep(.5, .62, bL.b); cM *= 1. - .55 * fi * (1. - mr);
        cM = mix(cM, c2, mr); nM = mix(nM * .8, n2 * .5 + pe * .5, mr); aM = mix(aM, a2, mr); aoM = aM.r * (1. - .5 * j * mr); ruM = mix(aM.g, a2.g, mr); surJoint = j * mr;
        // pluie : film d'eau partout, flaques dans les creux et le long des bordures
        float creux = bL.a * .75 + texture2D(uBruit, vPm.xz * .052 + .4).g * .45 + .16 * exp(-abs(r + .25) * 1.4) - .06 * mr; creux += (bF.g - .5) * .014 + (bM.r - .5) * .05; eau = smoothstep(.60, .69, creux); float film = .55 + .45 * smoothstep(.35, .65, creux); film *= smoothstep(.12, .5, volVis(vPm + vec3(0., .4, 0.)).r); eau *= smoothstep(.10, .45, volVis(vPm + vec3(0., .4, 0.)).r);
        cM *= mix(1., .58, film); ruM = mix(clamp(ruM * .9, .45, .9), .23 + .16 * bM.g + .10 * mr * bF.r, film); ruM = mix(ruM, .035, eau); nM *= mix(1., .55, film); nM *= 1. - .97 * eau; cM *= 1. - .30 * eau; aoM = mix(aoM, 1., eau);
        #ifndef LEGER
        if (loin < 22.) { float k = (1. - smoothstep(9., 22., loin)) * (.20 + .8 * eau) * film; vec2 o = onde(vPm.xz, 2.6, 0.) + onde(vPm.xz + 3.7, 3.9, 9.); nM += vec2(o.x, -o.y) * .20 * k; }
        nM += (texture2D(uBruit, uvM * .35 + uT * .012).rg - .5) * .022 * eau;
        #endif
      }
      #endif
      #ifdef JOINT
      { vec2 pf = fract(vDet.xy + .5) - .5, dm = pf * uPan, aw = max(fwidth(vDet.xy) * uPan, vec2(.0004)); vec2 jj = 1. - smoothstep(vec2(uJl), vec2(uJl) + aw * 1.3 + .0015, abs(dm)); jj *= min(vec2(1.), uJl * 3. / aw); float jm = max(jj.x, jj.y); surJoint = jm;
        vec2 ch = smoothstep(vec2(uJl * 3.2), vec2(uJl), abs(dm)) * sign(dm); nJ -= ch * .55 * (1. - smoothstep(6., 26., loin)); vec2 idp = floor(vDet.xy); cM *= .90 + .20 * hh(idp + floor(Nf.xz * 2.)); aoM *= 1. - .75 * jm; cM *= 1. - .62 * jm;
        #ifdef USURE
        float be = min(abs(dm.x), abs(dm.y)); float ec = smoothstep(.050, .008, be + (bF.g - .5) * .085 + (bM.b - .45) * .06) * (1. - jm); cM = mix(cM, cM * 1.32 + .02, ec * .55); ruM = mix(ruM, .95, ec); nJ += (bF.rg - .5) * ec * .8;
        #endif
        #ifdef TROUS
        if (Nf.y < .5) { vec2 q = (abs(fract(vDet.xy) - .5) - .29) * uPan; float dq = length(q), at = max(aw.x, aw.y); float tr = 1. - smoothstep(.015, .015 + at * 1.4, dq); tr *= min(1., .03 / at); float an = smoothstep(.030, .022, dq) * (1. - tr); cM *= 1. - .66 * tr; aoM *= 1. - .7 * tr; cM *= 1. - .16 * an; nJ += q * sign(fract(vDet.xy) - .5) / .03 * an * .5; float ctr = smoothstep(.022, .0, abs(q.x)) * step(q.y * sign(fract(vDet.y) - .5), 0.) * exp(-abs(q.y) * 4.) * .4; cM *= 1. - ctr * bM.r; }
        #endif
      }
      #endif
      #ifdef PASTILLES
      { vec2 g = vPm.xz * 13.; vec2 c = floor(g); vec2 q = fract(g) - .5; float dq = length(q), aw = fwidth(g.x); float fd = 1. - smoothstep(.35, 1.1, aw); float b = smoothstep(.36 + aw, .30, dq), an = smoothstep(.17, .33, dq) * b; nJ += vec2(q.x, -q.y) / max(dq, .01) * an * .62 * fd; cM *= mix(1., mix(.80, 1.12, b), fd); ruM *= mix(1., mix(1.1, .86, b), fd); }
      { float creux = bL.a * .8 + texture2D(uBruit, vPm.xz * .061 + .2).g * .4; eau = smoothstep(.735, .76, creux) * step(.5, sol); float hum = smoothstep(.60, .74, creux); cM *= 1. - .30 * hum; ruM = mix(ruM, .34, hum * .7); ruM = mix(ruM, .03, eau); nM *= 1. - .96 * eau; nJ *= 1. - .93 * eau; float po = smoothstep(.45, .8, bM.r * .6 + bL.b * .6) * (1. - hum); cM = mix(cM, vec3(.13, .125, .115), po * .16); ruM = mix(ruM, .85, po * .3); }
      #endif
      cM *= uTei * vc; { float g = dot(cM, vec3(.3, .6, .1)); cM = mix(vec3(g), cM, uSat); }
      cM *= .82 + .40 * bL.g; ruM = clamp(ruM * uRug.x + uRug.y, .04, 1.);
      #ifdef COULURE
      if (Nf.y < .5) { float hautD = vDet.z, basD = vDet.w; vec2 su = vec2(uvM.x * .55, vPm.y * .035); float s = texture2D(uBruit, su).r * .65 + texture2D(uBruit, su * vec2(3.7, 2.)).g * .35; float co = smoothstep(.50, .72, s) * exp(-hautD * .75) + .55 * smoothstep(.58, .78, s) * exp(-hautD * .22); co = clamp(co, 0., 1.) * uCou; vec3 sale = mix(vec3(.30, .27, .22), vec3(.16, .15, .13), bM.r); cM *= mix(vec3(1.), sale * 1.6, co);
        float bd = exp(-basD * 2.6) * (.45 + .9 * bM.g); cM *= 1. - .55 * clamp(bd, 0., 1.); ruM = mix(ruM, .95, .3 * bd); float ha = smoothstep(.62, .85, bM.a) * smoothstep(.5, .7, bL.r); cM *= 1. - .22 * ha; }
      else { float t = smoothstep(.45, .8, bM.g * .6 + bL.b * .5); cM *= 1. - .22 * t; }
      #endif
      #if !defined(SOL_VILLE)
      if (uMou > 0.) { float w = uMou * mix(.55 + .45 * smoothstep(.4, .6, bM.r), 1., sol) * smoothstep(.05, .4, volVis(vPm + Nf * .4).r + .25 * volVis(vPm + Nf * .4).g); cM *= 1. - .34 * w; ruM = mix(ruM, mix(.36, .13 + .2 * bM.g, sol), w * .8); nM *= 1. - .4 * w * sol; }
      #endif
      #ifdef PEINTURE
      { float e = bF.r * .5 + bM.g * .5; float us = smoothstep(.66, .72, e + vDet.z); diffuseColor.a *= 1. - us; if (diffuseColor.a < .02) discard; }
      #endif
      diffuseColor.rgb = cM;`);
    f = f.replace('#include <color_fragment>', '').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = ruM;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = clamp(uMet + meM, 0., 1.) * (1. - eau);')
      .replace('#include <normal_fragment_maps>', 'vec3 nn3 = vec3(nM * uRel + nJ, 1.); normal = normalize((viewMatrix * vec4(normalize(Tm * nn3.x + Bm * nn3.y + Nf * nn3.z), 0.)).xyz);')
      .replace('#include <aomap_fragment>', GLSL_LUM);
    if (o.reflet) f = f.replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
      if (material.roughness < .62) { vec3 nr = transformNormalByInverseViewMatrix(geometryNormal, viewMatrix), vr = transformDirectionByInverseViewMatrix(geometryViewDir, viewMatrix); nr = normalize(nr + (texture2D(uBruit, vPm.xz * 5.3).rgb - .5).xzy * vec3(1., .0, 1.) * material.roughness * .62); vec3 rd = reflect(-vr, nr); rd.y = max(rd.y, .015); vec3 rr = reflet(vPm + vec3(0., .02, 0.), normalize(rd), material.roughness); radiance = mix(rr, radiance * volVis(vPm + vec3(0., .4, 0.)).r, smoothstep(.45, .62, material.roughness)); } else radiance *= volVis(vPm + vec3(0., .4, 0.)).r;`);
    sh.fragmentShader = f; };
  const cle = JSON.stringify([D, o.sol, o.nbv, o.nrv]); m.customProgramCacheKey = () => 'mat' + cle; return m;
}

// Vitrines : pièce fictive derrière la vitre, vue en perspective à partir d'une image rendue de face.
export function interieur(U, tex, nx, ny) {
  const m = new THREE.MeshStandardMaterial({ color: 0x050607, roughness: .07, metalness: 0, envMapIntensity: 1.1 }); m.defines = { STANDARD: '' };
  m.onBeforeCompile = sh => { lier(sh, U); sh.uniforms.tI = { value: tex };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 piece;varying vec2 vPi;' + VERT_P).replace('#include <project_vertex>', '#include <project_vertex>\nvPi = piece; vDet = det; vPm = (modelMatrix * vec4(transformed, 1.)).xyz; vNm = normalize(mat3(modelMatrix) * objectNormal);');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec2 vPi;varying vec4 vDet;varying vec3 vPm;varying vec3 vNm;uniform sampler2D tI;${GLSL_VOL}\nfloat hh(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }`)
      .replace('#include <emissivemap_fragment>', /* glsl */`{ vec3 N = normalize(vNm), T = normalize(cross(vec3(0., 1., 0.), N)); vec3 V = normalize(vPm - cameraPosition); vec3 d = vec3(dot(V, T) / vDet.x, V.y / vDet.y, -dot(V, N) / vDet.z * 2.) * vec3(2., 2., 1.); d.z = max(d.z, .02);
        vec2 r = fract(vPi), id = floor(vPi); vec3 p = vec3(r * 2. - 1., -1.); vec3 iv = 1. / (d + vec3(equal(d, vec3(0.))) * 1e-4); vec3 k = abs(iv) - p * iv; float t = min(min(k.x, k.y), k.z); p += t * d; float z = clamp(p.z * .5 + .5, 0., 1.); float s = 1. / (1. + z); vec2 q = p.xy * s * .5 + .5; q = clamp(q, .006, .994);
        float n = floor(hh(id + floor(vDet.w)) * 4.); vec2 c = vec2(mod(n, ${nx.toFixed(1)}), step(.5, fract(vDet.w))); vec2 gx = dFdx(vPi) * .7, gy = dFdy(vPi) * .7; vec2 E = vec2(${nx.toFixed(1)}, ${ny.toFixed(1)});
        vec3 i = textureGrad(tI, (vec2(c.x, E.y - 1. - c.y) + q) / E, gx / E, gy / E).rgb; float on = c.y > .5 ? step(.38, hh(id * 1.7 + floor(vDet.w))) : 1.; totalEmissiveRadiance += i * i * mix(.04, 1., on) * (c.y > .5 ? vec3(.62, .52, .42) : vec3(1.35, 1.2, 1.05)) * mix(1., .8 + .4 * hh(id + 5.), .6); }`)
      .replace('#include <aomap_fragment>', 'reflectedLight.indirectSpecular *= .35 + .65 * min(1., volVis(vPm + normalize(vNm) * .4).g * 2.);'); };
  m.customProgramCacheKey = () => 'int' + nx + ny; return m;
}
// Tubes et bandeaux lumineux : couleur par sommet, au-dessus de 1 pour le halo.
export const lumineux = k => { const m = new THREE.MeshBasicMaterial({ vertexColors: true }); m.color.setScalar(k); return m; };

import * as T from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

// Repère commun avec les GLB : origine au creux de la poignée, canon en -Z.
// Les géométries sont fusionnées par matière et par pièce animée, puis mises en cache.
export function buildModel(id, skin, info) {
  const [type, finish] = id.split('_');
  const pistol = type === 'Pistolet', pump = type === 'Pompe', sniper = type === 'Sniper';
  const color = { Magma: 0xff5a14, Neon: 0x28ebff, Cerisier: 0xff839c, Nebuleuse: 0xb181ff }[finish];
  const steel = new T.MeshStandardMaterial({ color: 0x394251, roughness: .36, metalness: .54 });
  const rubber = new T.MeshStandardMaterial({ color: 0x171b23, roughness: .79 });
  const light = new T.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 1.65 });
  const mat = [steel, rubber, skin, light], groups = [[], []];
  let moving = 0;
  const bore = pistol ? .057 : .069, end = info.muzzle[2];
  const add = (geo, m, x, y, z, rx, rz) => {
    if (geo.index) geo = geo.toNonIndexed();
    geo.rotateX(rx).rotateZ(rz).translate(x, y, z);
    // Projection latérale sur les deux flancs avec débord sur les chanfreins.
    if (m === 2) {
      const { position: p, uv } = geo.attributes;
      for (let j = 0; j < p.count; j++) {
        const u = (p.getZ(j) - end) / info.len;
        const v = (bore - p.getY(j) + Math.abs(p.getX(j)) * .45) / info.h;
        uv.setXY(j, .07 + .86 * u, T.MathUtils.clamp((pump ? .53 : .44) + .62 * v, .12, .87));
      }
    }
    (groups[moving][m] ||= []).push(geo);
  };
  function box(m, y, z, w, h, d, x = 0, rx = 0, rad = .003) {
    add(rad ? new RoundedBoxGeometry(w, h, d, 1, rad) : new T.BoxGeometry(w,h,d), m,x,y,z,rx,0);
  }
  function tube(m,y,z,r,d,x=0) {
    add(new T.CylinderGeometry(r,r,d,24),m,x,y,z,Math.PI/2,0);
  }
  // Poignée, renforts, pontet et détente
  box(1,-.015,0,.039,.127,.053,0,-.18,.009);
  for (let j=0;j<7;j++) box(0,-.063+j*.012,.009-j*.002,.041,.004,.046,0,0,.001);
  box(0,.022,-.042,.019,.009,.063);
  box(0,.039,-.069,.018,.039,.009);
  box(1,.039,-.041,.012,.033,.009,0,.23);
  if (pistol) {
    box(0,.038,-.092,.043,.028,.245);
    tube(1,bore,end+.025,.014,.05);
    moving = 1;
    box(2,.065,-.087,.047,.044,.27,0,0,.006);
    box(0,.08,-.097,.04,.016,.063);
    for (let j=0;j<7;j++) box(1,.067,.033-j*.006,.049,.026,.003,0,-.24,0);
    for (const x of [-.013,.013]) {
      box(0,.093,.03,.012,.016,.021,x);
      tube(3,.095,.041,.002,.001,x);
    }
    box(0,.093,-.206,.007,.012,.015);
    tube(3,.094,-.198,.002,.001);
    moving = 0;
    box(1,-.079,.012,.044,.015,.057);
  } else {
    // Récepteur, crosse avec appui-joue et plaque amortissante
    const front = sniper ? -.5 : pump ? -.31 : -.418;
    const rear = pump ? .065 : sniper ? .282 : .196;
    box(2,bore,-.058,.064,.082,.268,0,0,.009);
    box(1,.034,-.103,.054,.03,.146);
    if (!pump) {
      tube(0,.061,.14,.026,.19);
      box(2,.056,rear-.056,.066,.071,.149,0,0,.011);
      box(1,.087,rear-.056,.056,.021,.135);
      box(0,.014,rear,.064,.139,.04);
      box(1,.016,rear+.023,.068,.146,.019);
      box(0,.004,rear-.064,.026,.021,.15,0,.62);
    } else {
      box(1,.065,.069,.069,.089,.017);
    }
    tube(0,bore,(front+end)/2,.016,front-end+.03);
    tube(1,bore,end+.036,.023,.072);
    for (let j=0;j<3;j++) tube(0,bore,end+.01+j*.018,.024,.009);
    tube(3,bore,end+.067,.024,.003);
    box(2,bore,(front-.17)/2,.061,.071,-front-.15);
    for (let j=0;j<7;j++) box(1,.078,front+.02+j*.017,.063,.012,.011,0,.32,0);
    for (const x of [-1,1]) {
      box(3,.05,front+.072,.002,.003,.122,.031*x);
      box(1,.075,-.094,.005,.024,.104,.032*x);
      box(0,.074,-.092,.006,.02,.078,.033*x);
      box(0,.069,-.066,.022,.011,.014,.04*x);
    }
    box(1,.114,-.065,.038,.015,.23);
    for(let j=0;j<18;j++) box(0,.125,.043-j*.012,.042,.008,.008,0,0,0);
    if (sniper) {
      tube(0,.17,-.079,.029,.358);
      for (const z of [-.132,-.023]) {
        box(0,.143,z,.048,.045,.02);
        tube(1,.17,z,.036,.027);
      }
      tube(2,.17,-.253,.044,.105);
      tube(2,.17,.072,.041,.085);
      tube(1,.17,.113,.044,.025);
      tube(0,.17,.126,.037,.002);
      tube(1,.17,.128,.034,.002);
      tube(3,.17,.129,.002,.002);
      box(0,.204,-.078,.034,.034,.032);
    } else {
      // Fenêtre de visée ouverte, le réticule du HUD reste au centre.
      box(0,.139,-.047,.063,.022,.07);
      for(const x of [-.027,.027]) {
        box(1,.17,-.05,.009,.048,.03,x);
        box(3,.157,-.033,.004,.003,.004,x);
      }
      box(0,.195,-.05,.061,.009,.029);
    }
    if (pump) tube(1,.026,-.473,.017,.399);
    moving=1;
    if (pump) {
      box(1,.033,-.397,.062,.063,.185,0,0,.012);
      for(let j=0;j<10;j++) box(2,.033,-.469+j*.016,.066,.068,.011);
    } else {
      box(1,-.018,-.133,.049,.123,.082);
      if(!sniper) box(0,-.099,-.145,.048,.109,.081,0,.28,.006);
      box(2,sniper?-.077:-.144,sniper?-.133:-.158,.052,.022,.09);
      for(let j=0;j<3;j++) box(0,-.023,-.117-j*.018,.051,.089,.006);
    }
  }
  const pieces = groups.map(group => {
    const materials = [], meshes=[];
    group.forEach((list,j)=>{ materials.push(mat[j]); meshes.push(mergeGeometries(list)); });
    const geometry = mergeGeometries(meshes,true);
    geometry.computeBoundingBox();
    return { geometry, materials };
  });
  return { pieces, bore };
}

export function animateAction(weapon, phase, afterShot) {
  const slide = weapon.children[0];
  if (!slide) return;
  const id = weapon.userData.id;
  const pulse = x => Math.sin(Math.PI * T.MathUtils.clamp(x,0,1));
  slide.position.set(0,0,0);
  if (id.startsWith('Pistolet')) {
    slide.position.z = .033 * Math.max(pulse(afterShot/.1),pulse((phase-.69)/.2));
  } else if (id.startsWith('Pompe')) {
    slide.position.z = .08 * Math.max(pulse((afterShot-.12)/.37), pulse(phase));
  } else {
    const pull = pulse((phase-.2)/.57);
    slide.position.y = -.25 * pull;
    slide.position.x = -.089 * pull;
    slide.rotation.z = .22 * pull;
  }
}

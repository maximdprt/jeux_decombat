// Kit porté dans le repère de repos du GLB. Les pièces utilisent le squelette
// existant et sont regroupées en une seule passe, partagée entre les clones.
import * as T from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const kits = {
  Lumen: [0x663141, 0xffc7ba, 0xff768b],
  Nacre: [0x4e3527, 0xe9b86c, 0xffbc47],
  Iris: [0x162435, 0x9caabd, 0x42ebff],
  Sirocco: [0x402420, 0xd98947, 0xff9a23],
  Sonar: [0x1e133c, 0x9f7de8, 0xff9df8],
  Rivet: [0x37251f, 0xcd7951, 0xff660f],
  Prisme: [0x0b2548, 0xa2c3ff, 0x489aff],
  Mue: [0x310f16, 0xe45438, 0xff3114],
  Sourdine: [0x648384, 0xe3f6eb, 0x36ffc7],
  Trame: [0x0c2519, 0xe5bd67, 0x97ff41],
};
const cache = new WeakMap();
function equipment(def, skeleton) {
  const name = def.name, [base, trim, light] = kits[name];
  const parts = [];
  function attach(id, geo, pos, color, roll = 0, yaw = 0) {
    const bone = skeleton.bones.findIndex(b => b.name === id);
    if (bone < 0) return;
    geo.rotateZ(roll).rotateY(yaw).translate(...pos);
    geo.deleteAttribute('uv');
    if (geo.index) geo = geo.toNonIndexed();
    const count = geo.attributes.position.count;
    const rgb = new Float32Array(count * 3);
    const indices = new Uint16Array(count * 4);
    const weights = new Float32Array(count * 4);
    const tint = new T.Color(color);
    for (let j = 0; j < count; j++) {
      tint.toArray(rgb, j * 3);
      indices[4 * j] = bone; weights[4 * j] = 1;
    }
    geo.setAttribute('color', new T.BufferAttribute(rgb, 3));
    geo.setAttribute('skinIndex', new T.BufferAttribute(indices, 4));
    geo.setAttribute('skinWeight', new T.BufferAttribute(weights, 4));
    parts.push(geo);
  }
  const pad = (w,h,d) => new RoundedBoxGeometry(w,h,d,1,.012);
  const plate = (w,h,d) => new T.BoxGeometry(w,h,d);
  const oval = (w,h,d) => new T.SphereGeometry(1,12,8).scale(w,h,d);
  const shell = ['Rivet','Sirocco','Lumen','Trame'].includes(name);
  for (const [side, sign] of [['G',-1],['D',1]]) {
    const thigh = 'cuisse'+side, shin = 'tibia'+side;
    const [x,y] = def.rig[shin], [ankle, bottom] = def.rig['pied'+side];
    const radius = shell ? .078 : .064;
    const turn = Math.atan2(ankle-x,y-bottom);
    // Genouillère en deux épaisseurs, avec butée souple sous le pantalon.
    attach(shin, oval(radius*.84,.074, radius*.86), [x,y,0], base);
    attach(shin, pad(radius*1.52,.118,.053), [x,y-.012,radius-.004], base,turn);
    attach(shin, pad(radius*1.27,.086,.029), [x,y-.008,radius+.013], trim,turn);
    attach(shin, plate(radius,.011,.007), [x,y,radius+.028], light,turn);
    const [sx,sy]=def.rig[thigh];
    attach(thigh, oval(radius*1.14,.081,radius*1.16), [sx,sy,0], base);
    // Soufflets de coude et gants pour conserver le volume à pleine flexion.
    const [ex,ey] = def.rig['avant'+side];
    attach('avant'+side, oval(.048,.054,.051),[ex,ey,0],base);
    const [wx,wy]=def.rig['main'+side];
    attach('main'+side, pad(.078,.104,.074),[wx,wy-.054,0],base);
    attach('main'+side, pad(.016,.074,.069),[wx+sign*.039,wy-.058,0],trim);
    // Un module à la ceinture et une balise d'épaule.
    const w=shell ? .146 : .119;
    attach('bassin',pad(.082,.131,.071),[sign*w,1.012,.076],base,-sign*.12,sign*.55);
    attach('bassin',plate(.057,.014,.006),[sign*(w+.019),1.033,.106],trim,-sign*.12,sign*.55);
    const [ax,ay] = def.rig['bras'+side];
    attach('torse',oval(.053,.056,.055),[ax,ay,0],base);
  }
  // Bloc dorsal, aligné sur l'axe du buste et les attaches de chaque tenue.
  const depth = shell ? -.14 : -.118;
  attach('torse',pad(.183,.287,.098),[0,1.331,depth],base);
  attach('torse',pad(.146,.216,.038),[0,1.336,depth-.048],trim);
  attach('torse',pad(.118,.192,.032),[0,1.336,depth-.062],base);
  attach('torse',plate(.016,.132,.007),[0,1.336,depth-.079],light);
  for (const sign of [-1,1]) {
    attach('torse',pad(.041,.171,.055),[.093*sign,1.357,depth-.018],base);
    attach('torse',plate(.027,.038,.006),[.093*sign,1.396,depth-.046],light);
  }
  const result = mergeGeometries(parts);
  parts.forEach(p=>p.dispose());
  return result;
}

export function suit(def, body) {
  if (!kits[def.name]) return null;
  if (!cache.has(def)) cache.set(def,equipment(def,body.skeleton));
  const mat = new T.MeshStandardMaterial({vertexColors:true, roughness:.49,metalness:.31});
  const mesh = new T.SkinnedMesh(cache.get(def),mat);
  mesh.bind(body.skeleton, body.bindMatrix);
  mesh.frustumCulled = false;
  body.parent.add(mesh);
  return mesh;
}

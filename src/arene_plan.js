// Plan de l'arène, en unités du moteur de déplacement (1 = 1 pouce). Ce même plan sert aux collisions du jeu et à la maquette Blender.
import { box, ramp } from './mouvement/world.js';
export const U = .0254;
export function plan() {
  const L = [], b = (m, x, y, z, w, h, d, yaw = 0) => { const q = box(x, y, z, w, h, d, m, yaw); L.push(q); }, r = (m, x, y, z1, z2, w, h) => L.push(ramp(x, y, z1, z2, w, h, m));
  /** pose un élément et son double, tourné d'un demi-tour : les deux camps ont le même terrain */
  const d = (m, x, y, z, w, h, p, yaw = 0) => { b(m, x, y, z, w, h, p, yaw); b(m, -x, y, -z, w, h, p, yaw); }, dr = (m, x, y, z1, z2, w, h) => { r(m, x, y, z1, z2, w, h); r(m, -x, y, -z1, -z2, w, h); };
  b('sol', 0, -32, 0, 1900, 32, 1500);
  d('mur', 932, 0, 0, 40, 300, 1500); d('mur', 0, 0, 732, 1900, 300, 40);
  b('ciel', 0, 700, 0, 1900, 40, 1500);
  // plateforme centrale, une rampe de chaque côté
  b('beton', 0, 0, 0, 360, 96, 260); dr('rampe', -110, 0, 130, 410, 130, 96); d('orange', 120, 96, 60, 96, 44, 24);
  // couloirs à rebonds : deux murs face à face
  d('mur2', 470, 0, -60, 28, 210, 440); d('mur2', 640, 0, -60, 28, 210, 440);
  // longue pente de glissade
  dr('rampe', 800, 0, 600, 110, 190, 150); d('beton', 800, 0, 656, 190, 150, 112);
  // passerelle haute au fond
  d('metal', -250, 118, 655, 560, 12, 112); d('beton', -505, 0, 655, 50, 118, 100); d('beton', -250, 0, 690, 40, 118, 40); d('beton', 5, 0, 655, 50, 118, 100);
  // conteneurs à escalader
  d('conteneur', 300, 0, 520, 240, 102, 96); d('conteneur', 330, 102, 530, 240, 102, 96, .16); d('conteneur2', -720, 0, 330, 96, 102, 240);
  // couverts bas, à enjamber
  d('muret', 250, 0, 250, 150, 44, 26, .5); d('muret', -330, 0, 60, 26, 44, 150); d('muret', -560, 0, 470, 150, 44, 26, -.3); d('caisse', -420, 0, 300, 58, 58, 58, .2); d('caisse', -478, 0, 322, 58, 58, 58, -.1); d('caisse', -448, 58, 312, 58, 58, 58, .5);
  d('caisse', 560, 0, 330, 58, 58, 58, .3);
  // murs intermédiaires
  d('mur2', 90, 0, 440, 180, 150, 28); d('mur2', -230, 0, 420, 28, 150, 200);
  return L;
}
const m = l => l.map(([x, y, z]) => [x * U, y * U, z * U]);
export const REPERES = m([[-800, 0, 500], [800, 0, -500], [0, 96, -40], [0, 0, 560], [0, 0, -560], [555, 0, -330], [-555, 0, 330], [380, 0, 330], [-380, 0, -330], [-640, 0, 0], [720, 0, 60], [200, 0, -200]]);
export const DEPARTS = m([[-800, 2, 620], [800, 2, -620]]);
export const PIERRES = m([[0, 96, 0], [555, 0, 60], [-555, 0, -60], [800, 150, 656], [-800, 150, -656]]);

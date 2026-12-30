"""Sculpte un personnage 3D à partir de ses trois vues (face, profil, dos).

Le volume vient des silhouettes, la peau vient des images elles-mêmes.
Usage : python3 outils/sculpter_perso.py <dossier des vues> <nom> 
"""
import sys, json, numpy as np, cv2
from skimage import measure
from scipy import ndimage as ndi

SRC, NOM = sys.argv[1], sys.argv[2]
FICHE = json.load(open(f'outils/fiches/{NOM}.json'))
ECH = FICHE['taille_m'] / FICHE['hauteur_px']
import os
CX, CZ, SOL = FICHE['centre_face'], FICHE['centre_profil'], FICHE['sol']
PAS = 5  # pixels par voxel

def detourer(img):
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(float)
    h, w = lab.shape[:2]
    t = np.linspace(0, 1, w)[None, :, None]
    fond = t*lab[:, -6:].mean(1)[:, None] + (1-t)*lab[:, :6].mean(1)[:, None]
    ecart = np.linalg.norm(lab-fond, axis=2)
    m = (ecart > 20)
    # l'ombre au sol est claire et sans couleur
    ombre = np.zeros_like(m); ombre[SOL-45:] = lab[SOL-45:, :, 0] > 135
    m &= ~(ombre & (ecart < 70)); m[SOL+1:] = False
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3)))
    _, l, s, _ = cv2.connectedComponentsWithStats(m)
    m = l == 1+s[1:, 4].argmax()
    trous, n = ndi.label(~m)                      # bouche les petits trous
    tailles = ndi.sum(~m, trous, range(n+1))
    return m | (tailles[trous] < 400)

def etaler(img, m):
    """prolonge les couleurs hors silhouette pour qu'aucun liseré de fond n'apparaisse"""
    m = cv2.erode(m.astype(np.uint8), np.ones((3, 3)), iterations=2) > 0
    _, idx = ndi.distance_transform_edt(~m, return_indices=True)
    r = img[idx[0], idx[1]]
    flou = cv2.GaussianBlur(r, (0, 0), 2)
    return np.where(m[..., None], r, flou)

vues = {n: cv2.imread(f'{SRC}/{n}.png') for n in ('Face', 'Profil', 'Dos')}
def masque(n):
    f = f'outils/masques/{NOM}_{n.lower()}.png'
    return cv2.imread(f, 0) > 110 if os.path.exists(f) else detourer(vues[n])
masques = {n: masque(n) for n in vues}
def centre_dos():                       # cale le dos, vu en miroir, sur la face
    f, d = masques['Face'], masques['Dos'][:, ::-1]; meilleur = (-1, 0)
    for k in range(-90, 91):
        a, b = max(0, k), max(0, -k); w = min(f.shape[1]-a, d.shape[1]-b)
        s = (f[:, a:a+w] & d[:, b:b+w]).sum()
        if s > meilleur[0]: meilleur = (s, k)
    return d.shape[1]-1-(CX-meilleur[1])
CXB = FICHE.get('centre_dos') or centre_dos()
atlas = np.hstack([etaler(vues[n], masques[n]) for n in ('Face', 'Profil', 'Dos')])
AW, AH = atlas.shape[1], atlas.shape[0]
OP, OD = vues['Face'].shape[1], vues['Face'].shape[1]+vues['Profil'].shape[1]
cv2.imwrite(f'public/perso/{NOM}.webp', atlas, [cv2.IMWRITE_WEBP_QUALITY, 90])

F, S = masques['Face'], masques['Profil']
H, W = F.shape
X, Z = np.arange(0, W, PAS), np.arange(0, S.shape[1], PAS)
Y = np.arange(0, H, PAS)
interp = lambda pts, y: np.interp(y, [p[0] for p in pts], [p[1] for p in pts])

def lissage(v, s=3): return ndi.gaussian_filter1d(v, s)

def tranche(vol, k, x0, x1, zc, hd, p):
    if x1-x0 < 4 or hd < 2: return
    c, r = (x0+x1)/2, (x1-x0)/2
    u = np.clip(np.abs((X-c)/r), 0, 9)[:, None]**p + np.clip(np.abs((Z-zc)/hd), 0, 9)[None, :]**p
    vol[k] = np.maximum(vol[k], np.clip((1-u)*6+.5, 0, 1))

# profondeur du corps : bords avant et arrière du profil
av = np.array([np.where(S[y])[0].min() if S[y].any() else np.nan for y in range(H)])
ar = np.array([np.where(S[y])[0].max() if S[y].any() else np.nan for y in range(H)])
ok_ = ~np.isnan(av); yy = np.arange(H); av, ar = np.interp(yy, yy[ok_], av[ok_]), np.interp(yy, yy[ok_], ar[ok_])
if 'arriere' in FICHE: ar = np.minimum(ar, [interp(FICHE['arriere'], y) for y in range(H)])
bx = FICHE.get('corps_x'); entre = lambda t, y: (np.interp(y, [p[0] for p in t], [p[1] for p in t]), np.interp(y, [p[0] for p in t], [p[2] for p in t]))
sep = None if bx else {c: np.array([interp(FICHE['separation'][c], y) for y in range(H)]) for c in 'DG'}  # Droite / Gauche du perso
yb = FICHE['bras_y']

def corps():
    v = np.zeros((len(Y), len(X), len(Z)), np.float32)
    for k, y in enumerate(Y):
        xs = np.where(F[y])[0]
        if not len(xs): continue
        if bx:
            a, b = entre(bx, y); xs = xs[(xs >= a) & (xs <= b)]
            if not len(xs): continue
        elif yb[0] <= y <= yb[1]:
            xs = xs[(xs > sep['D'][y]) & (xs < sep['G'][y])]
            if not len(xs): continue
        zc, hd = (av[y]+ar[y])/2, (ar[y]-av[y])/2
        p = interp(FICHE['carrure'], y)
        if y < FICHE['entrejambe']:
            tranche(v, k, xs.min(), xs.max(), zc, hd, p)
        else:
            for g in (xs[xs < CX], xs[xs >= CX]):
                if len(g): tranche(v, k, g.min(), g.max(), zc, hd, p)
    return v

def bras(c):
    v = np.zeros((len(Y), len(X), len(Z)), np.float32)
    for k, y in enumerate(Y):
        if not yb[0] <= y <= yb[1]: continue
        xs = np.where(F[y])[0]
        if bx:
            a, b = entre(FICHE['bras_x'][c], y); xs = xs[(xs >= a) & (xs <= b)]
            if not len(xs): continue
            tranche(v, k, xs.min(), xs.max(), interp(FICHE['bras_z'], y), min(46, .49*(xs.max()-xs.min())), 2.2); continue
        marge = interp([[yb[0], 26], [330, 14], [400, 0]], y)   # rentre dans le torse à l'épaule
        xs = xs[xs < sep[c][y]+marge] if c == 'D' else xs[xs > sep[c][y]-marge]
        if not len(xs): continue
        tranche(v, k, xs.min(), xs.max(), interp(FICHE['bras_z'], y), interp(FICHE['bras_epaisseur'][c], y), 2.2)
    return v

def pan(q):                                # cape, écharpe, nageoires, natte : volumes fins
    v = np.zeros((len(Y), len(X), len(Z)), np.float32)
    for k, y in enumerate(Y):
        if not q['x'][0][0] <= y <= q['x'][-1][0]: continue
        a, b = entre(q['x'], y)
        if not q.get('libre'):
            xs = np.where(F[y])[0]; xs = xs[(xs >= a) & (xs <= b)]
            if len(xs) < 5: continue
            a, b = xs.min(), xs.max()
        zc, hd = entre(q['z'], y); tranche(v, k, a, b, zc, hd, 2.0 if q.get('libre') else 3.0)
    return v

BONES = FICHE['os']                       # nom -> [parent, x, y, z] en pixels
noms = list(BONES)
def seg(P, a, b):
    d = b-a; t = np.clip(((P-a)@d)/(d@d), 0, 1)
    return np.linalg.norm(P-(a+t[:, None]*d), axis=1)
pos = {n: np.array(b[1:], float) for n, b in BONES.items()}
def rampe(y, a, b): return np.clip((y-a)/(b-a), 0, 1)

def poids(P, partie):
    w = np.zeros((len(P), len(noms))); x, y = P[:, 0], P[:, 1]
    def met(n, v): w[:, noms.index(n)] += v
    if partie == 'pan':
        haut = 1-rampe(y, 330, 520); nat = np.abs(x-CX) < 62; t = (1-rampe(y, 60, 190))*nat
        met('tete', t); met('buste', (1-t)*haut); met('bassin', (1-t)*(1-haut)*.7)
        for c, k in (('D', x <= CX), ('G', x > CX)): met('cuisse'+c, (1-t)*(1-haut)*.3*k)
    elif partie == 'corps':
        # colonne : tête > cou > buste > ventre > bassin
        tete = 1-rampe(y, 128, 158)*1.0
        dans = np.abs(x-CX) < 62
        tete = np.where(dans, tete, 0)
        reste = 1-tete
        b = 1-rampe(y, 290, 350); v = (1-b)*(1-rampe(y, 360, 410)); h = 1-b-v
        cuisse = rampe(y, 440, 620)*np.where(y < FICHE['entrejambe'], .75, 1.0)
        cote = rampe(x, CX-45, CX+45)
        met('tete', tete); met('buste', reste*b); met('ventre', reste*v)
        jambes = reste*h*cuisse; met('bassin', reste*h*(1-cuisse))
        bas = np.where(y > 718, 1.0, .35)
        ge = pos['tibiaD'][1]; bas = np.where(y > FICHE['entrejambe']+2, 1.0, .35); ti = rampe(y, ge-33, ge+30)*bas; ch = pos['piedD'][1]; pi = rampe(y, ch-25, ch+10)
        for c, s in (('D', 1-cote), ('G', cote)):
            s = np.where(y > FICHE['entrejambe'], (x > CX) if c == 'G' else (x <= CX), s)
            met('cuisse'+c, jambes*s*(1-ti)); met('tibia'+c, jambes*s*ti*(1-pi)); met('pied'+c, jambes*s*ti*pi)
    else:
        c = partie
        ep, co, po = pos['bras'+c], pos['avantbras'+c], pos['main'+c]
        ax = (co-ep)/np.linalg.norm(co-ep); s = (P-ep)@ax/np.linalg.norm(co-ep)
        epaule = 1-np.clip((s+.12)/.42, 0, 1)
        t1 = rampe(y, co[1]-26, co[1]+26); t2 = rampe(y, po[1]-10, po[1]+12)
        met('buste', epaule*.6); met('bras'+c, (1-epaule*.6)*(1-t1)); met('avantbras'+c, (1-epaule*.6)*t1*(1-t2)); met('main'+c, (1-epaule*.6)*t1*t2)
    return w/w.sum(1, keepdims=True)

T = {k: [] for k in 'pos nor uvf uvb uvs vue idx ji jw'.split()}; base = 0
for partie, vol in [('corps', corps()), ('D', bras('D')), ('G', bras('G'))]+[('pan', pan(q)) for q in FICHE.get('pans', [])]:
    vol = ndi.gaussian_filter(vol, (1.1, .9, .9) if partie != 'pan' else (.8, .6, .6))
    vol = np.pad(vol, 1)
    vs, fs, _, _ = measure.marching_cubes(vol, .5)
    vs = (vs-1)*PAS; P = np.stack([vs[:, 1], vs[:, 0], vs[:, 2]], 1)
    # lissage de Taubin : enlève l'escalier des voxels sans dégonfler
    from scipy.sparse import coo_matrix, diags
    e = np.vstack([fs[:, [0, 1]], fs[:, [1, 2]], fs[:, [2, 0]]]); e = np.vstack([e, e[:, ::-1]])
    A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(P),)*2).tocsr(); A.data[:] = 1
    L = diags(1/np.asarray(A.sum(1)).ravel())@A
    for _ in range(8): P = P+.5*(L@P-P); P = P-.52*(L@P-P)
    # relief fin : la luminosité des images creuse ou gonfle légèrement la surface
    Q = np.stack([(P[:, 0]-CX), (SOL-P[:, 1]), (CZ-P[:, 2])], 1)*ECH   # droite du monde +x, avant +z
    a, b, c = Q[fs[:, 0]], Q[fs[:, 1]], Q[fs[:, 2]]
    n = np.cross(b-a, c-a); 
    if (n*((a+b+c)/3-Q.mean(0))).sum() < 0: fs = fs[:, ::-1]; n = -n
    N = np.zeros_like(Q); [np.add.at(N, fs[:, i], n) for i in range(3)]
    N /= np.linalg.norm(N, axis=1, keepdims=True)+1e-9
    uvf = np.stack([P[:, 0]/AW, 1-P[:, 1]/AH], 1)
    uvb = np.stack([(OD+CXB-(P[:, 0]-CX))/AW, 1-P[:, 1]/AH], 1)
    uvs = np.stack([(OP+P[:, 2])/AW, 1-P[:, 1]/AH], 1)
    # le profil n'est visible que là où rien ne le cache : tête, bras, bas des jambes
    y = P[:, 1]
    ok = np.ones(len(P)) if partie != 'corps' else np.maximum(1-rampe(y, 112, 128), rampe(y, 575, 600))
    if partie == 'D': ok = rampe(y, 300, 345)
    if partie == 'pan': ok = np.zeros(len(P))
    W4 = poids(P, partie); o = np.argsort(-W4, 1)[:, :4]; w = np.take_along_axis(W4, o, 1); w /= w.sum(1, keepdims=True)
    for k, val in dict(pos=Q, nor=N, uvf=uvf, uvb=uvb, uvs=uvs, vue=ok[:, None], idx=fs+base, ji=o, jw=w).items(): T[k].append(val)
    base += len(Q)

T = {k: np.vstack(v) for k, v in T.items()}
# fichier compact : positions sur 16 bits, normales et poids sur 8 ; les coordonnées d'image se recalculent
lo, hi = T['pos'].min(0), T['pos'].max(0)
R = dict(pos=np.round((T['pos']-lo)/(hi-lo)*65535).astype('<u2'), nor=np.round(T['nor']*127).astype('i1'), vue=np.round(np.clip(T['vue'], 0, 1)*255).astype('u1'), ji=T['ji'].astype('u1'), jw=np.round(T['jw']*255).astype('u1'), idx=T['idx'].astype('<u2' if len(T['pos']) < 65536 else '<u4'))
blob = b''; tete = dict(attributs={}, os={}, lo=lo.round(5).tolist(), hi=hi.round(5).tolist(), uv=dict(cx=CX, cz=CZ, sol=SOL, ech=ECH, op=OP, od=OD, cxb=int(CXB), l=AW, h=AH), taille=FICHE['taille_m'])
for k, a in R.items():
    tete['attributs'][k] = dict(debut=len(blob), n=int(a.size), t=a.dtype.str.strip('|<'), pas=int(a.shape[1])); blob += a.tobytes(); blob += b'\0'*(-len(blob) % 4)
for n, b in BONES.items(): tete['os'][n] = dict(parent=b[0], p=[round(v, 4) for v in ((b[1]-CX)*ECH, (SOL-b[2])*ECH, (CZ-b[3])*ECH)])
open(f'public/perso/{NOM}.bin', 'wb').write(blob); json.dump(tete, open(f'public/perso/{NOM}.json', 'w'))
print(NOM, len(T['pos']), 'sommets', len(T['idx']), 'triangles', len(blob)//1024, 'Ko')

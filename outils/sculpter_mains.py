"""Sculpte les mains gantées et les manches, posées sur le fusil (repère de l'arme, en mètres :
x à droite, y en haut, z vers le joueur). Les matières viennent de la planche Gants.png."""
import sys, json, numpy as np, cv2
from skimage import measure
from scipy import ndimage as ndi
G = cv2.imread(sys.argv[1])

def carreau(img, x, y, t, sortie, taille=512, flou=70):
    p = cv2.resize(img[y:y+t, x:x+t], (taille, taille), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    p = p/(cv2.GaussianBlur(p, (0, 0), flou)+1e-3)*p.mean((0, 1))         # enlève l'éclairage de la photo
    r = np.roll(p, (taille//2, taille//2), (0, 1))                        # raccord invisible
    u = np.abs(np.linspace(-1, 1, taille)); m = np.clip((1-np.maximum(u[None], u[:, None]))*4, 0, 1)[..., None]
    cv2.imwrite(sortie, np.clip(r*m+p*(1-m) if False else p*m+r*(1-m), 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 90])
carreau(G, 1330, 760, 130, 'public/perso/toile.webp', flou=16)
def cuir(sortie, n=512, cellules=1500):
    """grain de cuir : cellules irrégulières séparées par de fins sillons, teinte prise sur le gant"""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(4); p = r.random((cellules, 2)); q = np.vstack([p+[i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)])
    g = (np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1).reshape(-1, 2)+.5)/n
    d, _ = cKDTree(q).query(g, k=2); s = np.clip((d[:, 1]-d[:, 0])*n/3.2, 0, 1).reshape(n, n)
    b = ndi.gaussian_filter(r.random((n, n)), 26, mode='wrap'); b = (b-b.mean())/b.std()
    f = ndi.gaussian_filter(r.random((n, n)), 1, mode='wrap'); f = (f-f.mean())/f.std()
    v = (.70+.30*s)*(1+.07*b)*(1+.03*f)
    cv2.imwrite(sortie, np.clip(v[..., None]*np.array([64, 62, 62]), 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 92])
cuir('public/perso/cuir.webp')

V = lambda *a: np.array(a, float)
def capsule(P, a, b, ra, rb):
    d = b-a; t = np.clip(((P-a)@d)/(d@d+1e-12), 0, 1); return np.linalg.norm(P-(a+t[..., None]*d), axis=-1)-(ra+(rb-ra)*t)
def ellips(P, c, r, axes=None):
    q = P-c; q = q@axes.T if axes is not None else q
    k = np.linalg.norm(q/r, axis=-1); return (k-1)*min(r)
def smin(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b*(1-h)+a*h-k*h*(1-h)

def doigt(P, pts, r):
    d = 9*np.ones(P.shape[:-1])
    for i in range(len(pts)-1):
        a, b = V(*pts[i]), V(*pts[i+1]); s = r*(1-.07*i)
        d = smin(d, capsule(P, a, b, s, s*.94), .003)
        m = a+(b-a)*.5                                                   # couture en travers de chaque phalange
        d += .0009*np.exp(-(((P-m)@((b-a)/np.linalg.norm(b-a)))/.0016)**2)
    return d

def mailler(f, lo, hi, pas, matiere):
    ax = [np.arange(l, h, pas) for l, h in zip(lo, hi)]
    P = np.stack(np.meshgrid(*ax, indexing='ij'), -1); d = f(P)
    vs, fs, n, _ = measure.marching_cubes(d.astype(np.float32), 0, spacing=(pas,)*3, gradient_direction='ascent')
    e = .0008; Q = vs+np.array(lo)
    g = np.stack([f((Q+e*np.eye(3)[i])[None])[0]-f((Q-e*np.eye(3)[i])[None])[0] for i in range(3)], -1)
    g /= np.linalg.norm(g, axis=1, keepdims=True)+1e-9
    a, b, c = Q[fs[:, 0]], Q[fs[:, 1]], Q[fs[:, 2]]
    if ((np.cross(b-a, c-a)*g[fs[:, 0]]).sum()) < 0: fs = fs[:, ::-1]
    return Q, g, fs, np.full(len(Q), matiere)

def bras(cote):
    if cote == 'D':
        D = [[(.034,-.052,.050),(.030,-.052,.014),(.021,-.050,-.018)]] + [
             [(.033,-.071-.0195*i,.046+.006*i),(.029,-.073-.0195*i,.006+.006*i),(.004,-.075-.0195*i,-.005+.006*i),(-.024,-.076-.0195*i,.010+.006*i),(-.025,-.076-.0195*i,.028+.006*i)] for i in range(3)]
        pouce = [(.018,-.050,.088),(-.016,-.040,.078),(-.029,-.044,.048),(-.029,-.050,.018)]
        paume = [((.026,-.088,.072),(.017,.036,.030)),((.022,-.062,.080),(.020,.024,.020))]
        poignet, coude, dos = V(.032,-.112,.118), V(.115,-.265,.43), V(1,.1,.1)
    elif cote == 'K':                                                     # poing droit fermé sur le couteau, lame vers la gauche
        D = [[(x*.96,.029,.006),(x,.021,-.019),(x,-.010,-.023),(x,-.025,-.007),(x*.98,-.021,.009)] for x in (-.031, -.0095, .0115, .0310)]
        pouce = [(-.036,.004,.052),(-.050,-.006,.024),(-.049,-.019,.000),(-.036,-.026,-.012)]
        paume = [((.000,.020,.036),(.041,.017,.036)),((-.024,.004,.050),(.018,.019,.026))]
        poignet, coude, dos = V(.010,.010,.088), V(.105,-.150,.36), V(0,1,.12)
    elif cote == 'L':                                                     # main gauche ouverte, doigts relâchés
        D = [[(x,.004,-.040+d),(x*1.14,.005,-.078+d*1.3),(x*1.17,-.009,-.103+d*1.6),(x*1.12,-.026,-.117+d*1.9)] for x, d in ((.031,.003),(.0105,-.002),(-.0105,.001),(-.0300,.011))]
        pouce = [(.030,-.008,.022),(.053,-.014,-.006),(.063,-.020,-.034),(.062,-.026,-.052)]
        paume = [((.000,-.001,.000),(.041,.017,.045)),((.022,-.006,.018),(.021,.018,.030))]
        poignet, coude, dos = V(.000,-.002,.058), V(-.075,-.140,.34), V(0,1,.10)
    else:
        zs = [-.352,-.330,-.308,-.287]
        D = [[(-.040,-.030,z+.006),(-.021,-.050,z),(.014,-.051,z-.002),(.040,-.030,z-.002),(.042,-.006,z)] for z in zs]
        pouce = [(-.048,-.030,-.262),(-.050,.004,-.285),(-.040,.026,-.315),(-.030,.034,-.338)]
        paume = [((-.040,-.042,-.300),(.019,.024,.044)),((-.046,-.040,-.265),(.019,.026,.028))]
        poignet, coude, dos = V(-.062,-.066,-.222), V(-.235,-.275,.12), V(-1,-.35,0)
        articulations = [f[0] for f in D]
    dos = dos/np.linalg.norm(dos); av = (coude-poignet)/np.linalg.norm(coude-poignet)
    def main(P):
        d = 9*np.ones(P.shape[:-1])
        for c, r in paume: d = smin(d, ellips(P, V(*c), r), .014)
        d = smin(d, capsule(P, V(*paume[0][0]), poignet+av*.02, .024, .027), .016)
        r = [.0102, .0106, .0100, .0088] if cote in 'GKL' else [.0098, .0104, .0100, .0088]
        doigts = 9*np.ones(P.shape[:-1])
        for f, ri in zip(D, r): doigts = np.minimum(doigts, doigt(P, f, ri))
        d = smin(d, doigts, .007)
        d = smin(d, doigt(P, pouce, .0118), .008)
        for f in D:                                                      # coques de protection
            a, b = V(*f[0]), V(*f[1])
            d = smin(d, ellips(P, a+dos*.0085, (.0118, .0106, .0106)), .0012)
            m = (a+b)/2; d = smin(d, ellips(P, m+dos*.0066, (.0078, .0072, .0092)), .0010)
        d = smin(d, ellips(P, V(*paume[0][0])+dos*.012+av*.012, (.011, .017, .021)), .004)
        q = P-V(*paume[0][0]); u = q@np.cross(av, dos)/np.linalg.norm(np.cross(av, dos)); w = q@av
        for c in (-.021, .021): d += .0009*np.exp(-((u-c)/.0011)**2)*(np.abs(w) < .05)
        d += .0009*np.exp(-((w-.030)/.0011)**2)
        return d
    bande = poignet+av*.030
    perp = dos-av*(dos@av); perp /= np.linalg.norm(perp); tiers = np.cross(av, perp)
    def cyl(P, c, r, h, arrondi):
        q = P-c; s = q@av; rad = np.sqrt((q@perp)**2/.80+(q@tiers)**2/1.12)
        return np.maximum(rad-r, np.abs(s)-h)-arrondi
    def poignee(P): return np.minimum(cyl(P, bande, .0315, .015, .002), cyl(P, bande+av*.006, .0325, .006, .002))
    def patte(P):
        q = P-(bande+perp*.0305+av*.002); return np.maximum(np.maximum(np.abs(q@perp)-.0032, np.abs(q@av)-.0125), np.abs(q@tiers)-.0085)-.0006
    L = np.linalg.norm(coude-bande)
    def manche(P):
        q = P-bande; s = q@av; t = np.clip(s/L, 0, 1.3); a = np.arctan2(q@tiers, q@perp)
        plis = .0030*np.sin(s*62+2.2*np.sin(a+.6)+.9*a)*np.clip(1.15-t*.55, .3, 1)+.0010*np.sin(s*131+2*a+2*np.sin(s*31))
        plis += .003*np.exp(-((a-1.2)/.07)**2)
        rad = np.sqrt((q@perp)**2/.88+(q@tiers)**2/1.08); r = .0375+.026*np.clip(t*1.6, 0, 1)**.7
        return np.maximum(rad-r-plis*np.clip(s/.03, 0, 1), np.maximum(.010-s, s-L*1.25))*.7
    boite = lambda pts, m: (np.min(pts, 0)-m, np.max(pts, 0)+m)
    pts = np.array([p for f in D for p in f]+pouce+[c for c, _ in paume]+[poignet])
    return [mailler(main, *boite(pts, .036), .0019, 0),
            mailler(poignee, *boite(np.array([bande]), .046), .0021, 1),
            mailler(patte, *boite(np.array([bande+perp*.03]), .022), .0012, 2),
            mailler(manche, *boite(np.array([bande, bande+av*L*1.25]), .085), .0042, 3)]

for c in 'DGKL':
    morceaux = bras(c); T = dict(pos=[], nor=[], mat=[], idx=[]); base = 0
    for q, n, f, m in morceaux: T['pos'].append(q); T['nor'].append(n); T['mat'].append(m[:, None]); T['idx'].append(f+base); base += len(q)
    tete, blob = {}, b''
    for k, v in T.items():
        a = np.vstack(v).astype('<u4' if k == 'idx' else '<f4'); tete[k] = dict(debut=len(blob), n=int(a.size), t=a.dtype.str.strip('<'), pas=int(a.shape[1])); blob += a.tobytes()
    open(f'public/perso/main{c}.bin', 'wb').write(blob); json.dump({'attributs': tete}, open(f'public/perso/main{c}.json', 'w'))
    print(c, base, 'sommets', sum(len(f) for f in T['idx']), 'triangles')

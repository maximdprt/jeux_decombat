"""Atlas des enseignes au néon : tubes, halo sur un fond à lames. python decor_enseignes.py SORTIE.webp ATLAS.json"""
import sys, json, numpy as np, cv2, math
W, H = 2048, 1024; S = 2; A = np.zeros((H, W, 3), 'f4'); J = {}
AMB, CY, ROSE = np.array([1, .52, .13]), np.array([.10, .92, .95]), np.array([1, .28, .55]); rng = np.random.default_rng(4)
def enseigne(nom, x, y, w, h, col, dessin, lames='v', ep=11, fond=1.):
    m = np.zeros((h * S, w * S), 'u1'); P = lambda pts, f=False: cv2.polylines(m, [np.round(np.array(pts) * [w * S, h * S] * 8).astype(int)], f, 255, int(ep * S), cv2.LINE_AA, 3)
    C = lambda cx, cy, r, a0=0, a1=360: P([(cx + r * h / w * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, 60)])
    R = lambda x0, y0, x1, y1: cv2.rectangle(m, (int(x0 * w * S), int(y0 * h * S)), (int(x1 * w * S), int(y1 * h * S)), 255, -1)
    def T(t, cx, cy, e, k=2): (tw, th), _ = cv2.getTextSize(t, cv2.FONT_HERSHEY_DUPLEX, e, 1); cv2.putText(m, t, (int(cx * w * S - tw / 2), int(cy * h * S + th / 2)), cv2.FONT_HERSHEY_DUPLEX, e, 255, int(k * S), cv2.LINE_AA)
    dessin(P, C, R, T); m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype('f4') / 255; b = lambda s: cv2.GaussianBlur(m, (0, 0), s)
    coeur = np.clip(cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3)), iterations=max(1, int(ep * .22))), (0, 0), 1.2), 0, 1); hal = b(7) * .55 + b(22) * .65 + b(60) * .9
    t = np.arange(w if lames == 'v' else h) / 14; f = t % 1; l = np.where(f < .74, .55 + .45 * np.sin(np.minimum(f / .74, 1) * np.pi), .06) * (.85 + .3 * rng.random(len(t) + 1)[(t).astype(int)]); l = np.tile(l, (h, 1)) if lames == 'v' else np.tile(l[:, None], (1, w)); l = l * (.86 + .28 * cv2.resize(rng.random((h // 40 + 2, w // 40 + 2)).astype('f4'), (w, h), interpolation=cv2.INTER_CUBIC))
    yy = np.linspace(0, 1, h)[:, None]; bord = np.exp(-yy * 9) + np.exp(-(1 - yy) * 9)
    im = l[..., None] * (col * (.10 * fond + hal[..., None] * .62 + bord[..., None] * .20) + .012) + m[..., None] * col * .95 + coeur[..., None] * (1 - col) * .75
    A[y:y + h, x:x + w] = im; e = 3; J[nom] = dict(a=[(x + e) / W, 1 - (y + h - e) / H, (x + w - e) / W, 1 - (y + e) / H], cl=[round(float(v), 3) for v in col], r=round(w / h, 3))
def glyphe(P, C, R, T): P([(.40, .80), (.40, .50), (.54, .22), (.66, .47), (.53, .74), (.46, .60), (.55, .42)]); P([(.36, .34), (.45, .16), (.50, .27)]); P([(.60, .82), (.70, .62)])
def losanges(P, C, R, T): P([(.5, .10), (.80, .27), (.5, .44), (.20, .27)], True); P([(.5, .40), (.72, .535), (.5, .67), (.28, .535)], True); P([(.5, .66), (.80, .81), (.5, .94), (.20, .81)], True)
def arcs(P, C, R, T): P([(.02 + .55 * t, .92 - 1.15 * t + .52 * t * t) for t in np.linspace(0, 1, 40)]); C(.73, .45, .17); P([(.36, .96), (.46, .62), (.60, .46), (.67, .45)]); P([(.03, .93), (.97, .93)])
def croissant(P, C, R, T): P([(.24 + .52 * math.sin(t), .10 + .5 * (1 - math.cos(t)) * .98) for t in np.linspace(.0, 1.6, 40)]); P([(.76, .22), (.30, .46)]); [R(.26 + i * .17, .74, .35 + i * .17, .92) for i in range(3)]
def fleur(P, C, R, T):
    for k in range(5):
        a = k * 2 * math.pi / 5 - math.pi / 2; q = [(.5 + (.12 + .24 * math.sin(t)) * math.cos(a + (t - 1.57) * .42), .5 + (.12 + .24 * math.sin(t)) * math.sin(a + (t - 1.57) * .42)) for t in np.linspace(0, 3.14, 24)]; P(q)
    C(.5, .5, .06)
def reyn(P, C, R, T):
    x = .10; w = .15
    P([(x, .82), (x, .2), (x + w * .8, .2), (x + w * .8, .5), (x, .5)]); P([(x + w * .35, .5), (x + w * .85, .82)]); x += .22; P([(x + w, .2), (x, .2), (x, .82), (x + w, .82)]); P([(x, .5), (x + w * .8, .5)]); x += .22; P([(x, .2), (x + w * .5, .5), (x + w, .2)]); P([(x + w * .5, .5), (x + w * .5, .82)]); x += .22; P([(x, .82), (x, .2), (x + w, .82), (x + w, .2)])
def bandes(P, C, R, T): [P([(.08 + i * .13, .78), (.16 + i * .13, .22)]) for i in range(4)]; P([(.66, .5), (.92, .5)]); P([(.84, .26), (.92, .5), (.84, .74)])
def cible(P, C, R, T): C(.5, .5, .33); C(.5, .5, .15); P([(.5, .06), (.5, .28)]); P([(.5, .72), (.5, .94)])
enseigne('glyphe', 0, 0, 1024, 460, AMB, glyphe, 'h', 15); enseigne('arcs', 0, 460, 1024, 360, CY, arcs, 'v', 11, 2.2); enseigne('losanges', 1024, 0, 300, 640, CY, losanges, 'v', 11, 1.8); enseigne('croissant', 1324, 0, 300, 640, AMB, croissant, 'v', 11, 1.4)
enseigne('fleur', 1624, 0, 424, 424, ROSE, fleur, 'h', 10); enseigne('reyn', 1024, 640, 600, 200, CY, reyn, 'v', 10, 1.2); enseigne('bandes', 0, 820, 700, 204, AMB, bandes, 'v', 11); enseigne('cible', 1624, 424, 424, 416, AMB, cible, 'v', 11)
enseigne('bandesc', 700, 840, 700, 184, CY, bandes, 'v', 10); enseigne('fleurc', 1400, 840, 640, 184, CY, lambda P, C, R, T: [C(.12 + i * .19, .5, .28) for i in range(5)], 'v', 9)
v = np.clip(A, 0, 1); cv2.imwrite(sys.argv[1], (v ** (1 / 2.2) * 255).astype('u1')[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 86]); json.dump(J, open(sys.argv[2], 'w')); print(J)

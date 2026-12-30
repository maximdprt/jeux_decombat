"""Assemble un panorama : rendu Cycles + ciel composé, brume selon la distance, étalonnage.
python -I decor_assemble.py zone|ville RENDU.exr DISTANCE.exr SORTIE.webp LARGEUR CIEL.hdr [lune.webp]
Couvre tout l'azimut (u = .5 + atan2(x, -z) / 2pi) et les élévations E0 à E1 en degrés."""
import sys, os, numpy as np, cv2, OpenEXR
def lire(f): return next(np.asarray(v.pixels, 'f4') for k, v in OpenEXR.File(f).channels().items() if v.pixels.ndim == 3)
MODE, EXR, ZEX, SORTIE, W, HDR = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), sys.argv[6]
E0, E1, ER = -16, 74, 52; H = round(W * (E1 - E0) / 360); HR = round(W * (ER - E0) / 360)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
im = lire(EXR) if MODE == 'zone' else np.zeros((4, 8, 4), 'f4'); zz = lire(ZEX)[..., 0] if MODE == 'zone' else np.zeros((4, 8), 'f4')
im = cv2.resize(im, (W, HR), interpolation=cv2.INTER_AREA if im.shape[1] >= W else cv2.INTER_CUBIC); zz = cv2.resize(zz, (W, HR), interpolation=cv2.INTER_NEAREST)
rgba = np.zeros((H, W, 4), 'f4'); rgba[H - HR:] = im; Z = np.full((H, W), 1e5, 'f4'); Z[H - HR:] = np.where(zz > 1, zz, 1e5)
el = np.radians(E1 - (np.arange(H) + .5) / H * (E1 - E0))[:, None]; az = ((np.arange(W) + .5) / W - .5) * 2 * np.pi; az = np.broadcast_to(az, (H, W)); y = np.sin(el); lin = lambda h: ((np.array([h >> 16, h >> 8 & 255, h & 255]) / 255.) ** 2.2).astype('f4')
# nuages d'un ciel photographié : rapport à une version très floue, donc sans son dégradé
hd = np.maximum(cv2.imread(HDR, -1)[..., ::-1], 0).astype('f4'); hh, hw = hd.shape[:2]; hd = hd[:hh // 2]; g = hd.mean(-1); tuile = np.concatenate([g] * 3, 1); lg = np.log(tuile + 1e-3); fl = cv2.GaussianBlur(lg, (0, 0), hw / 26); d = (lg - fl)[:, hw:2 * hw]
def nuage(dec, ez):
    mx = ((az / (2 * np.pi) + .5 + dec) % 1 * hw).astype('f4'); my = ((1 - np.clip(np.degrees(el) * ez, .2, 89) / 90) * (hh / 2)).astype('f4'); return cv2.remap(d, np.broadcast_to(mx, (H, W)), np.broadcast_to(my, (H, W)).copy(), cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)
r2 = np.random.default_rng(3)
def bruit(e, o=6):
    s = np.zeros((H, W), 'f4'); a = 1; t = 0
    for i in range(o):
        n = e * 2 ** i; k = r2.random((max(3, round(n * H / W * 3)) + 1, n), 'f4'); k = np.concatenate([k, k[:, :2]], 1); b = cv2.resize(k, (int(W * (n + 2) / n), H), interpolation=cv2.INTER_CUBIC)[:, :W]; s += a * b; t += a; a *= .5
    return s / t
if MODE == 'zone':
    t = np.clip(y, 0, 1)[..., None]; ciel = lin(0x2f86cf) + (lin(0x8fcdf0) - lin(0x2f86cf)) * np.exp(-t * 5.5); ciel = ciel + (lin(0xe2f1fa) - ciel) * np.exp(-t * 17) * .8
    n = nuage(.12, 1.) * .9 + (bruit(10, 7) - .5) * 1.1; bas = sm(0, .06, y) * (1 - sm(.30, .75, y)); c = sm(-.02, .85, n + .24 * bas) * (.45 + .55 * bas); c = c * .97
    omb = cv2.GaussianBlur(c.astype('f4'), (0, 0), W / 260); omb = np.roll(omb, -W // 170, 0); om = np.clip(1.08 - .42 * omb * c, .55, 1.1)[..., None]; ciel = ciel * (1 - c[..., None]) + c[..., None] * np.array([1.12, 1.12, 1.14]) * om
    a = rgba[..., 3:]; brume = lin(0xb4d6ec); f = (1 - np.exp(-np.maximum(Z - 60, 0) / 4600))[..., None] * .92; bb = np.exp(-np.maximum(y, 0) * 26)[..., None] * (1 - np.exp(-Z / 500))[..., None] * .34; f = 1 - (1 - f) * (1 - bb)
    col = rgba[..., :3] * 1.12; col = col * (1 - f * a) + brume * f * a
    # écharpes de nuages accrochées aux flancs
    ech = sm(.52, .72, bruit(14, 7)) * np.exp(-((y - .10) / .055) ** 2) * sm(300, 900, Z)
    # embruns au pied des cascades
    bn = bruit(40, 5); emb = np.zeros((H, W), 'f4')
    for ad, l in [(-72, 6.5), (-50, 2.6), (57, 3), (108, 6), (133, 3), (-124, 3), (177, 3)]:
        da = np.abs((np.degrees(az) - ad + 180) % 360 - 180); emb += np.exp(-(da / l) ** 2) * np.exp(-((np.degrees(el) + 1.5) / 3.6) ** 2)
    emb = np.clip(emb * (.25 + 1.5 * sm(.3, .7, bn)) * sm(70, 150, Z), 0, .92)[..., None]; col = col * (1 - emb) + np.array([.92, .97, 1.02]) * emb
    out = col + ciel * (1 - a); out = out * (1 - .75 * ech[..., None]) + np.array([1, 1.02, 1.05]) * .75 * ech[..., None]
else:
    t = np.clip(y, 0, 1)[..., None]; haut, mil, bas, sol = lin(0x27437f), lin(0x5c74b4), lin(0xc793a6), lin(0xe2a184); w = np.exp(-((((az - .15 + np.pi) % (2 * np.pi)) - np.pi) / 1.1) ** 2)[..., None]
    ciel = haut + (mil - haut) * np.exp(-t * 3.2); ciel = ciel + (bas - ciel) * np.exp(-t * 8.5) * (.45 + .5 * w); ciel = ciel + (sol - ciel) * np.exp(-t * 20) * (.35 + .6 * w)
    n = nuage(.47, 1.05) * .8 + (bruit(9, 7) - .5) * 1.7; n2 = nuage(.80, .7) * .6 + (bruit(22, 6) - .5) * 1.5; c = sm(-.05, .75, n) * sm(.0, .10, y); d2 = sm(.05, .8, n2) * sm(.02, .16, y) * .6
    rose = np.exp(-np.maximum(y, 0) * 5)[..., None] * (.4 + .6 * w); sombre = lin(0x34406b); clair = lin(0xd98f98); cl = sombre + (clair - sombre) * np.clip(rose * .95 + .16 * (1 - c[..., None]), 0, 1); ciel = ciel * (1 - .80 * c[..., None]) + cl * .80 * c[..., None]; ciel = ciel * (1 - d2[..., None] * .5) + (sombre * .6 + clair * .4) * d2[..., None] * .5
    # lune brisée
    lu = cv2.imread(sys.argv[7], -1).astype('f4') / 255; lw = round(W * 33 / 360); lh = round(lw * lu.shape[0] / lu.shape[1]); lu = cv2.resize(lu, (lw, lh), interpolation=cv2.INTER_AREA if lw < lu.shape[1] else cv2.INTER_CUBIC); cx, cy = round(W * (.5 + -7 / 360)), round(H * (E1 - 31) / (E1 - E0)); y0, x0 = cy - lh // 2, cx - lw // 2; al = np.clip(lu[..., 3:], 0, 1) * (1 - .22 * c[y0:y0 + lh, x0:x0 + lw, None]); L = np.clip(lu[..., 2::-1], 0, 1) ** 2.2 * 1.75
    mx, my = cx - round(lw * .078), cy; dd = np.hypot(np.arange(W)[None] - mx, np.arange(H)[:, None] - my) / (lw * .31); ciel += np.exp(-np.maximum(dd - 1, 0) * 1.7)[..., None] * np.array([.10, .12, .17]); ciel[y0:y0 + lh, x0:x0 + lw] = ciel[y0:y0 + lh, x0:x0 + lw] * (1 - al) + L * al
    # silhouettes de tours en cinq plans, du plus loin au plus proche
    out = ciel.copy(); ppd = W / 360; hy = lambda e: int(H * (E1 - e) / (E1 - E0)); r = np.random.default_rng(21); brume = lin(0x8d86ab) * .8
    for p in range(5):
        f = [.80, .66, .50, .34, .22][p]; n = [90, 80, 64, 50, 34][p]; base = lin([0x4a5272, 0x3e4766, 0x333c58, 0x2a324a, 0x222940][p])
        for i in range(n):
            a = r.random() * 360; l = [2.2, 2.8, 3.6, 4.6, 6][p] * (.6 + .9 * r.random()); h = [7, 9, 11, 12, 11][p] * (.35 + 1.1 * r.random() ** 1.7); 
            if abs((a - 173 + 180) % 360 - 180) < 13 + l and h > 11: h *= .5
            for k in range(1 + int(r.random() * 3)):
                x0 = int((a - l / 2 * (1 - .22 * k)) * ppd); x1 = int((a + l / 2 * (1 - .22 * k)) * ppd); y1 = hy(h * (.72 + .14 * k)) if k < 2 else hy(h); xs = np.arange(x0, x1) % W; yb = hy(-6); col = np.tile(base, (yb - y1, len(xs), 1)); m = int(len(xs) * (.55 + .2 * r.random())); col[:, m:] *= .62
                gw, gh = max(2, int(ppd * [.09, .12, .16, .2, .26][p])), max(3, int(ppd * [.13, .17, .22, .28, .36][p])); gx, gy = np.arange(len(xs)), np.arange(yb - y1); on = r.random((len(gy) // gh + 1, len(gx) // gw + 1)); etage = r.random(len(gy) // gh + 1) < .25; on = np.where(etage[:, None], on * .55, on); te = r.random(on.shape)
                L1 = on[gy // gh][:, gx // gw]; T1 = te[gy // gh][:, gx // gw]; vis = ((gy % gh) < gh * .55)[:, None] & ((gx % gw) < gw * .7)[None]; w1 = (L1 < .24) & vis; cw = np.where(T1[..., None] < .72, np.array([1, .62, .30]), np.array([.35, .85, 1.])); col = np.where(w1[..., None], cw * (.35 + .75 * T1[..., None]), col)
                if r.random() < .35: q = [0, len(xs) - 2, m][int(r.random() * 3)]; e = max(1, int(ppd * .07)); col[:, q:q + e] = np.array([.12, .95, 1.]) if r.random() < .7 else np.array([1, .55, .18])
                ff = f + (.92 - f) * np.exp(-np.maximum((yb - gy - y1 - (yb - hy(0))) / ppd, 0) / 5.)[:, None, None]; out[y1:yb, xs] = col * (1 - ff) + (brume * .55 + out[y1:yb, xs] * .45) * ff

    out[hy(-2):] = out[hy(-2):] * .5 + brume * .28
out = np.clip(out, 0, None); out = out / (1 + np.maximum(out.max(-1, keepdims=True) - .8, 0) * .6)
v = np.clip(out, 0, 1) ** (1 / 2.2) * 255 + (r2.random((H, W, 1)) - .5); cv2.imwrite(SORTIE, np.clip(v, 0, 255).astype('u1')[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 88]); print(SORTIE, W, H, os.path.getsize(SORTIE) // 1024, 'Ko')

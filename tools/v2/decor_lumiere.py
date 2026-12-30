"""Calcule la lumière indirecte d'une carte dans une grille 3D : visibilité du ciel et éclairage des enseignes, avec occlusion et un rebond.
python decor_lumiere.py entree.json DOSSIER ; écrit <id>_vis.webp, <id>_lum.webp (tranches en y, planche) et <id>_vol.json"""
import sys, json, numpy as np, cv2, os
from numba import njit, prange
J = json.load(open(sys.argv[1])); OUT = sys.argv[2]; id = J['id']; X, Z = J['dim'][0] / 2 + 1, J['dim'][1] / 2 + 1; pas = .5 if id == 'ville' else .36; HT = 12.0 if id == 'ville' else 7.2
nx, nz, ny = round(2 * X / pas), round(2 * Z / pas), round(HT / (pas * (1 if id == 'ville' else 1))); occ = [list(o) for o in J['occ']]
for r in J['rampes']: # rampes en marches d'occlusion
    n = 12
    for i in range(n):
        a, b = i / n, (i + 1) / n; a, b = (a, b) if r['sens'] > 0 else (1 - b, 1 - a); h = r['y0'] + (r['y1'] - r['y0']) * (i + .3) / n
        occ.append([r['x0'] + (r['x1'] - r['x0']) * a, r['y0'], r['z0'], r['x0'] + (r['x1'] - r['x0']) * b, h, r['z1']] if r['axe'] == 'x' else [r['x0'], r['y0'], r['z0'] + (r['z1'] - r['z0']) * a, r['x1'], h, r['z0'] + (r['z1'] - r['z0']) * b])
B = np.array(occ + [[-99, -2, -99, 99, 0, 99]], 'f4')
P, C, NN, A = [], [], [], []
for l in J['lum']:
    o, u, v, n = map(np.array, (l['o'], l['u'], l['v'], l['n'])); n = n / np.linalg.norm(n); a = max(1, min(14, round(l['w'] / 1.1))); b = max(1, min(4, round(l['h'] / 1.1))); aire = l['w'] * (max(l['h'], .30) if not l.get('fil') else .34)
    for i in range(a):
        for j in range(b): P.append(o + u * l['w'] * (i + .5) / a + v * l['h'] * (j + .5) / b + n * .12); C.append(np.array(l['c']) * l['i'] * aire / (a * b)); NN.append(n); A.append(1. if not l.get('fil') else .35)
P, C, NN, A = (np.array(q, 'f4').reshape(-1, d) if d else np.array(q, 'f4') for q, d in ((P, 3), (C, 3), (NN, 3), (A, 0))); print(id, 'grille', nx, ny, nz, 'volumes', len(B), 'points', len(P))
@njit(fastmath=True)
def libre(p, d, tm, B):
    for k in range(len(B)):
        a, b = 1e-3, tm
        for i in range(3):
            if abs(d[i]) < 1e-7:
                if p[i] < B[k, i] or p[i] > B[k, i + 3]: a = 1e9; break
            else:
                q, r = (B[k, i] - p[i]) / d[i], (B[k, i + 3] - p[i]) / d[i]
                if q > r: q, r = r, q
                a = max(a, q); b = min(b, r)
                if a > b: break
        if a <= b: return False
    return True
@njit(parallel=True, fastmath=True)
def calcul(nx, ny, nz, X, Z, pas, B, P, C, NN, A, D):
    V = np.zeros((ny, nz, nx, 3), np.float32); L = np.zeros((ny, nz, nx, 3), np.float32); S = np.zeros((ny, nz, nx), np.uint8)
    for iz in prange(nz):
        for iy in range(ny):
            for ix in range(nx):
                p = np.array([-X + (ix + .5) * pas, (iy + .5) * pas, -Z + (iz + .5) * pas], np.float32); dd = False
                for k in range(len(B)):
                    if B[k, 0] < p[0] < B[k, 3] and B[k, 1] < p[1] < B[k, 4] and B[k, 2] < p[2] < B[k, 5]: dd = True; break
                if dd: S[iy, iz, ix] = 1; continue
                h = 0.; hw = 0.; g = 0.; gw = 0.; b = 0.; bw = 0.
                for k in range(len(D)):
                    d = D[k]; v = libre(p, d, 60., B); w = d[1]
                    # le ciel, plus un sol clair pour la composante basse
                    hw += w; gw += 1 - w * .6; h += w * v; g += (1 - w * .6) * v
                V[iy, iz, ix, 0] = h / hw; V[iy, iz, ix, 1] = .5 * g / gw + .5 * h / hw * .5; V[iy, iz, ix, 2] = g / gw * .8
                for k in range(len(P)):
                    e = P[k] - p; r2 = e[0] * e[0] + e[1] * e[1] + e[2] * e[2]
                    if r2 > 324.: continue
                    r = np.sqrt(r2); d = e / r; cs = -(d[0] * NN[k, 0] + d[1] * NN[k, 1] + d[2] * NN[k, 2]); cs = max(0., cs * A[k] + (1 - A[k]) * .6)
                    f = cs / (r2 + .35)
                    if f * (C[k, 0] + C[k, 1] + C[k, 2]) < 2.5e-3: continue
                    if libre(p, d, r - .06, B): L[iy, iz, ix] += C[k] * np.float32(f)
    return V, L, S
g = (1 + 5 ** .5) / 2; n = 72; i = np.arange(n) + .5; y = i / n; t = 2 * np.pi * i / g; D = np.stack([np.sqrt(1 - y * y) * np.cos(t), y, np.sqrt(1 - y * y) * np.sin(t)], -1).astype('f4')
V, L, S = calcul(nx, ny, nz, X, Z, pas, B, P, C, NN, A, D)
# rebond : diffusion floue de la lumière reçue, puis remplissage des cellules pleines depuis leurs voisines
from scipy.ndimage import gaussian_filter, distance_transform_edt
libre_ = (S == 0).astype('f4'); fl = lambda a, s: np.stack([gaussian_filter(a[..., k] * libre_, s) / (gaussian_filter(libre_, s) + 1e-3) for k in range(a.shape[-1])], -1)
L = L + .30 * fl(L, 2.6) + .16 * fl(L, 7); idx = distance_transform_edt(S, return_distances=False, return_indices=True); L = L[tuple(idx)]; V = V[tuple(idx)]; L = fl(L, .55) * libre_[..., None] + L * (1 - libre_[..., None])
mx = float(np.percentile(L.max(-1), 99.93)); print('max', L.max(), 'retenu', mx)
cols = 6 if id == 'ville' else 5; rows = -(-ny // cols)
def planche(a, f, q):
    o = np.zeros((rows * nz, cols * nx, 3), 'f4')
    for k in range(ny): o[k // cols * nz:(k // cols + 1) * nz, k % cols * nx:(k % cols + 1) * nx] = a[k]
    cv2.imwrite(f, (np.clip(o, 0, 1) * 255 + .5).astype('u1')[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, q]); print(f, o.shape, os.path.getsize(f) // 1024, 'Ko')
planche(V, f'{OUT}/{id}_vis.webp', 101); planche(np.sqrt(np.clip(L / mx, 0, 1)), f'{OUT}/{id}_lum.webp', 101)
json.dump(dict(n=[nx, ny, nz], cols=cols, min=[-X, 0, -Z], tai=[nx * pas, ny * pas, nz * pas], max=round(mx, 4)), open(f'{OUT}/{id}_vol.json', 'w'))

"""Bruit répétable sur 4 canaux (quatre échelles) pour les matériaux. python decor_bruit.py SORTIE.webp"""
import sys, numpy as np, cv2
r = np.random.default_rng(11); n = 512; o = []
for e0, oc in ((4, 6), (6, 5), (5, 6), (3, 4)):
    f = np.fft.fftfreq(n) * n; k = np.hypot(*np.meshgrid(f, f)); s = np.where(k >= e0 * .8, 1 / np.maximum(k, 1) ** 1.75, 0) * (k < e0 * 2 ** oc); a = np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n))) * s).real; q = a.argsort(None).argsort().reshape(n, n) / n / n; g = (a - a.mean()) / a.std(); o.append(np.clip(.5 + g * .17, 0, 1))
im = (np.stack(o, -1) * 255).astype('u1'); cv2.imwrite(sys.argv[1] + '.png', im[..., [2, 1, 0]]); cv2.imwrite(sys.argv[1], np.concatenate([im[..., [2, 1, 0]], np.repeat(im[..., 3:], 3, -1)], 1), [cv2.IMWRITE_WEBP_QUALITY, 101]); import os; os.remove(sys.argv[1] + '.png'); print(os.path.getsize(sys.argv[1]))

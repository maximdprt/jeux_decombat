"""Panorama lointain de la Zone, calculé une fois avec Cycles : falaises, cascades, forêt, sommets, anneau brisé.
python tools/v2/decor_pano_zone.py SORTIE_DOSSIER PBR_DOSSIER [largeur] [echantillons] [u0 u1]
u0 u1 : ne calcule qu'une tranche d'azimut (0 à 1), écrite dans zone_part.exr
Repère : Blender (x, y, z) = jeu (x, -z, y). Azimut u = .5 + atan2(x, -z) / 2pi."""
import bpy, sys, math, numpy as np
from mathutils import Vector
OUT, PBR = sys.argv[1], sys.argv[2]; W = int(sys.argv[3]) if len(sys.argv) > 3 else 2048; SPP = int(sys.argv[4]) if len(sys.argv) > 4 else 24
E0, E1 = -16, 52  # élévations gardées
rng = np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene

# ---- bruit de gradient tuilé, vectorisé
P = rng.permutation(512); P = np.concatenate([P, P]); GA = rng.random(1024) * 2 * np.pi
def perlin(x, y):
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); xf, yf = x - xi, y - yi; xi &= 511; yi &= 511
    f = lambda t: t * t * t * (t * (t * 6 - 15) + 10); u, v = f(xf), f(yf)
    def g(ix, iy, dx, dy): a = GA[P[P[ix & 511] + (iy & 511)]]; return np.cos(a) * dx + np.sin(a) * dy
    a = g(xi, yi, xf, yf); b = g(xi + 1, yi, xf - 1, yf); c = g(xi, yi + 1, xf, yf - 1); d = g(xi + 1, yi + 1, xf - 1, yf - 1)
    return (a + (b - a) * u + ((c + (d - c) * u) - (a + (b - a) * u)) * v) * 1.5
def fbm(x, y, o=6, g=.5):
    s, a, t = 0, 1, 0
    for i in range(o): s = s + a * perlin(x * 2.03 ** i + 17 * i, y * 2.03 ** i - 9 * i); t += a; a *= g
    return s / t
def crete(x, y, o=7, g=.5):
    s, a, t, w = 0, 1, 0, 1
    for i in range(o):
        n = 1 - np.abs(perlin(x * 2.1 ** i + 31 * i, y * 2.1 ** i + 11 * i)); n = n * n * w; w = np.clip(n * 1.6, 0, 1); s = s + a * n; t += a; a *= g
    return s / t
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def dang(a, c): return np.abs((a - c + np.pi) % (2 * np.pi) - np.pi)
rad = math.radians
# azimuts (0 = -z jeu, 90 = +x) des massifs de falaises : (centre, largeur, distance du pied, hauteur)
FAL = [(rad(-62), rad(44), 118, 92), (rad(62), rad(26), 190, 66), (rad(118), rad(40), 128, 96), (rad(-128), rad(28), 200, 70), (rad(178), rad(16), 240, 60)]
def hauteur(x, y):
    d = np.hypot(x, y); a = np.arctan2(x, y); wx = x + 22 * fbm(x / 70, y / 70, 4); wy = y + 22 * fbm(x / 70 + 50, y / 70 + 9, 4); dw = np.hypot(wx, wy)
    h = -14 + 11 * fbm(x / 130, y / 130, 5) * sm(40, 160, d) + sm(150, 700, d) * 55 - 4 * sm(30, 90, d)
    for c, l, r, H in FAL:
        m = 1 - sm(l * .62, l, dang(a, c) + .10 * fbm(d / 60, a * 6, 3)); r2 = r + 46 * fbm(a * 5 + c * 9, d * 0 + 3, 3) + 13 * np.abs(perlin(a * 34, d * 0 + 1.5)) + 5 * np.abs(perlin(a * 90, d * 0 + 7.5)); H = H * (.86 + .75 * fbm(a * 4 + c, d * 0 + 5.5, 3))
        t = sm(0, 16, dw - r2) * .55 + sm(24, 38, dw - r2) * .28 + sm(52, 74, dw - r2) * .17
        h = h + m * (H * t * (1 + .16 * fbm(x / 60 + 4, y / 60, 4)) + 14 * sm(80, 300, dw - r2))
    M = sm(500, 1500, d) * (crete(x / 1150 + 3.3, y / 1150 + 1.7) ** 1.5) * 900 * (.62 + .5 * np.clip(np.cos(a * 2 + .5) * .5 + .5, 0, 1)) + sm(1300, 3200, d) * 120
    return h + M
def grille(n, R, nom, trou=0):
    t = np.linspace(-1, 1, n); t = np.sign(t) * np.abs(t) ** 1.0 * R; X, Y = np.meshgrid(t, t); Z = hauteur(X, Y)
    v = np.stack([X, Y, Z], -1).reshape(-1, 3); i = np.arange(n * n).reshape(n, n); f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    c = v[f].mean(1); d = np.maximum(np.abs(c[:, 0]), np.abs(c[:, 1])); f = f[d >= trou]
    me = bpy.data.meshes.new(nom); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(len(f) * 4); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(len(f)) * 4); me.polygons.foreach_set('loop_total', np.full(len(f), 4)); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); me.update(calc_edges=True)
    o = bpy.data.objects.new(nom, me); sc.collection.objects.link(o); return o
near = grille(680, 520, 'proche'); far = grille(760, 5200, 'loin', 505)

# ---- matériaux
def noeuds(nom):
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Specular IOR Level'].default_value = .15; b.inputs['Roughness'].default_value = .95; return m, nt, b
def img(nt, n, ech, nc=False):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{PBR}/{n}.webp', check_existing=True); t.projection = 'BOX'; t.projection_blend = .3
    if nc: t.image.colorspace_settings.name = 'Non-Color'
    g = nt.nodes.new('ShaderNodeNewGeometry'); mp = nt.nodes.new('ShaderNodeVectorMath'); mp.operation = 'SCALE'; mp.inputs['Scale'].default_value = 1 / ech; nt.links.new(g.outputs['Position'], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0]); return t.outputs['Color']
def terrain(nom, loin):
    m, nt, b = noeuds(nom); N, L = nt.nodes, nt.links; g = N.new('ShaderNodeNewGeometry'); s = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'], s.inputs[0]); ps = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], ps.inputs[0])
    def ma(op, a, c=0., cl=False):
        n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = cl
        for i, v in enumerate((a, c)): (L.new(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v))
        return n.outputs[0]
    def mix(f, a, c, mode='MIX'):
        n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode
        for k, v in ((0, f), (6, a), (7, c)): (L.new(v, n.inputs[k]) if hasattr(v, 'links') else setattr(n.inputs[k], 'default_value', v))
        return n.outputs[2]
    def bruit(e, det=8, st=None):
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = det; v = N.new('ShaderNodeVectorMath'); v.operation = 'MULTIPLY'; v.inputs[1].default_value = st or (e, e, e); L.new(g.outputs['Position'], v.inputs[0]); L.new(v.outputs[0], n.inputs['Vector']); return n.outputs[0]
    k = 9 if loin else 1
    r1 = img(nt, 'Rock058_c', 26 * k); r2 = img(nt, 'Rock063_c', 17 * k); hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = .32; hs.inputs['Value'].default_value = 2.1; L.new(r1, hs.inputs['Color']); hs2 = N.new('ShaderNodeHueSaturation'); hs2.inputs['Saturation'].default_value = .3; hs2.inputs['Value'].default_value = 1.25; L.new(r2, hs2.inputs['Color'])
    roche = mix(ma('MULTIPLY', ma('SUBTRACT', bruit(.03 / k), .42), 5, True), hs.outputs[0], hs2.outputs[0])
    strie = bruit(0, 6, (.16 / k, .16 / k, .012 / k)); roche = mix(.75, roche, mix(ma('MULTIPLY', ma('SUBTRACT', strie, .36), 3.4, True), (.18, .19, .21, 1), (1.15, 1.1, 1.02, 1)), 'MULTIPLY')
    herbe = mix(bruit(.05), (.028, .055, .016, 1), (.085, .125, .032, 1)); herbe = mix(.5, herbe, img(nt, 'Ground037_c', 9), 'OVERLAY')
    fg = ma('MULTIPLY', ma('SUBTRACT', ma('ADD', s.outputs[2], ma('MULTIPLY', ma('SUBTRACT', bruit(.09 / k), .5), .7)), .66 if not loin else .72), 7, True); col = mix(fg, roche, herbe)
    if loin:
        nl = ma('MULTIPLY', ma('SUBTRACT', ma('ADD', ps.outputs[2], ma('MULTIPLY', ma('SUBTRACT', bruit(.004), .5), 420)), 300), .008, True); fn = ma('MULTIPLY', ma('SUBTRACT', ma('ADD', s.outputs[2], ma('MULTIPLY', ma('SUBTRACT', bruit(.02), .5), .5)), .50), 7, True)
        col = mix(ma('MULTIPLY', nl, .6), col, mix(.5, roche, (.5, .5, .53, 1))); col = mix(ma('MULTIPLY', nl, fn), col, (.86, .89, .95, 1))
    L.new(col, b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .9; bp.inputs['Distance'].default_value = 5 * k; h = ma('ADD', ma('MULTIPLY', strie, .8), ma('ADD', ma('MULTIPLY', bruit(.12 / k, 10), .8), ma('MULTIPLY', bruit(.5 / k, 8), .2))); L.new(h, bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal']); return m
near.data.materials.append(terrain('t1', False)); far.data.materials.append(terrain('t2', True))

# ---- conifères : couronnes de branches irrégulières
def sapin(i):
    r = np.random.default_rng(i); V, F = [], []; H = 1
    for k in range(15):
        z = .10 + .88 * k / 15; R = (.20 * (1 - z) ** .85 + .012) * (.85 + .3 * r.random()); n = 9; o = r.random() * 6; b = len(V); V.append((0, 0, min(1, z + .11)))
        for j in range(n * 2):
            a = o + j * math.pi / n; q = R * (1 if j % 2 == 0 else .42) * (.7 + .55 * r.random()); V.append((math.cos(a) * q, math.sin(a) * q, z - (.045 if j % 2 == 0 else .0) - .03 * r.random()))
        for j in range(n * 2): F.append((b, b + 1 + j, b + 1 + (j + 1) % (n * 2)))
    b = len(V); V += [(.012, 0, -.05), (-.006, .01, -.05), (-.006, -.01, -.05), (0, 0, .9)]; F += [(b, b + 1, b + 3), (b + 1, b + 2, b + 3), (b + 2, b, b + 3)]
    me = bpy.data.meshes.new(f's{i}'); me.from_pydata(V, [], F); return me
ms, nt, b = noeuds('aiguille'); oi = nt.nodes.new('ShaderNodeObjectInfo'); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (.012, .028, .014, 1); mx.inputs[7].default_value = (.045, .075, .026, 1); nt.links.new(oi.outputs['Random'], mx.inputs[0]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
S = [sapin(i) for i in range(5)]
for m in S: m.materials.append(ms)
pts = []; n = 60000; A = rng.random(n) * 2 * np.pi; D = 62 + rng.random(n) ** .8 * 950; X, Y = np.sin(A) * D, np.cos(A) * D; Z = hauteur(X, Y); e = 1.5; nz = 1 / np.sqrt(1 + ((hauteur(X + e, Y) - Z) / e) ** 2 + ((hauteur(X, Y + e) - Z) / e) ** 2); dens = fbm(X / 60, Y / 60, 4)
CA = [(-72, 20), (-50, 6), (57, 8), (108, 18), (133, 6), (-124, 9), (177, 8)]; libre = np.all([(dang(A, rad(c)) * D > l * .75 + 3) | (D > 330) for c, l in CA], 0); ok = libre & (nz > .62) & (dens + rng.random(n) * .5 > .10) & (Z < 330) & ((D > 95) | (rng.random(n) < .4)); X, Y, Z, D = X[ok], Y[ok], Z[ok], D[ok]; print('sapins', len(X))
# un quadrilatère par arbre : Cycles y pose une instance à l'échelle de la face
for q in range(5):
    i = np.arange(q, len(X), 5); h = (9 + rng.random(len(i)) * 11) / 2; t = rng.random(len(i)) * 6.28; c = np.stack([X[i], Y[i], Z[i] - .4], -1); u = np.stack([np.cos(t), np.sin(t), 0 * t], -1) * h[:, None]; w = np.stack([-np.sin(t), np.cos(t), 0 * t], -1) * h[:, None]
    v = np.stack([c - u - w, c + u - w, c + u + w, c - u + w], 1).reshape(-1, 3); me = bpy.data.meshes.new('semis'); me.from_pydata(v.tolist(), [], np.arange(len(v)).reshape(-1, 4).tolist())
    p = bpy.data.objects.new('semis', me); sc.collection.objects.link(p); o = bpy.data.objects.new('arbre', S[q]); sc.collection.objects.link(o); o.parent = p; p.instance_type = 'FACES'; p.use_instance_faces_scale = True; p.show_instancer_for_render = False

# ---- cascades : nappes plaquées sur la falaise
mc, nt, b = noeuds('eau'); N, L = nt.nodes, nt.links; tc = N.new('ShaderNodeUVMap'); vm = N.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY'; vm.inputs[1].default_value = (30, 1.1, 1); L.new(tc.outputs[0], vm.inputs[0]); nn = N.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = 1; nn.inputs['Detail'].default_value = 9; L.new(vm.outputs[0], nn.inputs['Vector'])
se = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs[0], se.inputs[0]); cr = N.new('ShaderNodeMath'); cr.operation = 'PINGPONG'; cr.inputs[1].default_value = .5; L.new(se.outputs[0], cr.inputs[0]); a1 = N.new('ShaderNodeMath'); a1.operation = 'MULTIPLY_ADD'; a1.inputs[1].default_value = 3.2; a1.inputs[2].default_value = -.95; L.new(cr.outputs[0], a1.inputs[0]); a2 = N.new('ShaderNodeMath'); a2.operation = 'MULTIPLY_ADD'; a2.inputs[1].default_value = 2.6; L.new(nn.outputs[0], a2.inputs[0]); L.new(a1.outputs[0], a2.inputs[2]); a3 = N.new('ShaderNodeMath'); a3.operation = 'SUBTRACT'; a3.use_clamp = True; a3.inputs[1].default_value = .75; L.new(a2.outputs[0], a3.inputs[0]); se2 = N.new('ShaderNodeMapRange'); se2.inputs[1].default_value = .30; se2.inputs[2].default_value = .72; se2.inputs[3].default_value = .30; se2.inputs[4].default_value = 1.05; L.new(nn.outputs[0], se2.inputs[0]); cc = N.new('ShaderNodeCombineColor'); [L.new(se2.outputs[0], cc.inputs[i]) for i in range(3)]; L.new(cc.outputs[0], b.inputs['Base Color'])
L.new(a3.outputs[0], b.inputs['Alpha']); b.inputs['Base Color'].default_value = (.93, .96, 1, 1); b.inputs['Emission Color'].default_value = (.8, .9, 1, 1); b.inputs['Emission Strength'].default_value = .05
CASC = [(-72, 20), (-50, 6), (57, 8), (108, 18), (133, 6), (-124, 9), (177, 8)]
for ad, larg in CASC:
    a = rad(ad); u = np.array([math.sin(a), math.cos(a)]); t = np.array([u[1], -u[0]]); ds = np.linspace(60, 330, 900); hh = hauteur(u[0] * ds, u[1] * ds)
    # sommet : premier replat haut ; pied : début de la pente
    H = hh.max() if ad != 0 else 0; top = np.argmax(hh > hh[ds < 300].max() * .88); pied = top
    while pied > 0 and hh[pied] > -7: pied -= 1
    nv = 26; nu = 12; V, F, UV = [], [], []
    DD = 1e9
    for j in range(nv):
        q = j / (nv - 1); z = hh[top] + 1.2 - q * (hh[top] - hh[pied] + 3); dd = min(DD, ds[np.argmax(hh[:top + 1] >= min(z, hh[top]))] - 2.2 - 3 * min(1, q * 3)) if j else ds[top]; DD = dd
        w = larg * (1 + q * .5)
        for i in range(nu):
            s = i / (nu - 1) - .5; p = u * (dd - .8 * math.sin(i * 1.7 + ad)) + t * s * w; V.append((p[0], p[1], z)); UV.append((i / (nu - 1), q * (hh[top] - hh[pied]) / 40))
        if j < 1: V[-nu:] = [(v[0] + u[0] * 9, v[1] + u[1] * 9, v[2]) for v in V[-nu:]]
    for j in range(nv - 1):
        for i in range(nu - 1): k = j * nu + i; F.append((k, k + 1, k + nu + 1, k + nu))
    me = bpy.data.meshes.new('c'); me.from_pydata(V, [], F); uv = me.uv_layers.new(); uv.data.foreach_set('uv', np.array([UV[l.vertex_index] for l in me.loops]).ravel()); me.materials.append(mc); me.shade_smooth(); o = bpy.data.objects.new('c', me); sc.collection.objects.link(o); print('cascade', ad, round(ds[top]), round(hh[top]), round(hh[pied]))

# ---- anneau brisé, blocs sculptés
AN = (226, 288, 186)
def anneau():
    V, F = [], []; seg = 420; sec = 26; R0 = 78; vides = [(.70, .055), (1.62, .05), (3.35, .07), (5.0, .04)]; idx = {}
    for i in range(seg):
        a = i / seg * 2 * np.pi
        if any(abs(a - c) < l for c, l in vides): continue
        bl = math.floor(a * 9); r = np.random.default_rng(bl + 40); ep = 1 + .35 * r.random(); des = 7 + 11 * r.random() ** 2 + 9 * max(0, float(fbm(np.array([a * 7.]), np.array([2.]), 3)[0])) + (13 if r.random() > .75 else 0)
        for j in range(sec):
            t = j / sec * 4; k = int(t); f = t - k; q = [(-1 + 2 * f, 1), (1, 1 - 2 * f), (1 - 2 * f, -1), (-1, -1 + 2 * f)][k]; dr = q[0] * 12 * ep; dz = 5 if q[1] > .99 else (q[1] * 5 if q[1] > 0 else q[1] * des * (1 - .55 * abs(q[0])))
            idx[i, j] = len(V); V.append(((R0 + dr) * math.cos(a), (R0 + dr) * math.sin(a), dz))
    for i in range(seg):
        for j in range(sec):
            A = [(i, j), ((i + 1) % seg, j), ((i + 1) % seg, (j + 1) % sec), (i, (j + 1) % sec)]
            if all(k in idx for k in A): F.append([idx[k] for k in A])
        if (i, 0) in idx and ((i + 1) % seg, 0) not in idx: F.append([idx[i, j] for j in range(sec)])
        if (i, 0) in idx and ((i - 1) % seg, 0) not in idx: F.append([idx[i, j] for j in range(sec)][::-1])
    V = np.array(V); X, Y, Z = V.T; n = fbm(X / 9 + Z / 7, Y / 9 - Z / 8, 5); L = np.hypot(X, Y); V[:, 0] += X / L * n * 4; V[:, 1] += Y / L * n * 4; V[:, 2] += fbm(X / 6 + 3, Y / 6 + Z / 5, 5) * np.where(Z > 4, .7, 4.5)
    V[:, 2] += 1.6 * np.round(fbm(X / 11 + 9, Y / 11, 3) * 4) * (Z < 0); me = bpy.data.meshes.new('an'); me.from_pydata(V.tolist(), [], F); return me
mr, nt, b = noeuds('pierre'); N, L = nt.nodes, nt.links; g = N.new('ShaderNodeNewGeometry'); s = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'], s.inputs[0]); hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = .18; hs.inputs['Value'].default_value = 2.6; L.new(img(nt, 'Plaster007_c', 20), hs.inputs['Color'])
n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = .16; n1.inputs['Detail'].default_value = 10; L.new(g.outputs['Position'], n1.inputs['Vector']); br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = .07; br.inputs['Mortar Size'].default_value = .012; br.inputs['Color1'].default_value = (.9, .9, .9, 1); br.inputs['Color2'].default_value = (.6, .6, .62, 1); br.inputs['Mortar'].default_value = (.12, .12, .13, 1); L.new(g.outputs['Position'], br.inputs['Vector']); mm = N.new('ShaderNodeMix'); mm.data_type = 'RGBA'; mm.blend_type = 'MULTIPLY'; mm.inputs[0].default_value = .8; L.new(hs.outputs[0], mm.inputs[6]); L.new(br.outputs[0], mm.inputs[7]); mg = N.new('ShaderNodeMix'); mg.data_type = 'RGBA'; k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value = 6; k.inputs[2].default_value = -5.1; k.use_clamp = True; L.new(s.outputs[2], k.inputs[0]); L.new(k.outputs[0], mg.inputs[0]); L.new(mm.outputs[2], mg.inputs[6]); mg.inputs[7].default_value = (.17, .2, .08, 1); L.new(mg.outputs[2], b.inputs['Base Color']); bp = N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = 3; L.new(n1.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
an = bpy.data.objects.new('an', anneau()); an.data.materials.append(mr); sc.collection.objects.link(an); an.location = AN; an.rotation_euler = (rad(-7), rad(6), rad(25))
def caillou(c, r, i):
    q = np.random.default_rng(i); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1, location=c); o = bpy.context.object; v = np.array([p.co[:] for p in o.data.vertices]); f = fbm(v[:, 0] * 1.4 + i * 3 + v[:, 2], v[:, 1] * 1.4 + v[:, 2] * 1.3, 5); v = v * (1 + .7 * f)[:, None] * r * np.array([1, .85, 1.25]); o.data.vertices.foreach_set('co', v.ravel()); o.data.materials.append(mr); o.rotation_euler = q.random(3) * 6
for i in range(34):
    a = rng.random() * 6.28; R = 78 + rng.normal() * 26; caillou((AN[0] + R * math.cos(a), AN[1] + R * math.sin(a), AN[2] + rng.normal() * 16 - 6), .7 + rng.random() ** 3 * 5, i)

# ---- lumière, caméra, rendu
sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 5.2; sun.angle = .01; sun.color = (1, .93, .82); so = bpy.data.objects.new('s', sun); sc.collection.objects.link(so); so.rotation_euler = Vector((.30, -.60, .74)).to_track_quat('Z', 'Y').to_euler()
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.5, .68, .95, 1); bg.inputs[1].default_value = 1.15
cd = bpy.data.cameras.new('c'); cd.type = 'PANO'; cd.panorama_type = 'EQUIRECTANGULAR'; cd.clip_end = 20000; co = bpy.data.objects.new('c', cd); co.location = (0, 0, 2.5); co.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(co); sc.camera = co
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.cycles.transparent_max_bounces = 8; r.resolution_x = W; r.resolution_y = W // 2; r.film_transparent = True; r.use_border = True; r.use_crop_to_border = True; U = [float(v) for v in sys.argv[5:7]] or [0, 1]; NOM = 'zone' if len(sys.argv) < 6 else 'zone_part'; r.border_min_x, r.border_max_x = U; r.border_min_y = (E0 + 90) / 180; r.border_max_y = (E1 + 90) / 180
vl = sc.view_layers[0]; IS = r.image_settings; IS.media_type = 'IMAGE'; IS.file_format = 'OPEN_EXR'; IS.color_depth = '16'; r.filepath = f'{OUT}/{NOM}.exr'; bpy.ops.render.render(write_still=True)
# seconde passe : distance, pour la brume
md = bpy.data.materials.new('dist'); md.use_nodes = True; nt = md.node_tree; nt.nodes.clear(); lp = nt.nodes.new('ShaderNodeLightPath'); em = nt.nodes.new('ShaderNodeEmission'); ou = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(lp.outputs['Ray Length'], em.inputs['Strength']); nt.links.new(em.outputs[0], ou.inputs[0])
vl.material_override = md; sc.cycles.samples = 4; sc.cycles.use_denoising = False; IS.color_depth = '32'; r.filepath = f'{OUT}/{NOM}_z.exr'; bpy.ops.render.render(write_still=True); print('FINI')

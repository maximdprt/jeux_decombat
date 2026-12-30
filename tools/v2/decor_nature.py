"""Végétation, bus et bornes de la rue. Deux étapes : textures de rameaux rendues avec Cycles, puis modèles exportés en GLB.
python decor_nature.py rameaux SORTIE.webp | python decor_nature.py modeles SORTIE.glb PBR"""
import bpy, bmesh, sys, math, random, os, numpy as np, cv2
from mathutils import Vector, Matrix, Euler
MODE, OUT = sys.argv[1], sys.argv[2]
def raz(): bpy.ops.wm.read_factory_settings(use_empty=True)
def materiau(nom, c, ru=.6, me=0, em=0, trans=0):
    m = bpy.data.materials.get(nom)
    if m: return m
    m = bpy.data.materials.new(nom); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = ru; b.inputs['Metallic'].default_value = me
    if em: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = em
    if trans: b.inputs['Subsurface Weight'].default_value = trans
    return m
def maille(nom, V, F, mats=(), mi=None, uv=None, nor=None):
    me = bpy.data.meshes.new(nom); me.from_pydata([tuple(v) for v in V], [], F)
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index', mi)
    if uv is not None: l = me.uv_layers.new(); l.data.foreach_set('uv', np.array([uv[k] for f in F for k in range(0)] if False else uv, 'f4').ravel())
    if nor is not None: me.normals_split_custom_set_from_vertices([tuple(n) for n in nor])
    o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); return o
R = random.Random(5)
if MODE == 'rameaux':
    T = 512; os.makedirs('/tmp/decor/rendu', exist_ok=True)
    def petale(V, F, M, l, w, creux, n=5):
        b = len(V); N = 7
        for i in range(N + 1):
            t = i / N; ww = w * math.sin(min(1, t * 1.08) * math.pi * .86 + .12) * (1 if t < .97 else .6)
            for s in (-1, -.5, 0, .5, 1): V.append(M @ Vector((s * ww, t * l - (.10 * l if t > .97 and s == 0 else 0), creux * (t * t) + abs(s) * ww * .35)))
        for i in range(N):
            for k in range(4): F.append((b + i * 5 + k, b + i * 5 + k + 1, b + i * 5 + k + 6, b + i * 5 + k + 5))
    for q, genre in enumerate(('fleur', 'feuille', 'aiguille')):
        raz(); sc = bpy.context.scene; bois = materiau('b', (.09, .05, .035), .8)
        def tige(a, b, r): d = (b - a); bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=r, depth=d.length, location=(a + b) / 2, rotation=d.to_track_quat('Z', 'Y').to_euler()); bpy.context.object.data.materials.append(bois)
        if genre == 'fleur':
            P = [materiau(f'p{i}', c, .55, 0, 0, .25) for i, c in enumerate([(.90, .36, .50), (.93, .48, .60), (.80, .24, .40), (.96, .62, .70)])]; coeur = materiau('c', (.75, .25, .22), .6); eta = materiau('e', (.95, .8, .35), .6)
            for a in range(5): an = a * 1.25 + .4; tige(Vector((0, 0, -.2)), Vector((math.cos(an) * .75, math.sin(an) * .75, -.05)), .018)
            for i in range(210):
                r = .88 * math.sqrt(R.random()); a = R.random() * 6.283; c = Vector((r * math.cos(a) * (1 - .16 * R.random()), r * math.sin(a), R.uniform(-.15, .2) + .22 * (1 - r))); rot = Euler((R.gauss(0, .55), R.gauss(0, .55), R.random() * 6.28)).to_matrix().to_4x4(); s = R.uniform(.072, .102); V, F = [], []
                for k in range(5): petale(V, F, Matrix.Translation(c) @ rot @ Matrix.Rotation(k * 1.2566 + R.gauss(0, .05), 4, 'Z'), s, s * .46, s * R.uniform(.15, .5))
                o = maille('f', V, F, [R.choice(P)]); o.data.shade_smooth(); up = (rot @ Vector((0, 0, 1))); bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=5, radius=s * .12, location=c + up * .012); bpy.context.object.data.materials.append(coeur)
                for k in range(6): d = rot @ Vector((math.cos(k * 1.05) * s * .3, math.sin(k * 1.05) * s * .3, s * .28)); bpy.ops.mesh.primitive_uv_sphere_add(segments=5, ring_count=4, radius=s * .045, location=c + d); bpy.context.object.data.materials.append(eta)
        if genre == 'feuille':
            P = [materiau(f'p{i}', c, .42, 0, 0, .1) for i, c in enumerate([(.035, .115, .022), (.06, .17, .03), (.10, .21, .045), (.025, .08, .02)])]
            for a in range(6): an = a * 1.05; tige(Vector((0, 0, -.2)), Vector((math.cos(an) * .8, math.sin(an) * .8, 0)), .014)
            for i in range(230):
                r = .80 * math.sqrt(R.random()); a = R.random() * 6.283; V, F = [], []; M = Matrix.Translation((r * math.cos(a), r * math.sin(a), R.uniform(-.2, .2))) @ Euler((R.gauss(0, .45), R.gauss(0, .45), a - 1.57 + R.gauss(0, .7))).to_matrix().to_4x4(); l = R.uniform(.11, .19); petale(V, F, M, l, l * .30, -l * .18); o = maille('f', V, F, [R.choice(P)]); o.data.shade_smooth()
        if genre == 'aiguille': # rameau de sapin, tige vers le haut
            P = [materiau(f'p{i}', c, .5) for i, c in enumerate([(.022, .062, .024), (.035, .088, .030), (.055, .115, .038)])]; br = [(Vector((0, -.95, 0)), Vector((0, .95, 0)), .02)]
            for i in range(15): y = -.78 + i * .112; l = .80 * (1 - (i / 15) ** 1.3) + .08; [br.append((Vector((0, y, 0)), Vector((s * l * .93, y + l * .42, R.uniform(-.1, .05))), .010)) for s in (-1, 1)]
            V, F, mi = [], [], []
            for a, b, r in br:
                tige(a, b, r); d = (b - a); L = d.length; d.normalize(); n = int(L * 95)
                for i in range(n):
                    p = a + d * L * i / n; t = Vector((-d.y, d.x, 0)) * (1 if i % 2 else -1); g = (d * R.uniform(.5, .9) + t * R.uniform(.6, 1) + Vector((0, 0, R.gauss(0, .4)))).normalized() * R.uniform(.07, .115); w = g.cross(Vector((0, 0, 1))).normalized() * .0065; k = len(V); V += [p - w, p + w, p + g + w * .3, p + g - w * .3]; F.append((k, k + 1, k + 2, k + 3)); mi.append(R.randrange(3))
            maille('a', V, F, P, mi)
        for e, rot, si in ((2.2, (.5, .25, 0), 2), (1.1, (-.7, -.5, 0), 4)): l = bpy.data.lights.new('l', 'SUN'); l.energy = e; l.angle = .5; o = bpy.data.objects.new('l', l); o.rotation_euler = rot; sc.collection.objects.link(o)
        w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
        cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = 2; co = bpy.data.objects.new('c', cd); co.location = (0, 0, 5); sc.collection.objects.link(co); sc.camera = co; r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = 20; sc.cycles.use_denoising = False; r.resolution_x = r.resolution_y = T; r.film_transparent = True; sc.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.filepath = f'/tmp/decor/rendu/r{q}.png'; bpy.ops.render.render(write_still=True)
    L = []
    for q in range(3):
        a = cv2.imread(f'/tmp/decor/rendu/r{q}.png', -1).astype('f4'); al = a[..., 3:] / 255; c = a[..., :3]; plein = c.copy(); m = (al > .5).astype('f4')
        for _ in range(9): fl = cv2.GaussianBlur(plein * m, (0, 0), 3); fm = cv2.GaussianBlur(m, (0, 0), 3)[..., None]; f = fl / np.maximum(fm, 1e-4); plein = np.where(m > 0, plein, np.where(fm > .004, f, plein)); m = np.maximum(m, (fm > .004)[..., :1].astype('f4')) if m.ndim == 3 else m
        L.append(np.concatenate([plein, a[..., 3:]], -1))
    cv2.imwrite(OUT, np.clip(np.concatenate(L, 1), 0, 255).astype('u1'), [cv2.IMWRITE_WEBP_QUALITY, 86]); print('rameaux', os.path.getsize(OUT) // 1024); sys.exit()

raz(); B2 = lambda x, y, z: Vector((x, -z, y)) # jeu -> Blender
ECO = materiau('ecorce', (.085, .058, .045), .9)
class Tas:
    def __init__(s): s.V, s.F, s.N, s.U, s.M = [], [], [], [], []
    def tube(s, pts, rs, n=7):
        b = len(s.V); fr = None
        for i, (p, r) in enumerate(zip(pts, rs)):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(0, i - 1)]).normalized(); u = d.cross(Vector((.3, .2, 1)) if abs(d.z) < .9 else Vector((1, .2, 0))).normalized(); v = d.cross(u)
            for k in range(n): a = k / n * 6.283; q = u * math.cos(a) + v * math.sin(a); s.V.append(p + q * r * (1 + .12 * math.sin(a * 3 + i))); s.N.append(q)
        for i in range(len(pts) - 1):
            for k in range(n): f = (b + i * n + k, b + i * n + (k + 1) % n, b + (i + 1) * n + (k + 1) % n, b + (i + 1) * n + k); s.F.append(f); s.U += [(k / n, i * .5), ((k + 1) / n, i * .5), ((k + 1) / n, i * .5 + .5), (k / n, i * .5 + .5)]; s.M.append(0)
    def carte(s, c, u, v, n, cel, mi, plie=0):
        b = len(s.V); x0, x1 = cel / 3 + .004, (cel + 1) / 3 - .004
        for (a, e, t) in ((-1, -1, (x0, .005)), (1, -1, (x1, .005)), (1, 1, (x1, .995)), (-1, 1, (x0, .995))): s.V.append(c + u * a + v * e); s.N.append(n(c + u * a * .7 + v * e * .7) if callable(n) else n); s.U.append(t)
        s.F.append((b, b + 1, b + 2, b + 3)); s.M.append(mi)
    def objet(s, nom, mats): return maille(nom, s.V, s.F, mats, s.M, s.U, s.N)
FL, FE, AI = materiau('fleurs', (1, 1, 1), .7), materiau('feuillage', (1, 1, 1), .6), materiau('aiguilles', (1, 1, 1), .8)
def alea(r=R): 
    while True:
        v = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))
        if .01 < v.length < 1: return v.normalized()
def cerisier():
    t = Tas(); bouts = []; r = random.Random(12)
    def br(p, d, l, ra, k):
        pts, rs = [p], [ra]; n = 5 if k == 0 else 4
        for i in range(n): d = (d + alea(r) * (.20 if k == 0 else .32) + Vector((0, 0, .10 if k else .05))).normalized(); p = p + d * l / n; pts.append(p); rs.append(ra * (1 - .42 * (i + 1) / n))
        t.tube(pts, rs, 8 if k == 0 else 6 if k < 3 else 4)
        if k >= 2: bouts.extend(pts[2:])
        if k == 3: return
        m = 4 if k == 0 else 3; a0 = r.random() * 6
        for i in range(m):
            a = a0 + i * 6.283 / m + r.uniform(-.4, .4); lat = Vector((math.cos(a), math.sin(a), 0)); br(pts[-1] if i else pts[-1], (d * (.35 if k == 0 else .6) + lat * (.85 if k == 0 else .75) + Vector((0, 0, .32))).normalized(), l * r.uniform(.62, .82), rs[-1] * .74, k + 1)
    br(Vector((0, 0, -.05)), Vector((.08, .05, 1)), 1.15, .085, 0); c0 = Vector((0, 0, 2.15)); n = lambda p: ((p - c0) + Vector((0, 0, .45))).normalized()
    r.shuffle(bouts); 
    for p in (bouts + bouts)[:330]: s = r.uniform(.24, .37); u = alea(r); v = u.cross(alea(r)).normalized() * s; t.carte(p + alea(r) * .20, u * s, v, n, 0, 1)
    print('cerisier', len(t.F), max(v.length for v in t.V)); t.objet('cerisier', [ECO, FL])
def buisson():
    t = Tas(); r = random.Random(3); n = lambda p: (p + Vector((0, 0, .5))).normalized()
    for i in range(62): a = r.random() * 6.28; q = math.sqrt(r.random()); p = Vector((math.cos(a) * q * .85, math.sin(a) * q * .85, .05 + .34 * (1 - q * q) * r.uniform(.6, 1.1))); s = r.uniform(.20, .32); u = alea(r); v = u.cross(alea(r)).normalized() * s; t.carte(p, u * s, v, n, 0 if r.random() < .16 else 1, 0 if False else 1 if r.random() < 2 else 0)
    t.objet('buisson', [FL, FE]); 
def lierre():
    t = Tas(); r = random.Random(8); n = lambda p: Vector((0, -1, .35)).normalized()
    for k in range(13):
        x = r.uniform(-1.1, 1.1); L = r.uniform(.5, 2.0) * (1 - .35 * abs(x)); p = Vector((x, -.02, .12)); pts = [p]; 
        for i in range(int(L / .17)): 
            p = p + Vector((r.gauss(0, .035), -.004 if i else -.10, -.17)); pts.append(p); s = r.uniform(.12, .19) * (1 - .3 * i * .17 / L); a = r.random() * 6.28; u = Vector((math.cos(a), -.35 * r.random(), math.sin(a))) * s; v = Vector((-math.sin(a), -.35 * r.random(), math.cos(a))) * s; t.carte(p + Vector((r.gauss(0, .05), -.03, 0)), u, v, n, 1, 1)
        if len(pts) > 2: t.tube(pts, [.008] * len(pts), 3)
    for i in range(34): p = Vector((r.uniform(-1.25, 1.25), r.uniform(-.12, .30), r.uniform(.03, .16))); s = r.uniform(.17, .27); u = alea(r); t.carte(p, u * s, u.cross(alea(r)).normalized() * s, lambda p: Vector((0, -.4, 1)).normalized(), 1, 1)
    t.objet('lierre', [ECO, FE])
def sapin():
    t = Tas(); r = random.Random(4); H = 4.7; t.tube([Vector((0, 0, z)) for z in (-.3, 1.5, 3.2, H - .1)], [.13, .10, .06, .01], 6); n = lambda p: (Vector((p.x, p.y, 0)) * 1.0 + Vector((0, 0, .55))).normalized(); e = 13
    for k in range(e):
        q = k / (e - 1); z = .55 + q * (H - .95); L = 1.30 * (1 - q) ** .85 + .20; m = 7 if q < .5 else 5
        for i in range(m): a = i * 6.283 / m + k * .9 + r.uniform(-.2, .2); d = Vector((math.cos(a), math.sin(a), -.32 + .5 * q)).normalized(); l = L * r.uniform(.85, 1.12) / 2; cote = Vector((-math.sin(a), math.cos(a), 0)); c = Vector((0, 0, z)) + d * l; t.carte(c, cote * l * .82, d * l, n, 2, 1)
    for a in (0, 1.57): t.carte(Vector((0, 0, H - .38)), Vector((math.cos(a), math.sin(a), 0)) * .26, Vector((0, 0, .48)), n, 2, 1)
    print('sapin', len(t.F)); t.objet('sapin', [ECO, AI])

# ---- objets durs : boîtes et profils biseautés, fusionnés par matériau
def boite(nom, x0, y0, z0, x1, y1, z1, m, ch=.02, seg=2):
    v = [B2(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; me = bpy.data.meshes.new('b'); me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); return finir(me, m, ch, seg)
def finir(me, m, ch, seg):
    me.materials.append(m); o = bpy.data.objects.new('b', me); bpy.context.scene.collection.objects.link(o); b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces)
    if ch: bmesh.ops.bevel(b, geom=[e for e in b.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .5], offset=ch, segments=seg, affect='EDGES', profile=.5, clamp_overlap=True)
    b.to_mesh(me); b.free(); me.shade_smooth(); w = o.modifiers.new('n', 'WEIGHTED_NORMAL'); w.keep_sharp = True; return o
def cylindre(c, axe, r, h, m, n=24, ch=.01, r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r, radius2=r if r2 is None else r2, depth=h, location=B2(*c), rotation=(B2(*axe)).to_track_quat('Z', 'Y').to_euler()); o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.transform_apply(location=True, rotation=True); me = o.data; b = bmesh.new(); b.from_mesh(me); 
    if ch: bmesh.ops.bevel(b, geom=[e for e in b.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 1.0], offset=ch, segments=1, affect='EDGES')
    b.to_mesh(me); b.free(); me.shade_smooth(); w = o.modifiers.new('n', 'WEIGHTED_NORMAL'); return o
def fondre(nom, L):
    bpy.ops.object.select_all(action='DESELECT'); dg = bpy.context.evaluated_depsgraph_get()
    for o in L: me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); L[0].name = nom; print(nom, sum(len(p.vertices) - 2 for p in L[0].data.polygons)); return L[0]
def bus():
    OR, NO, VE, CA, AC, LO, LB, FR, IN = materiau('orange_bus', (.80, .20, .025), .28), materiau('metal_noir', (.018, .02, .024), .35, .3), materiau('verre_bus', (.012, .017, .022), .04, .0), materiau('caoutchouc', (.02, .02, .021), .85), materiau('acier_bus', (.55, .56, .58), .28, 1), materiau('lueur_ambre', (1, .55, .16), .4, 0, 1), materiau('lampe_blanche', (.75, .92, 1), .3, 0, 1), materiau('feu_rouge', (1, .05, .03), .4, 0, 1), materiau('siege', (.30, .10, .03), .8)
    L = []; l, w, h = 5.28, 1.285, 3.12; add = lambda *a, **k: L.append(boite('b', *a, **k)) # avant vers -z
    # caisse : flancs bas orange, bandeau vitré noir, toit arrondi ; ouïes de roues par morceaux
    ess = [(-3.15, .56), (2.85, .56)]; z = [-l + .10]; 
    for c, r in ess: z += [c - r, c + r]
    z.append(l)
    for i in range(0, len(z), 2): add(-w, .33, z[i], w, 1.32, z[i + 1], OR, ch=.05)
    for c, r in ess: add(-w, 1.02, c - r - .02, w, 1.32, c + r + .02, OR, ch=.04); add(-w + .3, .3, c - r, w - .3, 1.1, c + r, NO, ch=0); [L.append(cylindre((s * (w - .06), .52, c), (1, 0, 0), .62, .10, NO, 32, .02)) for s in (-1, 1)]
    add(-w + .035, 1.30, -l + .12, w - .035, 2.62, l - .05, VE, ch=.06); add(-w, 2.56, -l + .14, w, 2.92, l, OR, ch=.12, seg=4); add(-w + .25, 2.88, -3.9, w - .25, 3.12, -1.2, OR, ch=.09, seg=3); add(-w + .25, 2.88, .2, w - .25, 3.10, 3.6, NO, ch=.07, seg=3)
    for k in range(7): add(-w + .34, 3.09, .5 + k * .42, w - .34, 3.125, .72 + k * .42, AC, ch=.01, seg=1)
    # avant : pare-brise, calandre, phares en lame
    add(-w + .02, 1.05, -l - .02, w - .02, 2.70, -l + .30, VE, ch=.13, seg=4); add(-w, .30, -l, w, 1.08, -l + .30, OR, ch=.10, seg=3); add(-w + .16, .42, -l - .02, w - .16, .74, -l + .1, NO, ch=.04); add(-w, 2.60, -l + .0, w, 2.90, -l + .5, OR, ch=.10, seg=3); add(-.85, 2.40, -l - .035, .85, 2.62, -l + .05, NO, ch=.02)
    for k in range(9): add(-.74 + k * .165, 2.46, -l - .045, -.74 + k * .165 + .10, 2.56, -l, LO, ch=0)
    for s in (-1, 1): a, b = sorted((s * (w - .06), s * (w - .60))); add(a, .82, -l - .03, b, .98, -l + .1, NO, ch=.03); add(a + .03, .87, -l - .042, b - .03, .905, -l, LB, ch=0); add(a + .05, .93, -l - .042, b - .16, .955, -l, LB, ch=0); a, b = sorted((s * (w - .02), s * (w - .22))); add(a, .85, l - .02, b, 1.55, l + .025, FR, ch=.015); a, b = sorted((s * w, s * (w + .20))); add(a, 2.28, -l + .02, b, 2.34, -l + .08, NO, ch=.01); a, b = sorted((s * (w + .06), s * (w + .24))); add(a, 1.72, -l - .10, b, 2.34, -l + .06, NO, ch=.04)
    add(-w + .2, 1.45, l - .06, w - .2, 2.45, l + .012, VE, ch=.03); add(-.95, .55, l - .02, .95, 1.15, l + .02, NO, ch=.02); [add(-.9, .60 + k * .09, l + .01, .9, .64 + k * .09, l + .035, AC, ch=0) for k in range(6)]
    for s in (-1, 1):
        x = s * (w - .034); vit = [-4.5, -3.3, -2.05, -.8, .45, 1.7, 2.95, 4.2, 5.1]
        for q in vit: a, b = sorted((x, x + s * .014)); add(a, 1.34, q - .035, b, 2.56, q + .035, NO, ch=0)
        a, b = sorted((s * w, s * (w + .012))); add(a, 1.30, -l + .4, b, 1.36, l - .1, NO, ch=0); add(a, .62, -2.4, b, .655, 2.1, NO, ch=0); [add(a, .72, q, b, 1.18, q + .012, NO, ch=0) for q in (-2.2, -1.1, 0, 1.1, 2.1, 3.7, 4.6)]
        # portes du côté droit
        if s > 0: [(add(w - .005, .36, q, w + .016, 2.60, q + 1.24, NO, ch=.01), add(w + .0, .46, q + .06, w + .024, 2.50, q + .59, VE, ch=.01), add(w + .0, .46, q + .65, w + .024, 2.50, q + 1.18, VE, ch=.01)) for q in (-4.95, -.62)]
        # bandeaux de plafond visibles derrière les vitres
        a, b = sorted((s * (w - .032), s * (w - .022))); [add(a, 2.33, q + .16, b, 2.375, q + 1.05, LO, ch=0) for q in vit[:-1]]; [(add(a, 1.36, q + .22, b, 1.80, q + .50, IN, ch=.004, seg=1), add(a, 1.36, q + .66, b, 1.80, q + .94, IN, ch=.004, seg=1)) for q in vit[1:-1]]
        for c, r in ess: L.append(cylindre((s * (w - .17), .50, c), (1, 0, 0), .50, .30, CA, 36, .045)); L.append(cylindre((s * (w - .022), .50, c), (1, 0, 0), .31, .03, AC, 28, .01)); L.append(cylindre((s * (w - .008), .50, c), (1, 0, 0), .12, .05, NO, 16, .01)); [L.append(cylindre((s * (w - .002), .50 + .21 * math.sin(k * .785), c + .21 * math.cos(k * .785)), (1, 0, 0), .035, .02, NO, 8, 0)) for k in range(8)]
    fondre('bus', L)
def borne():
    AC, LO, NO = materiau('acier_borne', (.50, .50, .51), .25, 1), materiau('lueur_borne', (1, .55, .16), .4, 0, 1), materiau('metal_noir', (.018, .02, .024), .35, .3)
    fondre('borne', [cylindre((0, .40, 0), (0, 1, 0), .085, .80, AC, 24, .006), cylindre((0, .03, 0), (0, 1, 0), .13, .06, AC, 24, .012), cylindre((0, .835, 0), (0, 1, 0), .074, .07, LO, 24, 0), cylindre((0, .905, 0), (0, 1, 0), .088, .07, AC, 24, .015), cylindre((0, .70, 0), (0, 1, 0), .0875, .02, NO, 24, 0)])
def caisse():
    TO, AC, NO = materiau('tole_peinte', (.36, .34, .31), .55, .3), materiau('acier_borne', (.50, .50, .51), .25, 1), materiau('metal_noir', (.018, .02, .024), .35, .3); L = [boite('b', -.485, .015, -.485, .485, .985, .485, TO, .015, 1)]
    for a in (-1, 1):
        for b in (-1, 1): L.append(boite('b', *sorted0(a, .5, .42), 0, *()) if False else boite('b', min(a * .5, a * .425), 0, min(b * .5, b * .425), max(a * .5, a * .425), 1, max(b * .5, b * .425), NO, .012, 1))
        for y in (0, .925): L.append(boite('b', -.45, y, min(a * .5, a * .44), .45, y + .075, max(a * .5, a * .44), NO, .01, 1)); L.append(boite('b', min(a * .5, a * .44), y, -.45, max(a * .5, a * .44), y + .075, .45, NO, .01, 1))
        for k in range(5): L.append(boite('b', -.40, .15 + k * .145, min(a * .494, a * .47), .40, .20 + k * .145, max(a * .494, a * .47), TO, .012, 1)); L.append(boite('b', min(a * .494, a * .47), .15 + k * .145, -.40, max(a * .494, a * .47), .20 + k * .145, .40, TO, .012, 1))
        L.append(boite('b', -.09, .55, min(a * .503, a * .47), .09, .62, max(a * .503, a * .47), AC, .01, 1))
    fondre('caisse', L)
cerisier(); buisson(); lierre(); sapin(); bus(); borne(); caisse()
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, export_apply=False, export_materials='EXPORT', export_image_format='NONE', export_texcoords=True, export_normals=True, export_attributes=False, export_animations=False); print(os.path.getsize(OUT) // 1024, 'Ko')

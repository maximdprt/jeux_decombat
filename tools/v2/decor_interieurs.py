"""Huit pièces vues de face pour les fausses vitrines (4 boutiques, 4 étages). python decor_interieurs.py SORTIE.webp PBR
La caméra est à une profondeur de pièce devant l'ouverture : le mur du fond occupe la moitié de l'image."""
import bpy, sys, math, random, numpy as np, os, cv2
OUT, PBR = sys.argv[1], sys.argv[2]; CW, CH = 512, 384
def piece(i, bureau):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; r = random.Random(i * 7 + 3); W, H, D = (3.4, 2.4, 3.6) if bureau else (4.2, 2.7, 4.2); M = {}
    def mat(c, ru=.6, me=0, em=0, tex=None):
        k = (tuple(c), ru, me, em, tex)
        if k in M: return M[k]
        m = bpy.data.materials.new('m'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = ru; b.inputs['Metallic'].default_value = me
        if em: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = em
        if tex: t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{PBR}/{tex}_c.webp', check_existing=True); t.projection = 'BOX'; g = m.node_tree.nodes.new('ShaderNodeTexCoord'); s = m.node_tree.nodes.new('ShaderNodeVectorMath'); s.operation = 'SCALE'; s.inputs['Scale'].default_value = .5; m.node_tree.links.new(g.outputs['Object'], s.inputs[0]); m.node_tree.links.new(s.outputs[0], t.inputs[0]); m.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
        M[k] = m; return m
    def box(x0, y0, z0, x1, y1, z1, m): # x largeur centrée, y profondeur (0 = vitre), z hauteur
        v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; me = bpy.data.meshes.new('b'); me.from_pydata(v, [], f); me.materials.append(m); o = bpy.data.objects.new('b', me); sc.collection.objects.link(o); return o
    def cyl(x, y, z, R, h, m, r2=None): bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=R, radius2=R if r2 is None else r2, depth=h, location=(x, y, z + h / 2)); o = bpy.context.object; o.data.materials.append(m); return o
    w = W / 2; mur = mat((.42, .36, .30), .8, tex=[None, 'Concrete034', 'Bricks097', None, None, None, None, None][i]) ; bois = mat((.35, .2, .1), .5, tex='Wood094'); noir = mat((.03, .03, .035), .4); blanc = mat((.75, .72, .66), .6)
    box(-w, 0, -.05, w, D, 0, mat((.3, .25, .2), .35, tex='Wood095' if i % 2 else 'Concrete034')); box(-w, 0, H, w, D, H + .05, mat((.25, .24, .23), .9)); box(-w - .05, 0, 0, -w, D, H, mur); box(w, 0, 0, w + .05, D, H, mur); box(-w, D, 0, w, D + .05, H, mur)
    ch, fr = (1, .72, .42), (.75, .9, 1); pal = [(.75, .12, .08), (.9, .55, .1), (.1, .35, .5), (.85, .8, .7), (.12, .4, .25), (.6, .15, .35), (.2, .2, .25), (.95, .75, .2)]
    def etagere(x0, x1, y, prof, n, h0=.1, obj='b'):
        for k in range(n + 1): z = h0 + k * (H * .78 - h0) / n; box(x0, y - prof, z, x1, y, z + .03, bois); 
        for k in range(n):
            z = h0 + k * (H * .78 - h0) / n + .03; hm = (H * .78 - h0) / n - .08; x = x0 + .04
            while x < x1 - .12:
                l = r.uniform(.05, .16) if obj == 'b' else r.uniform(.02, .05); hh = hm * r.uniform(.5, .95); c = r.choice(pal)
                if r.random() < .9: (cyl(x + l / 2, y - prof / 2, z, l * .42, hh, mat(c, .35)) if obj == 'b' and r.random() < .45 else box(x, y - prof * .85, z, x + l, y - .04, z + hh, mat(c, .5)))
                x += l + .012
        box(x0 - .03, y - prof, 0, x0, y, H * .8, noir); box(x1, y - prof, 0, x1 + .03, y, H * .8, noir)
        for k in range(n): z = h0 + (k + 1) * (H * .78 - h0) / n - .012; box(x0, y - prof + .01, z, x1, y - prof + .03, z + .01, mat(ch, 1, 0, 6))
    def lampe(x, y, z, c=ch, e=30): cyl(x, y, z, .16, .13, noir, .05); cyl(x, y, z - .005, .10, .012, mat(c, 1, 0, e)); box(x - .005, y - .005, z + .13, x + .005, y + .005, H, noir)
    def table(x, y): cyl(x, y, .70, .36, .03, bois); cyl(x, y, 0, .03, .7, noir); cyl(x + .1, y, .73, .035, .09, blanc); [(cyl(x + s * .55, y + .1, .42, .17, .03, bois), cyl(x + s * .55, y + .1, 0, .025, .42, noir), box(x + s * .72 - .015, y - .05, .45, x + s * .72 + .015, y + .25, .85, bois)) for s in (-1, 1)]
    def plante(x, y, e=1): cyl(x, y, 0, .15 * e, .3 * e, mat((.5, .45, .4)), .18 * e); [cyl(x, y, .28 * e, .02, .7 * e * r.uniform(.6, 1.1), mat((.06, .2 + r.random() * .1, .05), .5), .07).__setattr__('rotation_euler', (r.uniform(-.7, .7), r.uniform(-.7, .7), 0)) for _ in range(16)]
    if i == 0: # café
        box(-1.6, 2.9, 0, 1.6, 3.4, 1.05, bois); box(-1.65, 2.85, 1.05, 1.65, 3.45, 1.1, noir); etagere(-1.5, 1.5, D, .28, 3, 1.3); box(.8, 3.0, 1.1, 1.3, 3.3, 1.55, mat((.5, .5, .52), .25, 1)); table(-1.2, 1.3); table(1.1, 1.5); [lampe(x, 1.5, 1.75) for x in (-1.2, 0, 1.2)]; [lampe(x, 3.1, 1.9) for x in (-.9, 0, .9)]; plante(-1.8, .7, 1.3)
    if i == 1: # supérette
        etagere(-2, -.1, D, .4, 5); etagere(.1, 2, D, .4, 5); [box(-1.3 + s, 1.4, 0, -.7 + s, 2.9, .1, noir) for s in (0, 1.9)]
        for s in (0, 1.9):
            for k in range(3):
                z = .1 + k * .42; box(-1.3 + s, 1.4, z + .36, -.7 + s, 2.9, z + .39, blanc)
                for q in range(9): l = 1.45 + q * .16; box(-1.28 + s, l, z + .01, -.72 + s, l + .13, z + r.uniform(.2, .33), mat(r.choice(pal), .4))
        [box(-1.7, y, H - .06, 1.7, y + .1, H - .03, mat((1, .9, .75), 1, 0, 9)) for y in (.9, 2.1, 3.3)]
    if i == 2: # vêtements
        for y, s in ((1.5, -1), (2.7, -1), (1.7, 1), (2.9, 1)):
            box(s * 1.75 - .02, y - .5, 1.5, s * 1.75 + .02, y + .5, 1.53, noir); [box(s * 1.75 - .2, y - .45 + k * .09, .75 + r.random() * .15, s * 1.75 + .2, y - .42 + k * .09, 1.46, mat(r.choice([(.08, .08, .1), (.5, .45, .38), (.3, .08, .06), (.15, .2, .3), (.65, .6, .55)]), .9)) for k in range(11)]
        box(-.7, 1.7, 0, .7, 2.6, .8, bois); [box(-.6 + k * .33, 1.8, .8, -.34 + k * .33, 2.3, .8 + r.uniform(.05, .2), mat(r.choice(pal), .9)) for k in range(4)]; box(-.9, D - .03, .4, .9, D, 2.1, mat((.8, .85, .9), .03, 1)); [lampe(x, 2.1, 2.2) for x in (-1.4, -.5, .5, 1.4)]; box(-1, D - .04, 2.2, 1, D, 2.25, mat(ch, 1, 0, 14))
    if i == 3: # fleuriste, livres
        etagere(-2, .2, D, .3, 5, .1, 'l'); [plante(x, y, e) for x, y, e in ((-1.7, .8, 1.2), (1.6, 1.0, 1.5), (1.2, 2.0, 1.1), (1.8, 2.8, 1.7), (.8, 3.2, 1.3))]; box(-1.2, 1.5, 0, .4, 2.2, .75, bois); [cyl(-1 + k * .3, 1.85, .75, .07, .2, mat(r.choice(pal), .3)) for k in range(5)]; [cyl(-1 + k * .3, 1.85, .95, .02, .3, mat(r.choice([(.9, .3, .5), (.9, .8, .3), (.8, .2, .2)]), .5), .12) for k in range(5)]; [lampe(x, 1.8, 1.9) for x in (-1, 0)]; lampe(1.4, 2.4, 2.0)
    if i in (4, 5): # bureaux
        for y in (1.2, 2.4): box(-1.3, y, .7, 1.3, y + .65, .74, bois); [(box(x - .27, y + .4, .85, x + .27, y + .43, 1.2, noir), box(x - .25, y + .395, .87, x + .25, y + .4, 1.18, mat(r.choice([(.3, .7, 1), (1, .8, .5), (.4, 1, .9)]), 1, 0, 1.6)), box(x - .22, y - .35, .45, x + .22, y - .3, 1.05, noir)) for x in (-.8, .1, .9)]
        etagere(-1.6, 1.6 if i == 4 else 0, D, .3, 4, .1, 'l'); [box(-1.4, y, H - .05, 1.4, y + .12, H - .02, mat((1, .85, .65) if i == 4 else fr, 1, 0, 9)) for y in (.8, 2, 3.1)]
    if i == 6: # salon
        box(-1.1, 1.8, .1, .9, 2.6, .42, mat((.45, .2, .1), .9)); box(-1.1, 2.5, .4, .9, 2.75, .85, mat((.45, .2, .1), .9)); box(-1.0, D - .03, 1.1, .3, D, 2.0, mat((.2, .35, .4), .8)); cyl(1.3, 2.4, 0, .02, 1.5, noir); cyl(1.3, 2.4, 1.45, .22, .28, mat((1, .75, .45), 1, 0, 7), .14); plante(-1.4, 3, 1.4); box(-.6, 1.0, .3, .4, 1.5, .34, bois); lampe(0, 1.4, 1.9, ch, 12)
    if i == 7: # rideaux tirés
        for k in range(34): x = -w + k * W / 34; box(x, .25 + (k % 2) * .05, 0, x + W / 34 * 1.1, .30 + (k % 2) * .05, H, mat((.75, .58, .4), .95)) if not 12 < k < 18 else None
        lampe(.2, 1.8, 1.8, ch, 60); etagere(-1.2, 1.2, D, .3, 4, .1, 'l')
    for k, y in enumerate((1.2, 2.9)): l = bpy.data.lights.new('l', 'AREA'); l.energy = (75 if not bureau else 42) * (1.7 if i == 7 else 1); l.size = 2.4; l.color = (1, .8, .58) if i != 5 else (.8, .92, 1); o = bpy.data.objects.new('l', l); o.location = (0, y, H - .08); sc.collection.objects.link(o)
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); o.location = (0, -D, H / 2); o.rotation_euler = (math.pi / 2, 0, 0); c.sensor_fit = 'HORIZONTAL'; c.angle = 2 * math.atan(W / 2 / D); c.clip_start = .1; sc.collection.objects.link(o); sc.camera = o
    R = sc.render; R.engine = 'CYCLES'; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; R.resolution_x = CW; R.resolution_y = round(CW * H / W); sc.view_settings.view_transform = 'Standard'; R.filepath = f'/tmp/decor/rendu/p{i}.png'; bpy.ops.render.render(write_still=True)
S = [int(k) for k in sys.argv[3].split(',')] if len(sys.argv) > 3 else range(8)
for i in S: piece(i, i > 3)
A = np.zeros((CH * 2, CW * 4, 3), 'u1')
for i in range(8): A[i // 4 * CH:i // 4 * CH + CH, i % 4 * CW:i % 4 * CW + CW] = cv2.resize(cv2.imread(f'/tmp/decor/rendu/p{i}.png'), (CW, CH), interpolation=cv2.INTER_AREA)
cv2.imwrite(OUT, A, [cv2.IMWRITE_WEBP_QUALITY, 84]); print('interieurs', os.path.getsize(OUT) // 1024)

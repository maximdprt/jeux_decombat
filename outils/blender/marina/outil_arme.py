# Fusil REYN : modèle original, profils chanfreinés, d'après les planches 01 et 06. x droite, y haut, -z canon, mètres
import bpy,bmesh,math,numpy as np,sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
def lin(h):v=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple(c/12.92 if c<=.04045 else((c+.055)/1.055)**2.4 for c in v)
C=dict(ac=lin('#D3DCEA'),ab=lin('#FFFFFF'),cy=lin('#22C9D6'),vi=lin('#8B5CF6'),iv=lin('#EADCC8'),gr=lin('#2B3040'),g2=lin('#3A4054'),co=lin('#2340D0'),or_=lin('#FF720A'),no=lin('#141822'),mt=lin('#4A5268'))
RO=dict(ac=.30,ab=.24,cy=.4,vi=.4,iv=.46,gr=.52,g2=.50,co=.42,or_=.45,no=.7,mt=.35)
MT={}
def mat(c,clair=False):
    n=c+('_a' if clair else '')
    if n in MT:return MT[n]
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];k=C[c];k=tuple(min(1,x*(1.10 if c=='iv' else 1.55)+(.0 if c=='iv' else .018)) for x in k) if clair else k;b.inputs['Base Color'].default_value=(*k,1);b.inputs['Roughness'].default_value=RO[c]*(.85 if clair else 1);MT[n]=m;return m
OB=[]
def objet(bm,c,gr,ch,fin=None):
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if ch:bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.calc_face_angle(0)>.35],offset=ch,segments=1,profile=.5,affect='EDGES',clamp_overlap=True,material=1)
    if fin:fin(bm)
    me=bpy.data.meshes.new(gr);bm.to_mesh(me);bm.free();me.materials.append(mat(c));me.materials.append(mat(c,True));me.materials.append(mat('or_'));me.materials.append(mat('no'));o=bpy.data.objects.new(gr,me);o['g']=gr;S.collection.objects.link(o);OB.append(o);return o
def prof(pts,hw,c,ch=.0016,gr='corps',x0=0,forme=None,fin=None):
    bm=bmesh.new();a=[bm.verts.new((x0-hw,y,z)) for z,y in pts];b=[bm.verts.new((x0+hw,y,z)) for z,y in pts];n=len(pts);bm.faces.new(a);bm.faces.new(b[::-1])
    for i in range(n):bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    if forme:forme(bm)
    return objet(bm,c,gr,ch,fin)
def face(pts,z0,z1,c,ch=.001,gr='corps',trou=None,inc=0):
    """profil dans le plan x,y, extrudé en z ; trou : contour intérieur de même longueur"""
    bm=bmesh.new();n=len(pts);L=[]
    for z in(z0,z1):
        L.append([bm.verts.new((x,y,z+inc*(y-.06))) for x,y in pts])
        if trou:L.append([bm.verts.new((x,y,z+inc*(y-.06))) for x,y in trou])
    if trou:
        a,ai,b,bi=L
        for i in range(n):
            j=(i+1)%n;bm.faces.new((a[i],a[j],ai[j],ai[i]));bm.faces.new((b[i],bi[i],bi[j],b[j]));bm.faces.new((a[i],b[i],b[j],a[j]));bm.faces.new((ai[i],ai[j],bi[j],bi[i]))
    else:
        a,b=L;bm.faces.new(a);bm.faces.new(b[::-1])
        for i in range(n):bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    return objet(bm,c,gr,ch)
def cyl(p,ax,r,l,c,ch=.0008,gr='corps',n=16,r2=None):
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r2 or r,depth=l);M=Vector((0,0,1)).rotation_difference(Vector(ax)).to_matrix().to_4x4();M.translation=p;bmesh.ops.transform(bm,matrix=M,verts=bm.verts);return objet(bm,c,gr,ch)
def creuse(o,cut):
    m=o.modifiers.new('b','BOOLEAN');m.operation='DIFFERENCE';m.object=cut;m.solver='EXACT';dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=me
    while len(me.materials)<4:me.materials.append(mat('no'))
    OB.remove(cut);bpy.data.objects.remove(cut)
def cale(z0,z1,y0,y1,hw,c,ch=.001,gr='corps',x0=0):return prof([(z0,y0),(z1,y0),(z1,y1),(z0,y1)],hw,c,ch,gr,x0)

def vide():
    global OB,MT
    bpy.ops.wm.read_factory_settings(use_empty=True);OB=[];MT={};globals()['S']=bpy.context.scene
def rayer(bandes,inc,ymin=-9,ymax=9,x=0):
    """peint les deux barres orange net dans une pièce déjà chanfreinée"""
    def f(bm):
        for z0,l in bandes:
            for z in(z0,z0+l):bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=Vector((0,0,z)),plane_no=Vector((0,inc,1)).normalized())
        for y in(ymin,ymax):
            if abs(y)<5:bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=Vector((0,y,0)),plane_no=Vector((0,1,0)))
        for q in bm.faces:
            c=q.calc_center_median();z=c.z+c.y*inc
            if any(p<z<p+l for p,l in bandes) and ymin<c.y<ymax and abs(q.normal.x)>.2:q.material_index=2
    return f
def penche(yh,kh,yb=None,kb=0):
    def f(bm):
        for y in(yh,yb):
            if y is not None:bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=Vector((0,y,0)),plane_no=Vector((0,1,0)))
        for v in bm.verts:y=v.co.y;v.co.x*=1-max(0,y-yh)*kh-(max(0,yb-y)*kb if yb is not None else 0)
    return f
def finir(nom,NG,N=1024,lisse=()):
    # ---------- assemblage par groupe, textures cuites
    res={}
    PAR={g:[o for o in OB if o['g']==g] for g in NG}
    for g in NG:
        L=PAR[g];bpy.ops.object.select_all(action='DESELECT')
        for o in L:o.select_set(True)
        bpy.context.view_layer.objects.active=L[0];bpy.ops.object.join();o=bpy.context.view_layer.objects.active;o.name=g;res[g]=o
    im=bpy.data.images.new('i',N,N,float_buffer=True);bpy.ops.object.select_all(action='DESELECT')
    for o in res.values():
        o.select_set(True)
        while o.data.uv_layers:o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name='UVMap')
    bpy.context.view_layer.objects.active=res[NG[0]];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=.9,island_margin=.001,area_weight=0);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(rotate=True,margin=.0022,margin_method='FRACTION');bpy.ops.object.mode_set(mode='OBJECT')
    print('triangles',{g:sum(len(p.vertices)-2 for p in o.data.polygons) for g,o in res.items()})
    for m in {m for o in res.values() for m in o.data.materials}:n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=im;m.node_tree.nodes.active=n
    S.render.engine='CYCLES';S.cycles.use_denoising=False;w=bpy.data.worlds.new('w');S.world=w;w.light_settings.distance=.03;lire=lambda:np.array(im.pixels[:],np.float32).reshape(N,N,4)[::-1,:,:3].copy()
    b=S.render.bake;b.margin=8;S.cycles.samples=1;bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'},use_clear=True);col=lire();bpy.ops.object.bake(type='ROUGHNESS',use_clear=True);rou=lire()[...,0];S.cycles.samples=24;bpy.ops.object.bake(type='AO',use_clear=True);ao=lire()[...,0];bpy.ops.object.bake(type='NORMAL',use_clear=True) if 0 else None
    import cv2
    ao=cv2.bilateralFilter(ao,7,.2,3);rng=np.random.default_rng(2);r=lambda s:cv2.resize(rng.normal(size=(N//s,N//s)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)
    q=(.42+.58*ao**1.1)*(1+.022*r(128)+.014*r(40));omb=np.stack([q*.93+.02,q*.96+.01,q*1.0+.0],-1);c=np.clip(col*omb,0,1);c=np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-7)**(1/2.4)-.055)
    cv2.imwrite('/tmp/w/'+nom+'_c.png',(c[...,::-1]*255).round().astype(np.uint8));rr=np.clip(rou*(1+.05*r(24)),0,1);cv2.imwrite('/tmp/w/'+nom+'_r.png',cv2.merge([np.zeros((N,N),np.uint8),(rr*255).astype(np.uint8),(ao*255).clip(0,255).astype(np.uint8)]))
    # données pour la pose des mains et l'export
    L=[]
    for g,o in res.items():
        me=o.data;me.calc_loop_triangles();P=np.array([v.co for v in me.vertices]);vi=np.array([l.vertex_index for l in me.loops]);nn=np.array([c.vector for c in me.corner_normals]);uv=np.array([u.uv for u in me.uv_layers[0].data]);f=np.array([t.loops[:] for t in me.loop_triangles]);p=P[vi];k=np.round(np.hstack([p*2e4,nn*50,uv*8e3])).astype(np.int64);_,a,b=np.unique(k,axis=0,return_index=True,return_inverse=True);L.append((g,p[a],nn[a],uv[a],b.reshape(-1)[f]))
    np.savez('/tmp/w/'+nom+'.npz',noms=[l[0] for l in L],mats=[nom]*len(L),**{f'{k}{i}':l[j+1] for i,l in enumerate(L) for j,k in enumerate(('p','nn','uv','f'))})
    bpy.ops.wm.save_as_mainfile(filepath='/tmp/w/'+nom+'.blend')

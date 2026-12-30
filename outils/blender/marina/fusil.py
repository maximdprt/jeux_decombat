# Fusil REYN : modèle original, profils chanfreinés, d'après les planches 01 et 06. x droite, y haut, -z canon, mètres
import bpy,bmesh,math,numpy as np,sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
def lin(h):v=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple(c/12.92 if c<=.04045 else((c+.055)/1.055)**2.4 for c in v)
C=dict(iv=lin('#EADCC8'),gr=lin('#2B3040'),g2=lin('#3A4054'),co=lin('#2340D0'),or_=lin('#FF720A'),no=lin('#141822'),mt=lin('#4A5268'))
RO=dict(iv=.46,gr=.52,g2=.50,co=.42,or_=.45,no=.7,mt=.35)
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
HW=.0272
def facette(bm):                                                    # le flanc se penche vers l'intérieur en haut et en bas
    for v,c in((Vector((0,.022,0)),Vector((0,1,0))),(Vector((0,-.010,0)),Vector((0,1,0)))):bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=v,plane_no=c)
    for v in bm.verts:
        y=v.co.y;k=1-max(0,y-.022)*13-max(0,-.010-y)*7;v.co.x*=k
def rayures(bm):                                                    # les deux barres orange, découpées net dans la coque
    inc=-.62;B=[]
    for z0,l in((-.066,.0185),(-.0375,.0185)):
        for z in(z0,z0+l):
            n=Vector((0,inc,1)).normalized();bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=Vector((0,0,z)),plane_no=n)
        B.append((z0,z0+l))
    bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=Vector((0,-.017,0)),plane_no=Vector((0,1,0)))
    for f in bm.faces:
        c=f.calc_center_median();z=c.z+c.y*inc
        if any(a<z<b for a,b in B) and c.y>-.017 and abs(f.normal.x)>.2:f.material_index=2
coque=prof([(-.408,.0315),(-.305,.0315),(-.292,.037),(-.172,.037),(-.158,.043),(.040,.043),(.068,.026),(.100,.019),(.128,.006),(.128,-.024),(.110,-.031),(.105,-.047),(.082,-.054),(.046,-.036),(.004,-.033),(-.030,-.024),(-.105,-.013),(-.112,-.020),(-.150,-.020),(-.158,-.012),(-.232,-.012),(-.247,-.001),(-.252,.013),(-.398,.013)],HW,'iv',.0024,forme=facette,fin=rayures)
creuse(coque,prof([(-.236,.006),(-.222,.0),(-.186,.0),(-.180,.004),(-.180,.020),(-.186,.024),(-.236,.024)],.05,'no',0))
creuse(coque,prof([(-.380,.0185),(-.330,.0185),(-.326,.0255),(-.380,.0255)],.05,'no',0))
creuse(coque,cyl((0,-.014,.096),(1,0,0),.0082,.1,'no',0,n=20))
cyl((0,-.014,.096),(1,0,0),.0066,HW*2-.006,'gr',.0010,n=20)
prof([(-.228,.003),(-.188,.003),(-.188,.021),(-.228,.021)],.0225,'g2',.001)
for z in(-.220,-.210,-.200):cale(z,z+.004,.004,.020,.0232,'no',.0004)
# corps graphite
prof([(-.462,.030),(-.462,-.004),(-.452,-.012),(-.30,-.012),(-.10,-.008),(.12,-.008),(.13,.0),(.13,.030),(.09,.046),(-.45,.046)],.0205,'gr',.0018)
prof([(-.455,.012),(-.455,-.028),(-.440,-.040),(-.268,-.040),(-.250,-.030),(-.236,-.008),(-.236,.012)],.0238,'gr',.0034)
for i in range(5):prof([(-.438+i*.034,-.030),(-.420+i*.034,-.030),(-.424+i*.034,-.006),(-.442+i*.034,-.006)],.0248,'g2',.0008)
prof([(-.236,.002),(-.236,-.050),(-.226,-.062),(-.108,-.062),(-.098,-.050),(-.060,-.046),(.055,-.046),(.070,-.034),(.080,.002)],.0195,'gr',.0022)
prof([(-.226,-.038),(-.226,-.058),(-.112,-.058),(-.112,-.038)],.0222,'g2',.0012)
prof([(-.100,-.022),(-.092,-.018),(-.078,-.018),(-.074,-.026),(-.080,-.050),(-.096,-.050)],.0245,'g2',.0015);cyl((0,-.029,-.087),(1,0,0),.0036,.052,'no',.0006)
prof([(-.050,-.024),(-.030,-.020),(-.026,-.034),(-.046,-.040)],.0225,'g2',.0012);cyl((0,-.030,-.012),(1,0,0),.0042,.043,'mt',.0007)
# rail
prof([(-.452,.044),(.030,.044),(.026,.051),(-.448,.051)],.0115,'gr',.0008)
for i in range(22):
    z=-.444+i*.0205
    if -.152<z<-.050:continue
    prof([(z,.050),(z+.0125,.050),(z+.0105,.0565),(z+.002,.0565)],.0128,'g2',.0009)
# bosse arrière et crosse
prof([(.012,.040),(.030,.0585),(.074,.0600),(.122,.034),(.134,.022),(.134,.004),(.02,.004)],.0192,'gr',.0030)
prof([(.0372,.0588),(.0600,.0597),(.0600,.0618),(.0372,.0608)],.0092,'or_',.0008)
prof([(.0800,.0572),(.1040,.0442),(.1048,.0458),(.0808,.0588)],.0100,'no',.0004);prof([(.0835,.0562),(.0915,.0518),(.0925,.0536),(.0845,.0580)],.0082,'or_',.0004)
prof([(.120,.026),(.150,.030),(.262,.026),(.270,.014),(.270,-.088),(.258,-.098),(.236,-.094),(.205,-.050),(.150,-.040),(.118,-.036)],.0225,'g2',.0045)
prof([(.262,.024),(.282,.018),(.282,-.092),(.262,-.098)],.0205,'no',.003)
prof([(.165,.012),(.235,.010),(.240,-.018),(.222,-.040),(.165,-.028)],.0238,'gr',.0016)
# poignée, pontet, détente
prof([(-.022,-.040),(.034,-.040),(.040,-.062),(.064,-.132),(.058,-.142),(.018,-.142),(.010,-.134),(-.006,-.076),(-.018,-.058)],.0158,'gr',.0050)
for i in range(4):prof([(.004+i*.0052,-.078-i*.015),(.036+i*.0052,-.078-i*.015),(.0375+i*.0052,-.083-i*.015),(.0055+i*.0052,-.083-i*.015)],.0166,'no',.0004)
g=prof([(-.100,-.044),(-.100,-.080),(-.088,-.090),(-.024,-.090),(-.006,-.076),(-.010,-.044)],.0068,'gr',.0014);creuse(g,prof([(-.093,-.040),(-.093,-.077),(-.085,-.084),(-.028,-.084),(-.016,-.074),(-.018,-.040)],.05,'no',0))
prof([(-.048,-.044),(-.040,-.044),(-.040,-.058),(-.046,-.074),(-.051,-.073),(-.0475,-.058)],.0036,'or_',.0008)
# chargeur cobalt
prof([(-.216,-.030),(-.122,-.030),(-.124,-.110),(-.136,-.196),(-.228,-.182),(-.219,-.110)],.0128,'co',.0030,'chargeur')
prof([(-.206,-.066),(-.176,-.066),(-.178,-.110),(-.186,-.176),(-.215,-.172),(-.208,-.110)],.0142,'co',.0014,'chargeur');prof([(-.168,-.066),(-.134,-.066),(-.136,-.110),(-.146,-.182),(-.178,-.177),(-.170,-.110)],.0142,'co',.0014,'chargeur')
prof([(-.232,-.176),(-.134,-.191),(-.136,-.205),(-.233,-.190)],.0152,'co',.0024,'chargeur')
# canon
cyl((0,.012,-.478),(0,0,1),.0092,.05,'mt',.0008);cyl((0,.012,-.512),(0,0,1),.0150,.050,'gr',.0030,n=14);cyl((0,.012,-.483),(0,0,1),.0128,.010,'g2',.0014);cyl((0,.012,-.5375),(0,0,1),.0082,.0022,'no',0,n=14)
for a in(-1,1):cale(-.522,-.506,.008,.016,.0008,'no',0,x0=a*.0148)
# guidon rabattu, sous la ligne de mire
prof([(-.444,.050),(-.418,.050),(-.421,.060),(-.440,.060)],.0098,'gr',.0012)
for a in(-1,1):prof([(-.436,.058),(-.425,.058),(-.427,.0665),(-.434,.0665)],.0020,'gr',.0006,x0=a*.0066)
# viseur holographique
prof([(-.150,.046),(-.052,.046),(-.052,.0545),(-.060,.0605),(-.142,.0605),(-.150,.055)],.0208,'gr',.0022,'viseur');prof([(-.088,.045),(-.048,.045),(-.045,.053),(-.056,.0635),(-.084,.0635)],.0178,'g2',.0020,'viseur')
prof([(-.0530,.0555),(-.0485,.0510),(-.0470,.0524),(-.0515,.0570)],.0078,'or_',.0004,'viseur')
def oct(a,y0,y1,k):return[(-a+k,y0),(a-k,y0),(a,y0+k),(a,y1-k*1.4),(a-k*1.4,y1),(-a+k*1.4,y1),(-a,y1-k*1.4),(-a,y0+k)]
face(oct(.0272,.0545,.1000,.0060),-.138,-.110,'gr',.0016,'viseur',oct(.0212,.0600,.0945,.0048),-.10)
face(oct(.0214,.0598,.0947,.0050),-.1135,-.1085,'or_',.0005,'viseur',oct(.0194,.0617,.0928,.0044),-.10)
for a in(-1,1):prof([(-.140,.052),(-.070,.052),(-.106,.086),(-.112,.094),(-.140,.094)],.0016,'gr',.0010,'viseur',a*.0262);cyl((a*.0215,.0525,-.100),(1,0,0),.0044,.006,'g2',.0008,'viseur')
# ---------- assemblage par groupe, textures cuites
res={}
PAR={g:[o for o in OB if o['g']==g] for g in('corps','chargeur','viseur')}
for g in('corps','chargeur','viseur'):
    L=PAR[g];bpy.ops.object.select_all(action='DESELECT')
    for o in L:o.select_set(True)
    bpy.context.view_layer.objects.active=L[0];bpy.ops.object.join();o=bpy.context.view_layer.objects.active;o.name=g;res[g]=o
N=2048;im=bpy.data.images.new('i',N,N,float_buffer=True);bpy.ops.object.select_all(action='DESELECT')
for o in res.values():
    o.select_set(True)
    while o.data.uv_layers:o.data.uv_layers.remove(o.data.uv_layers[0])
    o.data.uv_layers.new(name='UVMap')
bpy.context.view_layer.objects.active=res['corps'];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=.9,island_margin=.001,area_weight=0);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(rotate=True,margin=.0022,margin_method='FRACTION');bpy.ops.object.mode_set(mode='OBJECT')
print('triangles',{g:sum(len(p.vertices)-2 for p in o.data.polygons) for g,o in res.items()})
for m in {m for o in res.values() for m in o.data.materials}:n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=im;m.node_tree.nodes.active=n
S.render.engine='CYCLES';S.cycles.use_denoising=False;w=bpy.data.worlds.new('w');S.world=w;w.light_settings.distance=.035;lire=lambda:np.array(im.pixels[:],np.float32).reshape(N,N,4)[::-1,:,:3].copy()
b=S.render.bake;b.margin=8;S.cycles.samples=1;bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'},use_clear=True);col=lire();bpy.ops.object.bake(type='ROUGHNESS',use_clear=True);rou=lire()[...,0];S.cycles.samples=24;bpy.ops.object.bake(type='AO',use_clear=True);ao=lire()[...,0];bpy.ops.object.bake(type='NORMAL',use_clear=True) if 0 else None
import cv2
ao=cv2.bilateralFilter(ao,7,.2,3);rng=np.random.default_rng(2);r=lambda s:cv2.resize(rng.normal(size=(N//s,N//s)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)
q=(.42+.58*ao**1.1)*(1+.022*r(128)+.014*r(40));omb=np.stack([q*.93+.02,q*.96+.01,q*1.0+.0],-1);c=np.clip(col*omb,0,1);c=np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-7)**(1/2.4)-.055)
cv2.imwrite('/tmp/w/reyn_c.png',(c[...,::-1]*255).round().astype(np.uint8));rr=np.clip(rou*(1+.05*r(24)),0,1);cv2.imwrite('/tmp/w/reyn_r.png',cv2.merge([np.zeros((N,N),np.uint8),(rr*255).astype(np.uint8),(ao*255).clip(0,255).astype(np.uint8)]))
# données pour la pose des mains et l'export
L=[]
for g,o in res.items():
    me=o.data;me.calc_loop_triangles();P=np.array([v.co for v in me.vertices]);vi=np.array([l.vertex_index for l in me.loops]);nn=np.array([c.vector for c in me.corner_normals]);uv=np.array([u.uv for u in me.uv_layers[0].data]);f=np.array([t.loops[:] for t in me.loop_triangles]);p=P[vi];k=np.round(np.hstack([p*2e4,nn*50,uv*8e3])).astype(np.int64);_,a,b=np.unique(k,axis=0,return_index=True,return_inverse=True);L.append((g,p[a],nn[a],uv[a],b.reshape(-1)[f]))
np.savez('/tmp/w/reyn.npz',noms=[l[0] for l in L],mats=['reyn']*len(L),**{f'{k}{i}':l[j+1] for i,l in enumerate(L) for j,k in enumerate(('p','nn','uv','f'))})
bpy.ops.wm.save_as_mainfile(filepath='/tmp/w/reyn.blend')

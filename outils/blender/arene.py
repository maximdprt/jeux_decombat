import bpy,json,math,bmesh,sys
from mathutils import Vector,Matrix
U=.0254; bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
T='/tmp/ar/'; ORA=(.86,.24,.035)
MATS={}
def mat(n,tex=None,col=None,rough=.8):
    if n in MATS: return MATS[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough
    if tex:
        t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(T+tex+'_c.png',check_existing=True); u=m.node_tree.nodes.new('ShaderNodeUVMap');u.uv_map='UVMap'; m.node_tree.links.new(u.outputs[0],t.inputs[0]); m.node_tree.links.new(t.outputs[0],b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value=(*col,1)
    MATS[n]=m; return m
ECH={'sol':2.4,'mur':3.0,'beton':3.6,'conteneur':2.3,'conteneur2':2.3,'metal':2.0,'orange':2.2,'acier':1,'lampe':1}
MATD=dict(sol=('sol','sol'),mur=('mur','mur'),mur2=('mur','mur'),beton=('beton','beton'),rampe=('beton','beton'),muret=('beton','beton'),caisse=('conteneur2','conteneur2'),conteneur=('conteneur','conteneur'),conteneur2=('conteneur2','conteneur2'),metal=('metal','metal'))
def getmat(n):
    if n=='orange': return mat('orange',col=ORA,rough=.62)
    if n=='acier': return mat('acier',col=(.42,.44,.46),rough=.38)
    if n=='lampe': return mat('lampe',col=(1,.95,.85))
    return mat(n,n)
objs=[];DEC=[]
def pose(verts,faces,m,bevel=.02,yaw=0,ech=None,jeter=None):
    """verts en repère du jeu, mètres ; yaw : pour projeter les textures dans l'axe du bloc"""
    me=bpy.data.meshes.new(m); me.from_pydata([(x,-z,y) for x,y,z in verts],[],faces); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if bevel: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bevel,segments=2,profile=.6,affect='EDGES',clamp_overlap=True)
    if jeter: bmesh.ops.delete(bm,geom=[f for f in bm.faces if jeter(f)],context='FACES')
    uv=bm.loops.layers.uv.new('UVMap'); s=ech or ECH[m]; R=Matrix.Rotation(-yaw,3,'Z')
    for f in bm.faces:
        n=R@f.normal; f.smooth=False
        for l in f.loops:
            p=R@l.vert.co
            if abs(n.z)>.6: c=(p.x,p.y)
            elif abs(n.x)>abs(n.y): c=(p.y*(1 if n.x>0 else -1),p.z)
            else: c=(-p.x*(1 if n.y>0 else -1),p.z)
            l[uv].uv=(c[0]/s,c[1]/s)
    bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(m,me); S.collection.objects.link(o); me.materials.append(getmat(m)); (DEC if m=='orange' and not bevel else objs).append(o); return o
BF=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
def boite(x,y,z,w,h,d,m,yaw=0,bevel=.02,jeter=None,ech=None):
    c,s=math.cos(yaw),math.sin(yaw); P=[]
    for yy in (y,y+h):
        for lx,lz in ((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)): P.append((x+lx*c+lz*s,yy,z-lx*s+lz*c))
    return pose(P,BF,m,bevel,yaw,ech,jeter)
sousol=lambda f:f.normal.z<-.9 and max(v.co.z for v in f.verts)<.02
def tube(pts,r,m='acier',n=8):
    cu=bpy.data.curves.new('t','CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=1;cu.use_fill_caps=True;sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
    for p,q in zip(sp.points,pts):p.co=(q[0],-q[2],q[1],1)
    o=bpy.data.objects.new('t',cu);S.collection.objects.link(o);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o);bpy.data.objects.remove(o)
    for p in me.polygons:p.use_smooth=True
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    me.uv_layers.new(name='UVMap'); me.materials.clear();me.materials.append(getmat(m));o=bpy.data.objects.new('tube',me);S.collection.objects.link(o);objs.append(o)
for q in json.load(open('/tmp/arene.json')):
    k,s=q['k'],q['s']
    if k=='ciel': continue
    if s[0]=='box':
        _,x,y,z,w,h,d,yaw=s; x,y,z,w,h,d=[v*U for v in (x,y,z,w,h,d)]
        if k=='sol': boite(x,y,z,w,h,d,'sol',0,0,lambda f:f.normal.z<.5); continue
        if k=='orange': boite(x,y,z,w,h,d,'beton',yaw,.02,sousol); m='beton'
        else: m=MATD[k][0]; boite(x,y,z,w,h,d,m,yaw,.03 if k in('beton','muret') else .015,sousol)
        cs,sn=math.cos(yaw),math.sin(yaw); at=lambda lx,lz:(x+lx*cs+lz*sn,z-lx*sn+lz*cs)
        if k in('muret','orange'):                                     # bouts orange, comme sur la planche
            lg=w>=d
            for e in(-1,1):
                t=.24; cx,cz=at(e*(w/2-t/2) if lg else 0,0 if lg else e*(d/2-t/2)); boite(cx,y-.0,cz,(t if lg else w)+.012,h+.006,(d if lg else t)+.012,'orange',yaw,.02,sousol)
        if k=='mur2':                                                  # bande orange à hauteur d'épaule, et chapeau
            for hh,ep in((1.25,.16),(h-.14,.146)): boite(x,y+hh,z,w+.012,ep,d+.012,'orange',yaw,0,lambda f:abs(f.normal.z)>.9 and f.calc_center_median().z<h-.05)
        if k=='caisse':
            for a in(-1,1):
                for b in(-1,1): cx,cz=at(a*(w/2-.03),b*(d/2-.03)); boite(cx,y,cz,.075,h+.006,.075,'metal',yaw,.008,sousol)
            for yy in(y,y+h-.07):
                for a in(-1,1):
                    cx,cz=at(0,a*(d/2-.03));boite(cx,yy,cz,w-.08,.072,.072,'metal',yaw,.006); cx,cz=at(a*(w/2-.03),0);boite(cx,yy,cz,.072,.072,d-.08,'metal',yaw,.006)
        if k.startswith('conteneur'):
            for a in(-1,1):
                for b in(-1,1): cx,cz=at(a*(w/2-.06),b*(d/2-.06)); boite(cx,y,cz,.15,h+.008,.15,'metal',yaw,.012,sousol)
            for yy in(y,y+h-.13):
                for a in(-1,1):
                    cx,cz=at(0,a*(d/2-.05));boite(cx,yy,cz,w-.2,.135,.13,'metal',yaw,.012); cx,cz=at(a*(w/2-.05),0);boite(cx,yy,cz,.13,.135,d-.2,'metal',yaw,.012)
    else:
        _,x,y,z1,z2,w,h=s; x,y,z1,z2,w,h=[v*U for v in (x,y,z1,z2,w,h)]; l,r=x-w/2,x+w/2
        pose([(l,y,z1),(r,y,z1),(r,y,z2),(l,y,z2),(l,y+h,z1),(r,y+h,z1)],[(0,1,2,3),(0,4,5,1),(4,3,2,5),(0,3,4),(1,5,2)],'beton',0,0,None,sousol)
        L=math.hypot(z2-z1,h); a=math.atan2(h,abs(z2-z1)); sg=1 if z2>z1 else -1
        for e in(-1,1):                                                # liserés orange sur la pente
            xx=x+e*(w/2-.07); e0=.004; P=[(xx-.06,y+h+e0,z1),(xx+.06,y+h+e0,z1),(xx+.06,y+e0,z2),(xx-.06,y+e0,z2)]; pose(P,[(0,1,2,3)],'orange',0)
        for i in range(3):                                             # chevrons
            t=.22+.26*i; zc=z1+(z2-z1)*t; yc=y+h*(1-t)+.005; g=.45; dz=(z2-z1)/L; dy=-h/L; f=lambda u,v:(x+u,yc+dy*v,zc+dz*v)
            for e in(-1,1): pose([f(0,g*.5),f(0,g*.5+.2),f(e*.6,-g*.35+.2),f(e*.6,-g*.35)],[(0,1,2,3)],'orange',0)
B=box=boite; W,D=1900*U/2-.0,1500*U/2
xi,zi,hm=912*U,712*U,300*U
for sx in(-1,1):
    boite(sx*(xi-.004),1.25,0,.012,.18,2*zi,'orange',0,0,lambda f,sx=sx:f.normal.x*sx>-.5); boite(0,1.25,sx*(zi-.004),2*xi,.18,.012,'orange',0,0,lambda f,sx=sx:f.normal.y*sx<.5)
    for i in range(3):                                                 # grandes diagonales orange
        for zz in(-6.5,6.5):
            c=zz+i*.95; X=sx*(xi-.006); pose([(X,2.6,c),(X,2.6,c+.5),(X,5.2,c+1.7),(X,5.2,c+1.2)],[(0,1,2,3)],'orange',0)
    # poteaux et tubes en haut du mur
    for z in [i*2.2 for i in range(-8,9)]: tube([(sx*(xi+.2),hm,z),(sx*(xi+.2),hm+2,z)],.035)
    for x in [i*2.2 for i in range(-10,11)]: tube([(x,hm,sx*(zi+.2)),(x,hm+2,sx*(zi+.2))],.035)
    for y in(hm+.05,hm+2): tube([(sx*(xi+.2),y,-zi),(sx*(xi+.2),y,zi)],.03); tube([(-xi,y,sx*(zi+.2)),(xi,y,sx*(zi+.2))],.03)
# marquages au sol
def trait(x,z,w,d,yaw=0): boite(x,-.0,z,w,.004,d,'orange',yaw,0,lambda f:f.normal.z<.5)
for s in(-1,1):
    trait(0,s*12.2,18,.09); trait(s*8.9,0,.09,24); trait(s*13.0,s*-9.5,9,.09); trait(s*20.3,s*15.7,3,.09); trait(s*18.9,s*14.2,.09,3)
# lampes sous la passerelle et sur les murs
for s in(-1,1):
    for x in(-10.4,-6.4,-2.6): boite(s*x,118*U-.05,s*655*U,.9,.05,.18,'lampe',0,0)
    for z in(-10,0,10): boite(s*(xi-.07),4.6,z,.14,.14,1.1,'lampe',0,.01)
    for x in(-15,-5,5,15): boite(x,4.6,s*(zi-.07),1.1,.14,.14,'lampe',0,.01)
# lumière : ciel couvert réel et soleil doux
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;nt=w.node_tree;e=nt.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load('/tmp/lib/ph/hdri/kloofendal_overcast_1k.hdr');nt.links.new(e.outputs[0],nt.nodes['Background'].inputs[0]);nt.nodes['Background'].inputs[1].default_value=1.0
l=bpy.data.lights.new('s','SUN');l.energy=2.6;l.angle=.06;l.color=(1,.86,.68);so=bpy.data.objects.new('s',l);d=Vector((.55,-.42,.72));so.rotation_euler=d.to_track_quat('Z','Y').to_euler();S.collection.objects.link(so)
lm=getmat('lampe').node_tree.nodes['Principled BSDF'];lm.inputs['Emission Color'].default_value=(1,.80,.55,1);lm.inputs['Emission Strength'].default_value=9
for L,n in((DEC,'marques'),(objs,'arene')):
    bpy.ops.object.select_all(action='DESELECT')
    for o in L:o.select_set(True)
    bpy.context.view_layer.objects.active=L[0];bpy.ops.object.join();A=bpy.context.view_layer.objects.active;A.name=n
print('triangles',sum(len(p.vertices)-2 for p in A.data.polygons),'objets',len(objs))
bpy.ops.wm.save_as_mainfile(filepath='/tmp/arene.blend')
S.render.engine='CYCLES';S.cycles.samples=24;S.cycles.use_denoising=True;S.render.resolution_x=960;S.render.resolution_y=540;S.view_settings.view_transform='AgX'
if len(sys.argv)>1:
    for i,(p,c) in enumerate([((21,3.2,15.5),(0,1.2,0)),((-20,1.6,6),(4,1.6,-6)),((0,16,24),(0,0,2))]):
        cam=bpy.data.cameras.new('c');cam.angle=1.5;co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);P=Vector((p[0],-p[2],p[1]));C=Vector((c[0],-c[2],c[1]));co.location=P;co.rotation_euler=(P-C).to_track_quat('Z','Y').to_euler();S.camera=co;S.render.filepath=f'/tmp/arv{i}.png';bpy.ops.render.render(write_still=True)

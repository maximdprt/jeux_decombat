"""Blender : accessoires de décor et objets des pouvoirs, un seul fichier. python3 4_decor.py SORTIE.glb"""
import bpy,bmesh,math,random,sys
from mathutils import Vector,Matrix,noise
bpy.ops.wm.read_factory_settings(use_empty=True); R=random.Random(7); M={}
def mat(n,c,r=.7,m=0,e=0,a=1):
    if n in M:return M[n]
    k=bpy.data.materials.new(n);k.use_nodes=True;b=k.node_tree.nodes['Principled BSDF']; c=[((v/255)/12.92 if v/255<=.04045 else ((v/255+.055)/1.055)**2.4) for v in((c>>16)&255,(c>>8)&255,c&255)]+[1]
    b.inputs['Base Color'].default_value=c;b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
    if e:b.inputs['Emission Color'].default_value=c;b.inputs['Emission Strength'].default_value=e
    if a<1:b.inputs['Alpha'].default_value=a;k.surface_render_method='BLENDED'
    M[n]=k;return k
col=bpy.context.collection
def obj(bm,mt,smooth=False):
    me=bpy.data.meshes.new('m');bm.to_mesh(me);bm.free();me.materials.append(mt);o=bpy.data.objects.new('p',me);col.objects.link(o)
    for p in me.polygons:p.use_smooth=smooth
    return o
def T(loc=(0,0,0),rot=(0,0,0),sc=(1,1,1)): 
    from mathutils import Euler
    return Matrix.LocRotScale(Vector(loc),Euler(rot),Vector(sc))
def box(loc,size,mt,bev=.02,rot=(0,0,0),taper=None):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);
    if taper:
        for v in bm.verts:
            if v.co.z>0:v.co.x*=taper[0];v.co.y*=taper[1]
    bmesh.ops.scale(bm,vec=size,verts=bm.verts)
    if bev:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bev,min(size)*.4),segments=2,affect='EDGES',profile=.7)
    bmesh.ops.transform(bm,matrix=T(loc,rot),verts=bm.verts);return obj(bm,mt)
def cyl(loc,r,h,mt,rot=(0,0,0),r2=None,n=20,smooth=True):
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=h);bmesh.ops.transform(bm,matrix=T(loc,rot),verts=bm.verts);o=obj(bm,mt,smooth)
    for p in o.data.polygons:
        if len(p.vertices)>4:p.use_smooth=False
    return o
def ico(loc,r,mt,sub=2,sc=(1,1,1),ns=0,f=2,smooth=True,rot=(0,0,0)):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r)
    if ns:
        o=Vector((R.random()*50,)*3)
        for v in bm.verts:v.co*=1+ns*noise.noise(v.co*f/r+o)
    bmesh.ops.transform(bm,matrix=T(loc,rot,sc),verts=bm.verts);return obj(bm,mt,smooth)
def tor(loc,R1,r,mt,rot=(0,0,0),a=36,b=8):
    bm=bmesh.new();vs=[[bm.verts.new(((R1+r*math.cos(j/b*6.2832))*math.cos(i/a*6.2832),(R1+r*math.cos(j/b*6.2832))*math.sin(i/a*6.2832),r*math.sin(j/b*6.2832))) for j in range(b)] for i in range(a)]
    for i in range(a):
        for j in range(b):bm.faces.new((vs[i][j],vs[(i+1)%a][j],vs[(i+1)%a][(j+1)%b],vs[i][(j+1)%b]))
    bmesh.ops.transform(bm,matrix=T(loc,rot),verts=bm.verts);return obj(bm,mt,True)
def poly(pts,h,mt,loc=(0,0,0),rot=(0,0,0),bev=.0):
    bm=bmesh.new();f=bm.faces.new([bm.verts.new((x,y,0)) for x,y in pts]);r=bmesh.ops.extrude_face_region(bm,geom=[f]);bmesh.ops.translate(bm,vec=(0,0,h),verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if bev:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=1,affect='EDGES')
    bmesh.ops.transform(bm,matrix=T(loc,rot),verts=bm.verts);return obj(bm,mt)
def tube(pts,rs,mt,n=7):
    bm=bmesh.new();rg=[]
    for i,p in enumerate(pts):
        p=Vector(p);d=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(i-1,0)])).normalized();q=d.to_track_quat('Z','Y');rg.append([bm.verts.new(p+q@Vector((math.cos(j/n*6.283)*rs[i],math.sin(j/n*6.283)*rs[i],0))) for j in range(n)])
    for a,b in zip(rg,rg[1:]):
        for j in range(n):bm.faces.new((a[j],a[(j+1)%n],b[(j+1)%n],b[j]))
    return obj(bm,mt,True)
def done(name):
    os_=[o for o in col.objects if o.name.startswith('p') and not o.get('ok')]
    bpy.ops.object.select_all(action='DESELECT')
    for o in os_:o.select_set(True)
    bpy.context.view_layer.objects.active=os_[0];
    if len(os_)>1:bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active;o.name=name;o.data.name=name;o['ok']=1;return o
beton=mat('beton',0x8d8f92,.85);betonc=mat('beton_clair',0xc4c3bd,.85);sombre=mat('metal_sombre',0x2b2f35,.45,.6);acier=mat('acier',0x9aa3aa,.35,.8);orange=mat('orange',0xe8701a,.45);verre=mat('verre',0x16242e,.08,.4)
glo=mat('lueur_orange',0xffa24a,.5,0,4);glc=mat('lueur_cyan',0x3fe6e8,.5,0,4);blanc=mat('blanc_lampe',0xeef6ff,.4,0,3);noir=mat('caoutchouc',0x14161a,.9)
rose=mat('fleurs_rose',0xf49ac0,.85);rosef=mat('fleurs_fonce',0xd96a9b,.85);rosec=mat('fleurs_clair',0xffcfe0,.85);ecorce=mat('ecorce',0x4a342b,.9);vert=mat('feuillage',0x3f6b34,.9);vertc=mat('feuillage_clair',0x6d9a45,.9)
def cartes(pts,mts,name_uv=True):
    # cartes de feuillage : quads orientes au hasard, decoupes par une texture dans le jeu
    for mi,mt in enumerate(mts):
        V=[];F=[];U=[]
        for i,(c,s) in enumerate(pts):
            if i%len(mts)!=mi:continue
            q=Vector((R.uniform(-1,1),R.uniform(-1,1),R.uniform(.1,1))).normalized().to_track_quat('Z','Y')@__import__('mathutils').Quaternion((0,0,1),R.random()*6.28);b=len(V)
            for x,y in((-1,-1),(1,-1),(1,1),(-1,1)):V.append(Vector(c)+q@Vector((x*s,y*s,0)));U.append(((x+1)/2,(y+1)/2))
            F.append((b,b+1,b+2,b+3))
        me=bpy.data.meshes.new('m');me.from_pydata(V,[],F);uv=me.uv_layers.new(name='UVMap')
        for lp in me.loops:uv.data[lp.index].uv=U[lp.vertex_index]
        me.materials.append(mt);o=bpy.data.objects.new('p',me);col.objects.link(o)
cf=[mat('carte_fleur_a',0xf7a6c8,.9),mat('carte_fleur_b',0xffd3e3,.9),mat('carte_fleur_c',0xe07aa6,.9)];cl=[mat('carte_feuille_a',0x4f8038,.9),mat('carte_feuille_b',0x7aa84c,.9)]
# --- cerisier
def branch(p,d,l,r,dep):
    pts=[Vector(p)];rs=[r]
    for i in range(4):d=(d+Vector((R.uniform(-.25,.25),R.uniform(-.25,.25),R.uniform(-.05,.2)))).normalized();pts.append(pts[-1]+d*l/4);rs.append(r*(1-.13*(i+1)))
    tube(pts,rs,ecorce,6 if dep else 9)
    if dep>=2:tips.append(pts[-1]);return
    for k in range(3 if dep else 4):
        a=k/(3 if dep else 4)*6.28+R.random();branch(pts[-1 if k else -2],(d*.55+Vector((math.cos(a),math.sin(a),.35))).normalized(),l*.62,rs[-1]*.75,dep+1)
tips=[];branch((0,0,0),Vector((.12,.05,1)),1.9,.16,0)
q=[]
for i,t in enumerate(tips):
    for k in range(58):
        d=Vector((R.gauss(0,.33),R.gauss(0,.33),R.gauss(.12,.2)));q.append((t+d,R.uniform(.15,.29)))
cartes(q,cf)
done('cerisier')
# --- bus (long sur Y)
W_,L_=2.5,10.5
box((0,0,1.75),(W_,L_,2.55),orange,.28);box((0,0,2.0),(W_+.03,L_-1.0,1.15),verre,.05);box((0,-L_/2+.02,1.95),(W_-.35,.2,1.5),verre,.1);box((0,L_/2-.02,2.1),(W_-.5,.2,1.0),verre,.1)
box((0,0,.42),(W_-.04,L_-.1,.34),sombre,.06);box((0,.4,3.12),(1.7,6,.28),sombre,.1);box((0,-L_/2-.03,2.87),(1.5,.1,.24),glo,.02)
for x in(-.85,.85):box((x,-L_/2-.03,.92),(.55,.08,.14),blanc,.03,(0,0,.0));box((x,L_/2+.02,1.1),(.3,.06,.3),mat('feu_rouge',0xff2a1a,.4,0,3),.03)
for y in(-3.4,3.1):
    for x in(-W_/2+.12,W_/2-.12):cyl((x,y,.5),.5,.32,noir,(0,math.pi/2,0),n=24);cyl((x*1.06,y,.5),.27,.3,acier,(0,math.pi/2,0),n=12)
for y in(-3.9,-1.6,.8,2.9):box((0,y,2.0),(W_+.05,.09,1.2),orange,.01)
done('bus')
# --- kiosque
box((0,0,1.4),(4.2,3.0,2.8),beton,.06);box((0,0,2.95),(4.9,3.7,.34),mat('beton_fonce',0x5d6066,.8),.1);box((0,-1.52,1.75),(3.3,.08,1.5),acier,.01)
for i in range(11):box((0,-1.57,1.06+i*.135),(3.25,.03,.06),sombre,.01)
box((0,-1.75,.98),(3.9,.55,.12),betonc,.03);box((0,-1.55,.52),(3.2,.04,.5),glo,.02);box((0,-1.7,2.76),(3.6,.1,.05),glo,.01);done('kiosque')
# --- petits objets
cyl((0,0,.5),.11,1.0,acier);cyl((0,0,.86),.115,.1,glo);cyl((0,0,1.02),.12,.05,sombre);done('borne')
box((0,0,.55),(1.5,1.1,1.1),sombre,.05)
for x in(-.36,.36):cyl((x,-.56,.56),.31,.06,noir,(math.pi/2,0,0));tor((x,-.6,.56),.31,.02,acier,(math.pi/2,0,0),24,6);[box((x,-.6,.56),(.56,.02,.05),acier,.0,(0,a*.785,0)) for a in range(4)]
done('clim')
gris=mat('caisse',0x4a4e4c,.6,.3);box((0,0,.5),(1,1,1),gris,.05)
for x in(-.46,.46):
    for y in(-.46,.46):box((x,y,.5),(.12,.12,1.03),sombre,.03)
for z in(.08,.92):box((0,0,z),(1.03,1.03,.09),sombre,.02)
for a in range(4):box((.505*math.cos(a*1.5708),.505*math.sin(a*1.5708),.5),(.03,.32,.2),orange,.01,(0,0,a*1.5708))
done('caisse')
for i in range(5):
    r=1.25-i*.24;cyl((0,0,1.1+i*.75),r,1.15,(vert,mat('sapin',0x2c4f33,.9))[i%2],r2=.05,n=9,smooth=False)
cyl((0,0,.4),.13,.9,ecorce);done('sapin')
cartes([((R.uniform(-1,1),R.uniform(-.02,.28),.1-R.random()**1.7*2.1),R.uniform(.09,.17)) for _ in range(190)],cl)
done('lierre')
cartes([((R.gauss(0,.35),R.gauss(0,.2),R.uniform(.02,.4)),R.uniform(.09,.16)) for _ in range(110)],cl+cl+[cf[0]])
done('buisson')
# --- soins : fleur, pierre
def petal(l,w,mt,a,z=0,tilt=.35,h=.012):
    pts=[(0,0),(w*.55,l*.35),(w*.6,l*.7),(w*.28,l*.98),(0,l*.86),(-w*.28,l*.98),(-w*.6,l*.7),(-w*.55,l*.35)];return poly(pts,h,mt,(0,0,z),(tilt,0,a))
fr=mat('petale_soin',0xff86bd,.5,0,.9);coeur=mat('coeur_soin',0xfff0a8,.5,0,2)
for i in range(5):petal(.24,.2,fr,i*1.2566,.05)
ico((0,0,.07),.045,coeur,2);[cyl((.07*math.cos(i),.07*math.sin(i),.1),.004,.07,coeur,(0,0,0),n=5) for i in range(6)];done('fleur')
pier=mat('pierre_bouclier',0x2f7dff,.15,.1,1.1);pierc=mat('pierre_claire',0x9fd6ff,.15,.1,1.4)
for i in range(6):
    a=i*1.047+R.random()*.4;r=.13*(i>0);h=R.uniform(.2,.42);cyl((r*math.cos(a),r*math.sin(a),h/2-.04),.065,h,(pier,pierc)[i%2],(R.uniform(-.4,.4),R.uniform(-.4,.4),0),.012,5,False)
for i in range(5):ico((.2*math.cos(i*1.25),.2*math.sin(i*1.25),.0),.07,beton,1,(1,1,.6),.5,2,False)
done('pierre')
# --- faucon (ailes separees)
ivo=mat('plume_ivoire',0xe9d9b6,.5,.1);br=mat('plume_or',0xc89a3c,.35,.6,.25);bru=mat('plume_brune',0x8a6536,.6)
ico((0,0,0),.05,ivo,2,(.85,2.2,.8));ico((0,-.13,.02),.034,ivo,2,(1,1.15,1));cyl((0,-.175,.012),.012,.035,br,(1.75,0,0),.001,6);[ico((x,-.145,.032),.006,glo,1) for x in(-.022,.022)]
for i in range(5):poly([(-.012,0),(.012,0),(.02,.16),(0,.2),(-.02,.16)],.005,(ivo,br)[i%2],(0,.08,0),(0,0,(i-2)*.16))
done('faucon_corps')
for i in range(9):
    l=.13+.09*math.sin((i+2)/10*3.1);poly([(-.013,0),(.013,0),(.017,l*.8),(0,l),(-.017,l*.8)],.004,(ivo,bru,br)[i%3],(.02+i*.022,-.03-.004*i,0),(0,0,-.12-i*.13))
box((.1,-.035,.002),(.2,.03,.014),br,.004);done('faucon_aile')
# --- plume-dague, carpe
poly([(-.018,0),(0,-.03),(.018,0),(.026,.13),(0,.24),(-.026,.13)],.008,mat('dague',0xffd772,.25,.6,1.2),(0,0,0),(0,0,0),.002);cyl((0,-.05,.004),.006,.06,br,(1.5708,0,0),n=6);done('plume')
cr=mat('carpe_rouge',0xff3a3a,.3,0,1.4);cb=mat('carpe_blanche',0xffe3dc,.3,0,.9)
pts=[(0,-.5+i*.1,.05*math.sin(i*.8)) for i in range(11)];rs=[.03,.1,.15,.165,.16,.145,.12,.09,.065,.045,.03];tube(pts,rs,cr,12)
for i in range(7):ico((R.uniform(-.09,.09),-.35+i*.09,.12+.05*math.sin((i+1.5)*.8)),.06,cb,1,(1,1.3,.35))
for s in(-1,1):poly([(0,0),(.2*s,.12),(.26*s,.3),(.08*s,.16)],.008,cb,(.1*s,-.2,.0),(.3,0,0));poly([(0,0),(.17*s,.22),(.1*s,.42),(.02*s,.2)],.008,cr,(0,.48,.05),(.2,.3*s,0));tube([(.05*s,-.52,0),(.11*s,-.6,-.03),(.13*s,-.7,.02)],[.008,.006,.002],cb,5)
poly([(0,0),(.05,.05),(.02,.3),(0,.32)],.01,cb,(0,-.2,.2),(0,-1.57,0));done('carpe')
# --- cristaux
em=mat('emeraude',0x2fe39a,.08,.1,.9,.86);emc=mat('emeraude_claire',0xb8ffdf,.08,.1,1.6)
bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=1,radius=.1);bmesh.ops.scale(bm,vec=(.75,.75,1.5),verts=bm.verts);obj(bm,em);ico((0,0,0),.05,emc,1,(.7,.7,1.6),smooth=False);done('gemme')
def shard(x,y,h,r,mt,rx=0,ry=0):
    cyl((x,y,h*.36),r*.7,h*.72,mt,(rx,ry,0),r,6,False);o=cyl((x+math.sin(ry)*h*.5,y-math.sin(rx)*h*.5,h*.86),r,h*.28,mt,(rx,ry,0),.004,6,False)
shard(0,0,1.8,.3,em);shard(0,0,1.6,.13,emc)
for i in range(5):a=i*1.257;shard(.3*math.cos(a),.3*math.sin(a),R.uniform(.5,.95),.12,em,-.25*math.sin(a),.25*math.cos(a))
cyl((0,0,.05),.55,.1,betonc,n=8,smooth=False);tor((0,0,.11),.5,.02,emc,a=8);done('cristal')
# --- piege, triangle, miroir
gl=mat('glace',0x8fd4ff,.06,.05,.5,.8);glb=mat('glace_vive',0xdff4ff,.08,0,1.2)
for i in range(26):cyl((R.uniform(-.64,.64),R.uniform(-.64,.64),.1),R.uniform(.03,.07),R.uniform(.12,.34),(gl,glb)[i%3==0],(R.uniform(-.35,.35),R.uniform(-.35,.35),0),.003,5,False)
box((0,0,.012),(1.41,1.41,.03),gl,.01);done('piege')
poly([(-.13,-.08),(.13,-.08),(0,.15)],.03,mat('argent',0xcfd8e4,.2,.9),(0,0,-.015),(0,0,0),.008);poly([(-.09,-.058),(.09,-.058),(0,.105)],.05,mat('saphir',0x2f6bff,.08,.2,1.6),(0,0,-.025));done('triangle')
arg=M['argent']
for x in(-.7,.7):box((x,0,.95),(.05,.07,1.85),arg,.015)
for z in(.06,1.86):box((0,0,z),(1.45,.07,.06),arg,.015)
cyl((0,0,.03),.4,.06,arg,n=6,smooth=False);[cyl((x,0,1.95),.04,.22,gl,r2=.004,n=5,smooth=False) for x in(-.5,-.2,.2,.5)];done('miroir_cadre')
# --- barricade : bloc unite 1 x .5 x 1 fait de roches fissurees
roc=mat('basalte',0x6b645d,.95);roc2=mat('basalte_fonce',0x4c4742,.95);mag=mat('magma',0xff6a14,.7,0,1.5);box((0,0,.49),(.95,.24,.93),mag,.02)
pts=[(-.36,.12),(.0,.10),(.36,.13),(-.42,.40),(-.13,.36),(.20,.38),(.43,.42),(-.30,.66),(.05,.64),(.34,.70),(-.40,.90),(-.08,.90),(.22,.93),(.45,.90)]
import mathutils
for i,(cx,cz) in enumerate(pts):
    # cellule de Voronoi decoupee dans le carre unite
    P_=[Vector((-.51,-.01)),Vector((.51,-.01)),Vector((.51,1.01)),Vector((-.51,1.01))];c=Vector((cx,cz))
    for j,q in enumerate(pts):
        if j==i:continue
        q=Vector(q);m=(c+q)/2;n=(q-c).normalized();O=[]
        for k in range(len(P_)):
            a_,b_=P_[k],P_[(k+1)%len(P_)];da=(a_-m).dot(n)+.013;db=(b_-m).dot(n)+.013
            if da<=0:O.append(a_)
            if da*db<0:O.append(a_+(b_-a_)*(da/(da-db)))
        P_=O
        if not P_:break
    if len(P_)<3:continue
    h=R.uniform(.34,.5);bm=bmesh.new();f=bm.faces.new([bm.verts.new((v.x,-h/2,v.y)) for v in P_]);r=bmesh.ops.extrude_face_region(bm,geom=[f]);bmesh.ops.translate(bm,vec=(0,h,0),verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.022,segments=1,affect='EDGES')
    for v in bm.verts:v.co.y+=R.uniform(-.02,.02)
    obj(bm,(roc,roc2)[i%2])
done('barricade')
# --- bombe, balise d'objectif
box((0,0,.16),(.34,.24,.32),sombre,.05);cyl((0,0,.4),.075,.2,mat('bombe_coeur',0xff5a2a,.3,0,3));tor((0,0,.32),.11,.018,acier);tor((0,0,.48),.09,.014,acier);box((0,-.125,.2),(.18,.02,.1),glc,.005);done('bombe')
# --- anneau brise suspendu (Zone), lune brisee (Ville)
pi=mat('pierre_anneau',0xb9c0c0,.95);mou=mat('mousse',0x6f8a55,.95)
for i in range(26):
    a=i/26*6.283
    if i in(4,5,17):continue
    d=R.uniform(-.5,.5);bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(10,6.2,3.4),verts=bm.verts);bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=2,use_grid_fill=True)
    for v in bm.verts:
        v.co+=Vector([R.uniform(-.5,.5) for _ in range(3)])
        if v.co.z<-1:v.co.z-=R.random()**3*7
    bmesh.ops.transform(bm,matrix=T((40*math.cos(a),40*math.sin(a),d),(0,0,a+1.5708)),verts=bm.verts);obj(bm,pi)
    if i%3==0:box((40*math.cos(a),40*math.sin(a),2+d),(8,5,.5),mou,.2,(0,0,a+1.5708))
done('anneau')
bpy.ops.export_scene.gltf(filepath=sys.argv[1],export_format='GLB',export_animations=False,export_yup=True,export_apply=True)
for o in col.objects:print(o.name,len(o.data.polygons),[round(v,2) for v in o.dimensions])

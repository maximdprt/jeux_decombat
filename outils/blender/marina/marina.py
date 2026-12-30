import bpy,json,math,bmesh,sys,random
from mathutils import Vector,Matrix,noise
U=.0254;bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;R=random.Random(5)
def lin(h):
    v=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple(c/12.92 if c<=.04045 else((c+.055)/1.055)**2.4 for c in v)
C={k:lin(v) for k,v in dict(cobalt='#1F45CC',cobaltf='#17318F',orange='#FF720A',ivoire='#F3F1E9',creme='#F1E2CB',cremef='#DCC6AC',corail='#F2947E',corailf='#DE7862',graph='#232C3E',graph2='#36425A',terre='#DE7A52',terref='#C4623F',blanc='#FBF9F2',bleuv='#3566DA',vert='#5FAE62',vertf='#3E8C5A',vertc='#93C65E',rose='#EC4F8E',rosec='#FF8DB6',violet='#B45ACB',sable='#EACB9A',tronc='#B08A66',troncf='#8F6B4E',vitref='#28508F',vitrec='#6FB6E8',bois='#B9793F',jaune='#FFD447',lampe='#FFE9B8',porte='#23489F',mer='#2CB9D2').items()}
G={}                                                            # (matière, éclairage cuit) -> bmesh
ECH=dict(pave=4.8,pierre=2.6,peint=3.0,lisse=3.0,verre=3,feuille=1,loin=1)
def bmof(m,lm):
    k=(m,lm)
    if k not in G:
        b=bmesh.new();b.loops.layers.uv.new('UVMap');b.loops.layers.float_color.new('Col');G[k]=b
    return G[k]
def P(V,F,col,m='peint',bev=0,lm=None,lisse=False,vers=None,yaw=0,seg=1,cols=None):
    """V en repère du jeu (x, y haut, z)"""
    if lm is None:lm=bev==0 or m in('pave','pierre')
    b=bmof(m,lm);t=bmesh.new();vs=[t.verts.new((x,-z,y)) for x,y,z in V];ff=[]
    for i,f in enumerate(F):
        try:q=t.faces.new([vs[j] for j in f]);q.material_index=0;ff.append(q)
        except ValueError:pass
    if vers is None:bmesh.ops.recalc_face_normals(t,faces=t.faces)
    else:
        d=Vector((vers[0],-vers[2],vers[1]))
        for f in t.faces:
            f.normal_update()
            if f.normal.dot(d)<0:f.normal_flip()
    if bev:bmesh.ops.bevel(t,geom=t.edges[:],offset=bev,segments=seg,profile=.6,affect='EDGES',clamp_overlap=True)
    uv=b.loops.layers.uv['UVMap'];cl=b.loops.layers.float_color['Col'];M=Matrix.Rotation(-yaw,3,'Z');s=ECH[m];mp={}
    c=(*(C[col] if isinstance(col,str) else col),1)
    for f in t.faces:
        f.normal_update();n=M@f.normal;nv=[]
        for v in f.verts:
            if lisse:
                if v not in mp:mp[v]=b.verts.new(v.co)
                nv.append(mp[v])
            else:nv.append(b.verts.new(v.co))
        try:q=b.faces.new(nv)
        except ValueError:continue
        q.smooth=lisse
        for l in q.loops:
            p=M@l.vert.co
            w=(p.x,p.y) if abs(n.z)>.6 else((p.y*(1 if n.x>0 else -1),p.z) if abs(n.x)>abs(n.y) else(-p.x*(1 if n.y>0 else -1),p.z))
            l[uv].uv=(w[0]/s,w[1]/s);l[cl]=c
    t.free()
BF=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
def B(x,y,z,w,h,d,col,m='peint',bev=0,yaw=0,lm=None,fond=True,seg=1):
    c,s=math.cos(yaw),math.sin(yaw);V=[]
    for yy in(y,y+h):
        for a,b in((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)):V.append((x+a*c+b*s,yy,z-a*s+b*c))
    P(V,BF if fond else BF[1:],col,m,bev,lm,yaw=yaw,seg=seg)
def tour(x,y,z,prof,col,m='peint',n=10,lm=False,lisse=True):           # solide de révolution : prof=[(rayon,hauteur)]
    V=[(x+r*math.cos(2*math.pi*i/n),y+h,z+r*math.sin(2*math.pi*i/n)) for r,h in prof for i in range(n)];F=[(k*n+i,(k+1)*n+i,(k+1)*n+(i+1)%n,k*n+(i+1)%n) for k in range(len(prof)-1) for i in range(n)]
    F+=[tuple(range(n)),tuple(range((len(prof)-1)*n,len(prof)*n))];P(V,F,col,m,0,lm,lisse)
class Fac:
    """façade : u le long du mur, v en hauteur, w vers l'extérieur du mur"""
    def __init__(s,o,ang):s.o=o;s.a=ang;s.n=(math.sin(ang),0,math.cos(ang));s.r=(math.cos(ang),0,-math.sin(ang))
    def p(s,u,v,w=0):return(s.o[0]+s.r[0]*u+s.n[0]*w,s.o[1]+v,s.o[2]+s.r[2]*u+s.n[2]*w)
    def plan(s,pts,w,col,m='peint',lm=True):P([s.p(u,v,w) for u,v in pts],[tuple(range(len(pts)))],col,m,0,lm,vers=s.n)
    def bloc(s,u0,u1,v0,v1,w0,w1,col,m='peint',bev=0,lm=None):
        V=[s.p(u,v,w) for v in(v0,v1) for u,w in((u0,w0),(u1,w0),(u1,w1),(u0,w1))];P(V,BF,col,m,bev,lm)
    def prisme(s,pts,w0,w1,col,m='peint',bev=0,lm=None):
        n=len(pts);V=[s.p(u,v,w0) for u,v in pts]+[s.p(u,v,w1) for u,v in pts];P(V,[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],col,m,bev,lm)
    def arc(s,uc,hw,vs,h,n=12):return[(uc-hw*math.cos(math.pi*i/n),vs+h*math.sin(math.pi*i/n)) for i in range(n+1)]
    def baie(s,u0,u1,v0,v1,uc,hw,vb,vs,ha,prof,cm,cf,cj=None,m='peint',w=0,fond=True):
        """pan de mur percé d'une niche en arc (ha : hauteur de l'arc, 0 pour un linteau droit)"""
        A=s.arc(uc,hw,vs,ha) if ha else[(uc-hw,vs),(uc+hw,vs)]
        q=lambda pts,c=cm:s.plan(pts,w,c,m)
        if vb>v0:q([(u0,v0),(u1,v0),(u1,vb),(u0,vb)])
        q([(u0,vb),(uc-hw,vb),(uc-hw,vs),(u0,vs)]);q([(uc+hw,vb),(u1,vb),(u1,vs),(uc+hw,vs)])
        q([(u0,vs),(uc-hw,vs),(uc-hw,v1),(u0,v1)]);q([(uc+hw,vs),(u1,vs),(u1,v1),(uc+hw,v1)])
        for a,b in zip(A,A[1:]):q([a,b,(b[0],v1),(a[0],v1)])
        T=[(uc-hw,vb)]+A+[(uc+hw,vb)]
        for a,b in zip(T,T[1:]):
            mi=((a[0]+b[0])/2,(a[1]+b[1])/2);d=(uc-mi[0],(vb+vs)/2-mi[1]);v3=(s.r[0]*d[0],d[1],s.r[2]*d[0]);P([s.p(*a,w),s.p(*b,w),s.p(*b,w-prof),s.p(*a,w-prof)],[(0,1,2,3)],cj or cm,m,0,True,vers=v3)
        P([s.p(uc-hw,vb,w),s.p(uc+hw,vb,w),s.p(uc+hw,vb,w-prof),s.p(uc-hw,vb,w-prof)],[(0,1,2,3)],cj or cm,m,0,True,vers=(0,1,0))
        if fond:s.plan(T,w-prof,cf)
    def encadre(s,uc,hw,vb,vs,ha,ep,sa,col,w=0,bas=False):                 # chambranle en relief
        E=(s.arc(uc,hw,vs,ha) if ha else[(uc-hw,vs),(uc+hw,vs)]);X=(s.arc(uc,hw+ep,vs,ha+ep) if ha else[(uc-hw-ep,vs+ep),(uc+hw+ep,vs+ep)]);I=[(uc-hw,vb)]+E+[(uc+hw,vb)];O=[(uc-hw-ep,vb)]+X+[(uc+hw+ep,vb)]
        for a,b,c,d in zip(I,I[1:],O[1:],O):s.prisme([a,b,c,d],w-.02,w+sa,col,lm=False)
        k=.07
        if ha:s.prisme([(uc-k,vs+ha-.02),(uc+k,vs+ha-.02),(uc+k*1.6,vs+ha+ep+.07),(uc-k*1.6,vs+ha+ep+.07)],w,w+sa+.02,col,bev=.008,lm=False)
def volets(f,uc,hw,vb,vs,col='cobalt',w=.0):
    for e in(-1,1):
        a=uc+e*(hw+.09);b=a+e*hw*.92;u0,u1=min(a,b),max(a,b);f.bloc(u0,u1,vb,vs,w,w+.045,col,'lisse',.008,False);n=int((vs-vb-.16)/.085)
        for i in range(n):f.bloc(u0+.05,u1-.05,vb+.09+i*.085,vb+.09+i*.085+.05,w+.03,w+.058,'bleuv','lisse',0,False)
def fenetre(f,uc,hw,vb,vs,ha,w,cad='blanc'):
    f.bloc(uc-.02,uc+.02,vb,vs+ha*.92,w,w+.04,cad,lm=False)
    for k in(.36,.70):f.bloc(uc-hw,uc+hw,vb+(vs-vb)*k,vb+(vs-vb)*k+.035,w,w+.035,cad,lm=False)
    f.plan([(uc-hw,vb),(uc-hw*.25,vb),(uc+hw*.75,vs),(uc-hw*.05,vs)],w+.004,'vitrec','lisse',False)
def bandes(f,u,v,h,col,w,n=2,pas=.55,l=.30,inc=.42,m='peint',lm=False):    # les deux barres obliques
    for i in range(n):
        x=u+(i-(n-1)/2)*pas*h;f.plan([(x-l*h/2-inc*h/2,v-h/2),(x+l*h/2-inc*h/2,v-h/2),(x+l*h/2+inc*h/2,v+h/2),(x-l*h/2+inc*h/2,v+h/2)],w,col,m,lm)
def triangle(f,u,v,h,col,w,sens=1):f.plan([(u-h*.55*sens,v-h/2),(u+h*.55*sens,v),(u-h*.55*sens,v+h/2)],w,col,'peint',False)
def corniche(f,u0,u1,v,col='creme',e=1):
    for a,b,w in((0,.10,.05),(.10,.17,.10),(.17,.30,.15)):f.bloc(u0,u1,v+a*e,v+b*e,-.05,w*e,col,bev=.012,lm=False)
def tuiles(f,u0,u1,v,prof,mont,w0=.18):                              # rang de tuiles canal
    n=max(1,int((u1-u0)/.24));p=(u1-u0)/n
    for i in range(n):
        uc=u0+(i+.5)*p;K=5;V=[];co=C['terre'] if R.random()<.6 else(C['terref'] if R.random()<.6 else lin('#E88F63'))
        for (w,vv,r) in((w0,v,p*.56),(w0-prof,v+mont,p*.48)):
            for k in range(K+1):a=math.pi*k/K;V.append(f.p(uc-r*math.cos(a),vv+r*math.sin(a)*.8,w))
        P(V,[(k,k+1,K+2+k,K+1+k) for k in range(K)]+[tuple(range(K+1))],co,'peint',0,False,True,vers=(f.n[0],1.5,f.n[2]))
    f.bloc(u0,u1,v-.05,v+.03,-prof+w0,w0-.02,'terref',lm=False)
def texte(f,t,u,v,h,col,w,ep=.05,font='ExtraBoldItalic',m='lisse',lm=False):
    cu=bpy.data.curves.new('t','FONT');cu.body=t;cu.font=bpy.data.fonts.load(f'/tmp/mar/{font}.ttf',check_existing=True);cu.size=h/.70;cu.align_x='CENTER';cu.extrude=ep/2;cu.resolution_u=3;o=bpy.data.objects.new('t',cu);S.collection.objects.link(o);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o);bpy.data.objects.remove(o)
    V=[f.p(u+q.co.x,v+q.co.y-h/2,w+ep/2+q.co.z) for q in me.vertices];P(V,[tuple(p.vertices) for p in me.polygons if len(set(p.vertices))>2],col,m,0,lm)
def feuilles(x,y,z,rx,ry,rz,n,cols,t=.13,seed=0,n3=None):
    r=random.Random(seed);V=[];b=bmof('feuille',False);uv=b.loops.layers.uv['UVMap'];cl=b.loops.layers.float_color['Col']
    for i in range(n):
        d=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized();k=r.uniform(.72,1.05);p=Vector((x+d.x*rx*k,y+d.y*ry*k,z+d.z*rz*k));a=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1)));a=(a-d*a.dot(d)*.8).normalized();c=d.cross(a).normalized();s=t*r.uniform(.7,1.3);co=C[r.choice(cols)];q=.72+.34*(d.y*.5+.5)*k
        pts=[p-a*s*.5,p+c*s*.32,p+a*s*.55,p-c*s*.32];vs=[b.verts.new((v.x,-v.z,v.y)) for v in pts];f=b.faces.new(vs);f.smooth=True
        for l in f.loops:l[uv].uv=(0,0);l[cl]=(co[0]*q,co[1]*q,co[2]*q,1)
def palmier(x,y,z,h,pen=.10,cap=0,seed=0,n=15,L=3.0):
    r=random.Random(seed);K=11;pr=[];N=8;V=[]
    for i in range(K+1):
        t=i/K;ray=.21*(1-t*.55)+(.10*(1-t*9) if t<.11 else 0);cx=x+math.cos(cap)*pen*h*t*t;cz=z+math.sin(cap)*pen*h*t*t;pr.append((cx,y+h*t,cz))
        for e in((1.10,.90) if i<K else(1.0,)):
            for k in range(N):a=2*math.pi*k/N;V.append((cx+ray*e*math.cos(a),y+h*t+(0 if e>1 else .05),cz+ray*e*math.sin(a)))
    m=len(V)//N;P(V,[(j*N+k,(j+1)*N+k,(j+1)*N+(k+1)%N,j*N+(k+1)%N) for j in range(m-1) for k in range(N)],'tronc','peint',0,False,True)
    tx,ty,tz=pr[-1]
    for i in range(6):a=i*1.05;tour(tx+.17*math.cos(a),ty-.22,tz+.17*math.sin(a),[(.02,0),(.09,.06),(.09,.14),(.02,.2)],'troncf',n=6)
    b=bmof('feuille',False);uv=b.loops.layers.uv['UVMap'];cl=b.loops.layers.float_color['Col']
    def poly(pts,co):
        f=b.faces.new([b.verts.new((p.x,-p.z,p.y)) for p in pts]);f.smooth=False
        for l,c in zip(f.loops,co):l[uv].uv=(0,0);l[cl]=(*c,1)
    for i in range(n):
        a=2*math.pi*i/n+r.uniform(-.16,.16);haut=[.95,.45,.05][i%3]+r.uniform(-.1,.1);LL=L*r.uniform(.85,1.1);d=Vector((math.cos(a),0,math.sin(a)));lat=Vector((-d.z,0,d.x));M=17;ax=[]
        for k in range(M+1):t=k/M;ax.append(Vector((tx,ty,tz))+d*LL*(t*.96)*(1-.12*t)+Vector((0,LL*(haut*t-(.62+haut*.75)*t*t),0)))
        c0,c1=C['vertf'],C['vert' if i%3 else 'vertc']
        for k in range(1,M):
            t=k/M;l=LL*.30*math.sin(math.pi*min(1,t*.86+.10))**.75;av=(ax[k+1]-ax[k]).normalized();w=LL/M*.52
            for e in(-1,1):
                tip=ax[k]+lat*e*l+av*l*.55+Vector((0,-l*(.28+.3*t),0));poly([ax[k]-av*w*.5,ax[k]+av*w*.75,tip] if e>0 else[ax[k]+av*w*.75,ax[k]-av*w*.5,tip],[c0,c0,c1])
        for k in range(M):poly([ax[k]-lat*.028,ax[k]+lat*.028,ax[k+1]+lat*.02,ax[k+1]-lat*.02],[C['vertc']]*4)
def bac(x,y,z,w,d,h=.55,seed=0,col='creme',grand=True):
    B(x,y,z,w,h,d,col,bev=.03,lm=False,seg=2);B(x,y+h-.10,z,w+.06,.10,d+.06,'blanc',bev=.015,lm=False);r=random.Random(seed);feuilles(x,y+h+.18,z,w*.46,.32,d*.46,int(150*w*max(d,.6)),['vert','vertf','vertc'],.24,seed)
    b=bmof('feuille',False);uv=b.loops.layers.uv['UVMap'];cl=b.loops.layers.float_color['Col']
    if grand:
        for i in range(int(10*w)):                                          # strélitzias : grandes feuilles et fleurs orange
            px,pz=x+r.uniform(-.42,.42)*w,z+r.uniform(-.35,.35)*d;a=r.uniform(0,6.28);H=r.uniform(.7,1.35);di=Vector((math.cos(a),0,math.sin(a)));la=Vector((-di.z,0,di.x));o=Vector((px,y+h,pz));pts=[(0,.02),(.45,.03),(.6,.14),(.8,.15),(1,.0)];ax=[o+di*(t*t*.45)*H+Vector((0,H*(t-.12*t*t),0)) for t,_ in pts]
            c0,c1=C['vertf'],C['vert' if i%2 else 'vertc']
            for k in range(4):
                for e in(-1,1):
                    q=[ax[k],ax[k]+la*e*pts[k][1],ax[k+1]+la*e*pts[k+1][1],ax[k+1]];q=q if pts[k+1][1] else q[:2]+[q[3]];f=b.faces.new([b.verts.new((p.x,-p.z,p.y)) for p in(q if e>0 else q[::-1])])
                    for l in f.loops:l[uv].uv=(0,0);l[cl]=(*(c1 if e>0 else c0),1)
            if i%3==0:
                t=o+Vector((0,H*.95,0))+di*.1
                for k in range(4):
                    q=[t,t+di*(.16+.04*k)+Vector((0,.05+.07*k,0))+la*.025,t+di*(.24+.02*k)+Vector((0,.09+.09*k,0))];f=b.faces.new([b.verts.new((p.x,-p.z,p.y)) for p in q])
                    for l in f.loops:l[uv].uv=(0,0);l[cl]=(*C['orange' if k else 'cobalt'],1)
def balustre(x,y,z,h):tour(x,y,z,[(.055,0),(.055,.05*h),(.035,.10*h),(.070,.30*h),(.072,.38*h),(.034,.62*h),(.030,.78*h),(.05,.86*h),(.055,.92*h),(.055,h)],'ivoire',n=8)
def lanterne(x,y,z,s=1):
    tour(x,y,z,[(.10*s,0),(.12*s,.03*s),(.05*s,.05*s),(.05*s,.10*s)],'graph','lisse',8);tour(x,y+.10*s,z,[(.07*s,0),(.12*s,.05*s),(.12*s,.26*s),(.09*s,.30*s)],'lampe','lisse',8);tour(x,y+.38*s,z,[(.16*s,0),(.11*s,.07*s),(.03*s,.13*s),(.015*s,.2*s)],'graph','lisse',8)
# ================= le plan du jeu, brique par brique =================
sousol=.0
def mur2(x,y,z,w,h,d,i):
    lg=w>d;L=max(w,d);e=min(w,d);cr=('creme','corail')[i];cf=('cremef','corailf')[i]
    for a in((0,math.pi) if lg else(math.pi/2,-math.pi/2)):
        f=Fac((x+math.sin(a)*e/2,y,z+math.cos(a)*e/2),a);n=max(1,round(L/2.6));p=L/n;H=h-.02
        for k in range(n):
            u0=-L/2+k*p;uc=u0+p/2;hw=p*.28;vs=H*.50;ha=hw*.95
            f.baie(u0,u0+p,.0,H,uc,hw,.32,vs,ha,.05,cr,cf);f.encadre(uc,hw,.32,vs,ha,.09,.025,'blanc' if i else 'ivoire')
            if h>4.4:
                if k%2==0:bandes(f,uc,.32+(vs-.32)*.58,.8,'blanc' if i else 'cobalt',-.045)
                fv=H*.80;f.bloc(uc-.32,uc+.32,fv-.42,fv+.42,0,.012,'porte','lisse',0,False);fenetre(f,uc,.32,fv-.42,fv+.42,0,.012);volets(f,uc,.32,fv-.42,fv+.42)
        f.bloc(-L/2,L/2,0,.28,-.02,.02,'cobalt','lisse',0,False);f.bloc(-L/2,L/2,.28,.33,-.02,.03,'ivoire',lm=False);f.bloc(-L/2,L/2,H-.12,H,-.02,.035,'ivoire',lm=False)
        tuiles(f,-L/2,L/2,H-.01,e/2+.04,.06,.045)
    for a in((math.pi/2,-math.pi/2) if lg else(0,math.pi)):
        f=Fac((x+math.sin(a)*L/2,y,z+math.cos(a)*L/2),a);f.plan([(-e/2,0),(e/2,0),(e/2,H),(-e/2,H)],0,cr);f.bloc(-e/2-.02,e/2+.02,0,.28,-.02,.02,'cobalt','lisse',0,False);f.bloc(-e/2,e/2,H-.12,H,-.02,.035,'ivoire',lm=False)
        for s in(-1,1):
            for k in range(int(H/.42)):
                l=(.20,.13)[k%2];f.bloc(min(s*e/2,s*(e/2-l)),max(s*e/2,s*(e/2-l)),.34+k*.40,.34+k*.40+.36,0,.016,'ivoire',bev=.006,lm=False) if .34+k*.4+.36<H-.12 else None
    if h>4.4:
        for i in range(9):
            t=i/8;e2=(L/2-1.0)*(1 if x*z<0 else -1);feuilles(x+(w/2 if not lg else 0)*(1 if x<0 else -1),y+H-.10-1.5*t*(.4+.6*abs(math.sin(i*2.1))),z+e2-(i%3)*.55,.12,.40,.42,120,['vert','vertf','rose','rosec','rose'],.17,int(x*7+z)+i)
    P([(x-w/2,y+H,z-d/2),(x+w/2,y+H,z-d/2),(x+w/2,y+H,z+d/2),(x-w/2,y+H,z+d/2)],[(0,1,2,3)],'terref',lm=False,vers=(0,1,0))
def caissemarine(x,y,z,w,h,d,yaw,ca,cb,k):
    B(x,y,z,w-.05,h-.03,d-.05,ca,'lisse',yaw=yaw,lm=True,fond=y>.1);cs,sn=math.cos(yaw),math.sin(yaw);at=lambda a,b:(x+a*cs+b*sn,z-a*sn+b*cs);t=.17
    for a in(-1,1):
        for b in(-1,1):cx,cz=at(a*(w/2-t/2),b*(d/2-t/2));B(cx,y,cz,t,h,t,cb,'lisse',.03,yaw,False,seg=2)
        for yy in(y,y+h-t):cx,cz=at(0,a*(d/2-t/2));B(cx,yy,cz,w-2*t+.06,t,t,cb,'lisse',.022,yaw,False);cx,cz=at(a*(w/2-t/2),0);B(cx,yy,cz,t,t,d-2*t+.06,cb,'lisse',.022,yaw,False)
    for a,l,e in((0,w,d),(math.pi,w,d),(math.pi/2,d,w),(-math.pi/2,d,w)):
        A=a+yaw;f=Fac((x+math.sin(A)*e/2,y,z+math.cos(A)*e/2),A);n=max(1,round((l-.4)/1.0));p=(l-2*t)/n
        for i in range(1,n):
            if l<3 or abs(-l/2+t+i*p)<.8:continue
            f.bloc(-l/2+t+i*p-.05,-l/2+t+i*p+.05,t,h-t,-.03,-.004,cb,'lisse',.01,False)
        bandes(f,0 if l>3 else 0,h/2,h*.42,'blanc',-.021,pas=.50,l=.26)
        f.bloc(l/2-t+.03,l/2-.03,h*.38,h*.62,-.005,.004,'orange','lisse',.0,False)
        if l>3:texte(f,'REYN',-l*.31,h*.5,.42,'blanc',-.022,.012)
def cube(x,y,z,w,h,d,yaw):
    B(x,y,z,w,h,d,'cobalt','lisse',.045,yaw,False,seg=2)
    for a in(0,math.pi,math.pi/2,-math.pi/2):
        f=Fac((x+math.sin(a+yaw)*w/2,y,z+math.cos(a+yaw)*w/2),a+yaw);bandes(f,0,h/2,h*.46,'blanc',.004,pas=.56,l=.30);f.bloc(-w/2+.09,w/2-.09,.07,.10,0,.006,'bleuv','lisse',0,False);f.bloc(-w/2+.09,w/2-.09,h-.10,h-.07,0,.006,'bleuv','lisse',0,False)
def bloc_tri(x,y,z,w,h,d,yaw,tri=True):
    lg=w>=d;B(x,y,z,w,h-.10,d,'creme','peint',.02,yaw,False,seg=2);B(x,y+h-.13,z,w+.03,.13,d+.03,'ivoire','peint',.028,yaw,False,seg=2);B(x,y,z,w+.02,.12,d+.02,'cobalt','lisse',.012,yaw,False)
    for a in((0,math.pi) if lg else(math.pi/2,-math.pi/2)):
        A=a+yaw;L=max(w,d);e=min(w,d);f=Fac((x+math.sin(A)*e/2,y,z+math.cos(A)*e/2),A)
        n=max(1,round(L/1.9))
        for i in range(n):triangle(f,(i-(n-1)/2)*1.6,h*.50,h*.42,'orange',.004)
        for i in range(1,n+1):f.bloc(-L/2+i*L/(n+1)-.008,-L/2+i*L/(n+1)+.008,.13,h-.14,0,.003,'cremef',lm=False)
nm=0
for q in json.load(open('/tmp/arene.json')):
    k,s=q['k'],q['s']
    if k in('ciel','mur','beton') and s[0]=='box' and k!='beton':continue
    if s[0]=='box':
        _,x,y,z,w,h,d,yaw=s;x,y,z,w,h,d=[v*U for v in(x,y,z,w,h,d)]
        if k=='sol':P([(x-w/2,0,z-d/2),(x+w/2,0,z-d/2),(x+w/2,0,z+d/2),(x-w/2,0,z+d/2)],[(0,1,2,3)],(1,1,1),'pave',vers=(0,1,0))
        elif k=='mur2':mur2(x,y,z,w,h,d,0 if(abs(x)>10 and abs(x)<14) or w>d else 1)
        elif k.startswith('conteneur'):caissemarine(x,y,z,w,h,d,yaw,*(('cobalt','cobaltf') if k=='conteneur' else('orange','graph') if x*z<0 else('orange','graph')),0)
        elif k=='caisse':cube(x,y,z,w,h,d,yaw)
        elif k in('muret','orange'):bloc_tri(x,y,z,w,h,d,yaw)
        elif k=='beton':
            haut=h>1 and w>8;pil=w<1.5
            P([(x+a*w/2,y+(0 if b<0 else h),z+c*d/2) for b in(-1,1) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))],BF[1:],(1,1,1),'pierre',0,True)
            if pil:
                for v0,v1,o in((0,.22,.035),(h-.34,h-.22,.03),(h-.22,h-.0,.05)):B(x,y+v0,z,w+2*o,v1-v0,d+2*o,'ivoire',bev=.015,lm=False)
            else:
                B(x,y+h-.17,z,w+.06,.168,d+.06,'ivoire',bev=.03,lm=False,seg=2);B(x,y,z,w+.04,.22,d+.04,'cremef',bev=.015,lm=False);P([(x-w/2+.26,y+h+.003,z-d/2+.26),(x+w/2-.26,y+h+.003,z-d/2+.26),(x+w/2-.26,y+h+.003,z+d/2-.26),(x-w/2+.26,y+h+.003,z+d/2-.26)],[(0,1,2,3)],(1,1,1),'pave',vers=(0,1,0))
                if haut:
                    for a in(math.pi/2,-math.pi/2):
                        f=Fac((x+math.sin(a)*w/2,0,z),a)
                        for u in(-2,0,2):f.encadre(u,.62,.24,1.05,.62,.10,.028,'ivoire');f.plan([(u-.62,.24),(u+.62,.24)]+f.arc(u,.62,1.05,.62)[::-1],.004,'cobaltf','lisse');bandes(f,u,.92,.62,'blanc',.008)
        elif k=='metal':                                                     # le pont cobalt
            sg=1 if z>0 else -1;B(x,y+.03,z,w-.04,h-.05,d-.04,'cobalt','lisse',0,0,True);P([(x-w/2+.10,y+h+.002,z-d/2+.18),(x+w/2-.10,y+h+.002,z-d/2+.18),(x+w/2-.10,y+h+.002,z+d/2-.18),(x-w/2+.10,y+h+.002,z+d/2-.18)],[(0,1,2,3)],(1,1,1),'pave',vers=(0,1,0))
            for a in(0,math.pi):
                f=Fac((x,y,z+math.cos(a)*d/2),a);W=w/2;f.bloc(-W,W,h-.10,h+.012,-.20,.035,'ivoire',bev=.018,lm=False);f.bloc(-W,W,-.02,.035,-.12,.03,'cobaltf','lisse',.01,False)
                # écoinçons en arc sous le tablier, dans la hauteur libre des piles
                for u0,u1 in((-W+.10,-.55),(.55,W-.10)):
                    um=(u0+u1)/2;hw=(u1-u0)/2;n=22;T=[(um-hw*math.cos(math.pi*i/n),-.36+.35*math.sin(math.pi*i/n)**.7) for i in range(n+1)]
                    for p1,p2 in zip(T,T[1:]):f.prisme([p1,p2,(p2[0],.0),(p1[0],.0)],-.24,.0,'cobalt','lisse',0,False);f.prisme([(p1[0],p1[1]-.03),(p2[0],p2[1]-.03),(p2[0],p2[1]+.045),(p1[0],p1[1]+.045)],-.26,.022,'ivoire',lm=False)
                for u in(-W*.5,W*.5):bandes(f,u,.135,.20,'blanc',.004,3,.9,.5,.5)
    else:
        _,x,y,z1,z2,w,h=s;x,y,z1,z2,w,h=[v*U for v in(x,y,z1,z2,w,h)];l,r=x-w/2,x+w/2;sg=1 if z2>z1 else -1;Lz=abs(z2-z1)
        if h<3:                                                              # rampes centrales : un escalier qui suit la pente de collision
            n=20;p=Lz/n;m=h/n
            for i in range(n):
                za=z1+sg*i*p;yt=y+h-(i+.5)*m;P([(l+.24,0,za),(r-.24,0,za),(r-.24,0,za+sg*p),(l+.24,0,za+sg*p)]+[(a,yt,b) for a,b in((l+.24,za),(r-.24,za),(r-.24,za+sg*p),(l+.24,za+sg*p))],[(4,5,6,7),(2,3,7,6)],(1.0,.99,.97),'pierre',0,True,vers=(0,1,sg));B(x,yt-.035,za+sg*(p-.02),w-.48,.036,.05,'ivoire',bev=.008,lm=False)
            for e in(-1,1):
                a,b=(l,l+.24) if e<0 else(r-.24,r);P([(a,0,z1),(b,0,z1),(b,0,z2),(a,0,z2),(a,y+h+.02,z1),(b,y+h+.02,z1),(b,.03,z2),(a,.03,z2)],[(4,5,6,7),(0,4,7,3),(1,2,6,5),(2,3,7,6)],(1,1,1),'pierre',0,True);P([(a-.02,y+h-.03,z1),(b+.02,y+h-.03,z1),(b+.02,-.02,z2),(a-.02,-.02,z2),(a-.02,y+h+.05,z1),(b+.02,y+h+.05,z1),(b+.02,.05,z2),(a-.02,.05,z2)],BF,'ivoire','peint',.012,False)
        else:
            P([(l,y,z1),(r,y,z1),(r,y,z2),(l,y,z2),(l,y+h,z1),(r,y+h,z1)],[(0,4,5,1),(4,3,2,5),(0,3,4),(1,5,2)],(1,1,1),'pierre',0,True)
            pt=lambda u,t,e=.004:(x+u,y+h*(1-t)+e,z1+(z2-z1)*t)
            for u0,u1,c in((-w/2+.02,-w/2+.30,'ivoire'),(w/2-.30,w/2-.02,'ivoire'),(-w/2+.42,-w/2+.72,'orange'),(-w/2+.80,-w/2+1.5,'cobalt')):P([pt(u0,0),pt(u1,0),pt(u1,1),pt(u0,1)],[(0,1,2,3)],c,vers=(0,1,0))
            for i in range(4):
                t=.16+.20*i;g=.055
                for e in(-1,1):P([pt(.72,t+g,.006),pt(.72,t+g+.035,.006),pt(.72+e*.62,t+.035,.006),pt(.72+e*.62,t,.006)],[(0,1,2,3)],'cobalt',vers=(0,1,0),lm=False)
# marquages peints au sol
def bande(x0,z0,x1,z1,l,c,y=.004):
    d=Vector((x1-x0,z1-z0)).normalized();n=Vector((-d.y,d.x))*l/2;P([(x0+n.x,y,z0+n.y),(x1+n.x,y,z1+n.y),(x1-n.x,y,z1-n.y),(x0-n.x,y,z0-n.y)],[(0,1,2,3)],c,vers=(0,1,0))
for s in(-1,1):
    bande(-22*s,14.0*s,-1.5*s,14.0*s,.42,'cobalt');bande(-22*s,13.5*s,-1.5*s,13.5*s,.14,'orange');bande(8.6*s,-9*s,8.6*s,15*s,.42,'cobalt');bande(8.15*s,-9*s,8.15*s,15*s,.14,'orange')
    for i in range(2):bande((4.0+i*1.1)*s,8.2*s,(5.6+i*1.1)*s,11.4*s,.5,'ivoire')
    bande(17.5*s,-15*s,17.5*s,1*s,.14,'orange')
# ================= les quatre côtés =================
xi,zi=912*U,712*U
def facade_hotel(f,L):                                                    # côté -z, plein soleil
    n=13;p=L/n
    for k in range(n):
        u0=-L/2+k*p;uc=u0+p/2;hw=1.12;f.baie(u0,u0+p,0,4.05,uc,hw,0,2.05,1.0,.22,'corail','porte','creme');f.encadre(uc,hw,0,2.05,1.0,.16,.03,'creme')
        w=-.215;f.bloc(uc-.045,uc+.045,0,2.98,w,w+.05,'blanc',lm=False);f.bloc(uc-hw,uc+hw,2.03,2.12,w,w+.06,'blanc',lm=False)
        for e in(-1,1):f.bloc(uc+e*.55-.38,uc+e*.55+.38,.12,.85,w,w+.03,'cobalt','lisse',.01,False);f.plan([(uc+e*.55-.36,.98),(uc+e*.55-.05,.98),(uc+e*.55+.34,1.92),(uc+e*.55+.02,1.92)],w+.006,'vitrec','lisse',False);f.bloc(uc+e*.10-.02,uc+e*.10+.02,1.0,1.25,w,w+.06,'jaune','lisse',0,False)
        f.bloc(u0-.24,u0+.24,0,3.3,0,.035,'creme',bev=.012,lm=False);f.bloc(u0-.30,u0+.30,0,.42,0,.05,'ivoire',bev=.012,lm=False);f.bloc(u0-.30,u0+.30,3.12,3.34,0,.06,'ivoire',bev=.012,lm=False)
        for v0,v1,vb,vs,ha in((4.05,7.62,4.95,6.35,.0),(7.62,10.6,8.15,9.35,.5)):
            f.baie(u0,u0+p,v0,v1,uc,.62,vb,vs,ha,.16,'corail','vitref','creme');fenetre(f,uc,.62,vb,vs,ha,-.155);f.encadre(uc,.62,vb,vs,ha,.11,.045,'ivoire');volets(f,uc,.68,vb,vs,w=.01);f.bloc(uc-.85,uc+.85,vb-.13,vb,-.02,.12,'ivoire',bev=.015,lm=False)
        if k%3==1:feuilles(*f.p(uc,8.12,.16),.8,.18,.12,150,['vert','vertf','rose','rosec','rose'],.17,k)
        if k%4==2:
            f.bloc(u0-.33,u0+.33,4.6,7.2,.02,.05,'cobalt','lisse',0,False);bandes(f,u0,5.9,.95,'blanc',.055,pas=.40,l=.2);f.bloc(u0-.4,u0+.4,7.2,7.27,0,.10,'jaune','lisse',.01,False);f.prisme([(u0-.33,4.6),(u0,4.25),(u0+.33,4.6)],.02,.05,'orange','lisse',0,False)
        if k%2==0:x,y,z=f.p(u0,3.5,.16);lanterne(x,y,z,.9);f.bloc(u0-.02,u0+.02,3.48,3.52,0,.2,'graph',lm=False)
    f.bloc(-L/2,L/2,4.0,4.12,-.02,.05,'ivoire',bev=.012,lm=False);f.bloc(-L/2,L/2,4.12,4.24,-.02,.09,'ivoire',bev=.012,lm=False);f.bloc(-L/2,L/2,0,.24,-.0,.02,'cremef',lm=False);corniche(f,-L/2,L/2,10.6,'ivoire',1.4);tuiles(f,-L/2,L/2,11.02,1.6,.55,.28)
    # corps central plus haut et enseigne
    f.bloc(-6.2,6.2,11.0,14.2,-6,-.35,'corail',lm=False);corniche(Fac(f.p(0,0,-.35),f.a),-6.3,6.3,14.2,'ivoire',1.3);g=Fac(f.p(0,0,-.35),f.a);tuiles(g,-6.4,6.4,14.6,2.2,.8,.3)
    texte(g,'REYN HOTEL',0,12.75,1.35,'blanc',.10,.16);bandes(g,5.15,12.75,1.3,'orange',.03,pas=.38,l=.2)
    for sx in(-1,1):                                                      # campaniles d'angle
        h=Fac(f.p(sx*(L/2-3.2),0,-.5),f.a);h.bloc(-1.9,1.9,11,15.4,-3.8,0,'creme',lm=False);corniche(h,-1.95,1.95,15.2,'ivoire',1)
        for a in(-.8,.8):h.prisme([(a-.42,12.2)]+h.arc(a,.42,13.8,.45)+[(a+.42,12.2)],-.0,.02,'vitref','lisse',0,False);h.encadre(a,.42,12.2,13.8,.45,.1,.05,'ivoire')
        c=h.p(0,15.5,-1.9);V=[(c[0]+a*2.2,c[1],c[2]+b*2.2) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]+[(c[0],c[1]+2.0,c[2])];P(V,[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(0,1,2,3)],'terre',lm=False)
def facade_arcades(f,L):                                                  # côté -x, plein soleil, maisons crème et blanches
    n=11;p=L/n
    for k in range(n):
        u0=-L/2+k*p;uc=u0+p/2;hw=1.16;cl=('creme','ivoire','sable')[(k//2)%3];H=(9.6,8.4,10.6,9.0,11.2,8.8)[k//2]
        f.baie(u0,u0+p,0,4.3,uc,hw,0,2.15,1.16,.24,'creme','cobaltf','ivoire');f.encadre(uc,hw,0,2.15,1.16,.17,.03,'ivoire');bandes(f,uc,1.55,1.5,'bleuv',-.235,pas=.42,l=.2)
        f.bloc(u0-.26,u0+.26,0,3.2,0,.035,'ivoire',bev=.012,lm=False);f.bloc(u0-.32,u0+.32,2.95,3.18,0,.06,'blanc',bev=.012,lm=False);f.bloc(u0-.32,u0+.32,0,.4,0,.05,'blanc',bev=.012,lm=False)
        f.baie(u0,u0+p,4.3,H,uc,.55,5.1,6.6,.0 if k%2 else .5,.16,cl,'vitref','ivoire');fenetre(f,uc,.55,5.1,6.6,0 if k%2 else .5,-.155);f.encadre(uc,.55,5.1,6.6,0 if k%2 else .5,.1,.04,'ivoire');volets(f,uc,.58,5.1,6.6,('cobalt','vertf','cobalt')[(k//2)%3],.01)
        if k%3==0:feuilles(*f.p(uc,5.05,.16),.72,.16,.12,130,['vert','vertf','rose','rosec'],.17,40+k)
        if k%4==1:
            for i in range(7):t=i/6;feuilles(*f.p(u0+.35+.5*math.sin(i*1.3),4.2+3.6*t,.10),.55,.42,.13,150,['vert','vertf','rose','rosec','rose','violet'],.18,90+k*9+i)
        if k%2==1:x,y,z=f.p(u0,3.45,.16);lanterne(x,y,z,.9);f.bloc(u0-.02,u0+.02,3.43,3.47,0,.2,'graph',lm=False)
        if k%2==0:
            u1=min(L/2,u0+2*p);corniche(f,u0,u1,H,'ivoire',1);tuiles(f,u0,u1,H+.31,1.9,.75,.24);f.bloc(u0,u1,4.3,H+.3,-7,-.17,cl,lm=False)
    f.bloc(-L/2,L/2,4.24,4.38,-.02,.07,'ivoire',bev=.012,lm=False)
def quai(f,L,n):                                                         # côtés mer : balustrade, piliers et coupe-vent vitré, là où se trouve le mur du jeu
    p=L/n;H=300*U
    f.bloc(-L/2,L/2,0,.26,-.42,0,'cremef',lm=True);f.bloc(-L/2,L/2,.94,1.10,-.44,.0,'ivoire',bev=.02,lm=False)
    for k in range(n+1):
        u=-L/2+k*p;a,b=max(-L/2,u-.30),min(L/2,u+.30);f.bloc(a,b,0,H*.52,-.52,-.0,'creme',bev=.02,lm=False);f.bloc(a-.03,b+.03,0,.40,-.55,.02,'cobalt','lisse',.012,False);f.bloc(a-.05,b+.05,H*.52,H*.52+.14,-.57,.0,'ivoire',bev=.02,lm=False)
        if 0<k<n:x,y,z=f.p(u,H*.52+.14,-.26);lanterne(x,y,z,1.25);bandes(f,u,2.4,.5,'cobalt' if k%2 else 'orange',.004,pas=.46,l=.24)
        if k<n:
            for j in range(int((p-.6)/.30)):x,y,z=f.p(u+.45+j*.30,.26,-.21);balustre(x,y,z,.68)
            f.plan([(u+.30,1.10),(u+p-.30,1.10),(u+p-.30,H*.94),(u+.30,H*.94)],-.02,(1,1,1),'verre',False);f.bloc(u+.30,u+p-.30,H*.94,H*.94+.05,-.05,-.0,'blanc','lisse',0,False)
            f.bloc(u+p/2-.02,u+p/2+.02,1.10,H*.94,-.05,-.005,'blanc','lisse',0,False)
fh=Fac((0,0,-zi),0);facade_hotel(fh,2*xi);fa=Fac((-xi,0,0),math.pi/2);facade_arcades(fa,2*zi);quai(Fac((0,0,zi),math.pi),2*xi,9);quai(Fac((xi,0,0),-math.pi/2),2*zi,7)
# au-delà du verre : quai, plantes, palmiers (seules leurs ombres entrent dans l'arène)
B(0,-1.6,zi+3.3,2*xi+14,1.6,6.6,(1,1,1),'pave',lm=False);B(xi+3.3,-1.6,-3,6.6,1.6,2*zi+16,(1,1,1),'pave',lm=False)
for i,x in enumerate((-20.5,-13.2,-5.5,2.6,10.4,17.6)):palmier(x,0,zi+2.0+(i%2)*.8,(7.4,8.6,7.0,8.9,7.8,8.3)[i],.10+.05*(i%3),4+i*1.3,i)
for i,z in enumerate((-14.2,-7.4,.4,7.6,14.4)):palmier(xi+2.0+(i%2)*.7,0,z,(8.2,7.2,8.8,7.5,8.0)[i],.12,3+i*1.7,20+i)
for i in range(8):bac(-19.5+i*5.3+.9,0,zi+1.35,2.2,.8,.5,i)
for i in range(6):bac(xi+1.35,0,-13+i*5.2+1,.8,2.2,.5,30+i)
for i,(x,z) in enumerate(((-17,zi+4.6),(6.5,zi+4.4),(13.5,zi+4.6),(xi+4.6,-11),(xi+4.6,4.5))):   # parasols du quai
    tour(x,0,z,[(.3,0),(.3,.06),(.04,.1),(.035,2.7)],'blanc','lisse',8);n=8
    for k in range(n):
        a,b=2*math.pi*k/n,2*math.pi*(k+1)/n;c='orange' if k%2 else 'blanc';P([(x,3.15,z),(x+1.7*math.cos(a),2.55,z+1.7*math.sin(a)),(x+1.7*math.cos(b),2.55,z+1.7*math.sin(b)),(x+1.7*math.cos(a),2.33,z+1.7*math.sin(a)),(x+1.7*math.cos(b),2.33,z+1.7*math.sin(b))],[(0,1,2),(1,3,4,2)],c,'feuille',0,False)
# bateaux
def coque(x,z,cap,L,l,h,c1,c2,y=-1.35):
    n=12;c,s=math.cos(cap),math.sin(cap);V=[];pt=lambda a,b,yy:(x+a*c-b*s,y+yy,z+a*s+b*c);rg=[]
    for i in range(n+1):
        t=i/n;a=(t-.5)*L;w=l/2*(1-max(0,(t-.45)/.55)**2.4)*(.86+.14*min(1,t*4));ht=h*(1+.28*t*t);rg.append([(a-.12*L*0,w*.55,0),(a+.02*L*t,w*.95,ht*.55),(a+.05*L*t,w,ht)])
    for lo,hi,co in((0,1,c1),(1,2,c2)):
        for e in(-1,1):
            V=[];F=[]
            for r in rg:V+=[pt(r[lo][0],e*r[lo][1],r[lo][2]),pt(r[hi][0],e*r[hi][1],r[hi][2])]
            P(V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)],co,'lisse',0,False,True,vers=(-s*e,.2,c*e))
    P([pt(r[2][0],r[2][1],r[2][2]-.05) for r in rg]+[pt(r[2][0],-r[2][1],r[2][2]-.05) for r in rg[::-1]],[tuple(range(2*n+2))],'bois','lisse',0,False,vers=(0,1,0));a=rg[0];P([pt(a[0][0],a[0][1],0),pt(a[0][0],-a[0][1],0),pt(a[2][0],-a[2][1],a[2][2]),pt(a[2][0],a[2][1],a[2][2])],[(0,1,2,3)],c1,'lisse',0,False);return pt,rg
def voilier(x,z,cap,L,cv='blanc'):
    pt,_=coque(x,z,cap,L,L*.3,L*.12,'cobalt','blanc');H=L*1.25;h0=L*.13;m=pt(0,0,h0);tour(m[0],m[1],m[2],[(.05,0),(.03,H)],'ivoire','lisse',6)
    def v(a0,a1,b,c):
        n=6;V=[]
        for i in range(n+1):
            t=i/n;w=1-t
            for k in range(5):q=k/4;V.append(pt(a0+(a1-a0)*q*w,b*math.sin(math.pi*q)*w,h0+.6+t*(H-.8)))
        P(V,[(i*5+k,i*5+k+1,i*5+k+6,i*5+k+5) for i in range(n) for k in range(4)],c,'feuille',0,False,True)
    v(-.1,-L*.46,.10*L,cv);v(.15,L*.44,.10*L,'orange' if L>7.5 else 'ivoire');B(*pt(-L*.12,0,h0),L*.3,.45,L*.16,'blanc','lisse',.05,-cap,False)
def yacht(x,z,cap,L):
    pt,_=coque(x,z,cap,L,L*.24,L*.11,'blanc','blanc');h=L*.11
    for a,l,w,y0,hh,c in((-.06,.52,.17,h,.09*L,'blanc'),(-.06,.50,.172,h+.03*L,.035*L,'graph'),(-.12,.34,.14,h+.09*L,.07*L,'blanc'),(-.12,.33,.142,h+.108*L,.030*L,'graph'),(-.16,.20,.11,h+.16*L,.012*L,'cobalt')):B(*pt(a*L,0,y0),l*L,hh,w*L,c,'lisse',.03*L*.3,-cap,False,seg=2)
yacht(6,zi+13,.08,17);voilier(-11,zi+12,2.9,8.5);voilier(20,zi+22,.6,7);voilier(xi+16,3,1.3,9);voilier(xi+24,-13,1.9,7.2);voilier(-2,zi+34,.3,8);voilier(xi+13,14.5,1.1,6.5);voilier(-24,zi+27,2.4,7.5)
# ================= lointain, éclairé d'avance dans les couleurs =================
sol=Vector((.55,.72,.42)).normalized();brume=Vector(lin('#BFE6F5'))
def loin(V,F,col,k=0,vers=None):
    b=bmof('loin',False);uv=b.loops.layers.uv['UVMap'];cl=b.loops.layers.float_color['Col'];ce=sum((Vector(v) for v in V),Vector())/len(V);c=Vector(C[col] if isinstance(col,str) else col)
    for f in F:
        p=[Vector(V[i]) for i in f];n=(p[1]-p[0]).cross(p[2]-p[0]).normalized();m=sum(p,Vector())/len(p)
        if(n.dot(vers) if vers else n.dot(m-ce))<0:p=p[::-1];n=-n
        d=max(0,n.dot(sol));l=Vector((.34,.44,.66))*(.75+.25*n.y)+Vector((1.0,.90,.74))*d*1.0;h=1-math.exp(-m.length/520);q=Vector((c.x*l.x,c.y*l.y,c.z*l.z))*(1-h)+brume*h;fa=b.faces.new([b.verts.new((v.x,-v.z,v.y)) for v in p])
        for lo in fa.loops:lo[uv].uv=(0,0);lo[cl]=(*q,1)
def haut_colline(x,z,L):return sum(h*math.exp(-(((x-a)*math.cos(t)+(z-b)*math.sin(t))/r1)**2-((-(x-a)*math.sin(t)+(z-b)*math.cos(t))/r2)**2) for a,b,h,r1,r2,t in L)
def colline(L,x0,x1,z0,z1,n,m,seuil):
    pt=[[None]*(m+1) for _ in range(n+1)]
    for i in range(n+1):
        for j in range(m+1):
            x=x0+(x1-x0)*i/n;z=z0+(z1-z0)*j/m;h=haut_colline(x,z,L);h+=h*.16*noise.noise(Vector((x*.03,z*.03,2)))+.05*h*noise.noise(Vector((x*.11,z*.11,5)));pt[i][j]=(x+R.uniform(-1,1),h-2.2,z+R.uniform(-1,1))
    for i in range(n):
        for j in range(m):
            q=[pt[i][j],pt[i+1][j],pt[i+1][j+1],pt[i][j+1]]
            if max(p[1] for p in q)<-1.3:continue
            for t in((0,1,2),(0,2,3)):
                V=[q[k] for k in t];n3=(Vector(V[1])-Vector(V[0])).cross(Vector(V[2])-Vector(V[0])).normalized();ro=abs(n3.y)<.62 or max(v[1] for v in V)<1;loin(V,[(0,1,2)],'sable' if ro else('vert','vertf','vert','vertc')[R.randrange(4)],vers=Vector((0,1,0)))
def maison(x,y,z,w,h,d,c,t='terre'):
    V=[(x+a*w/2,y+(h if b else -4),z+e*d/2) for b in(0,1) for a,e in((-1,-1),(1,-1),(1,1),(-1,1))];loin(V,BF[2:],c);g=.12*w;T=[(x+a*(w/2+g),y+h,z+e*(d/2+g)) for a,e in((-1,-1),(1,-1),(1,1),(-1,1))]+[(x-(w*.25 if w>d else 0),y+h+min(w,d)*.36,z-(d*.25 if d>=w else 0)),(x+(w*.25 if w>d else 0),y+h+min(w,d)*.36,z+(d*.25 if d>=w else 0))]
    loin(T,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)] if w>d else[(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)],t)
    for i in range(max(1,int(h/3))):
        for k in range(max(1,int(w/3))):
            u=(k+.5)/max(1,int(w/3))-.5;yy=y+1.2+i*3
            if yy+1.4<h+y:loin([(x+u*w-.45,yy,z+d/2+.06),(x+u*w+.45,yy,z+d/2+.06),(x+u*w+.45,yy+1.4,z+d/2+.06),(x+u*w-.45,yy+1.4,z+d/2+.06)],[(0,1,2,3)],'vitref',vers=Vector((0,0,1)));u2=(k+.5)/max(1,int(w/3))-.5;loin([(x+w/2+.06,yy,z+u2*d-.45),(x+w/2+.06,yy,z+u2*d+.45),(x+w/2+.06,yy+1.4,z+u2*d+.45),(x+w/2+.06,yy+1.4,z+u2*d-.45)],[(0,1,2,3)],'vitref',vers=Vector((1,0,0)))
def cypres(x,y,z,h):
    n=6;V=[(x+r*h*math.cos(6.283*i/n),y+k*h,z+r*h*math.sin(6.283*i/n)) for r,k in((.06,-.1),(.14,.25),(.09,.65)) for i in range(n)]+[(x,y+h,z)];loin(V,[(a*n+i,a*n+(i+1)%n,(a+1)*n+(i+1)%n,(a+1)*n+i) for a in range(2) for i in range(n)]+[(2*n+i,2*n+(i+1)%n,3*n) for i in range(n)],'vertf')
def boule(x,y,z,r):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=1,radius=r);loin([(x+v.co.x*R.uniform(.9,1.1),y+v.co.z*.8,z+v.co.y*R.uniform(.9,1.1)) for v in bm.verts],[tuple(v.index for v in f.verts) for f in bm.faces],R.choice(['vert','vertf','vertc']));bm.free()
L1=[(-150,-60,46,70,60,0),(-120,-150,36,80,55,.4),(-190,40,30,60,60,0),(-60,-190,24,90,45,0)];colline(L1,-300,40,-300,150,46,60,0)
L2=[(150,330,34,95,42,-.25),(255,300,20,80,34,-.2),(360,60,22,40,90,0)];colline(L2,20,440,-60,420,42,48,0)
def village(L,n,zone,seed,hm=(4,10)):
    r=random.Random(seed);pl=[]
    for _ in range(n*14):
        if len(pl)>=n:break
        x,z=r.uniform(*zone[0]),r.uniform(*zone[1]);y=haut_colline(x,z,L)-2.2
        if y<1 or any((x-a)**2+(z-b)**2<c for a,b,c in pl):continue
        w,d,h=r.uniform(6,11),r.uniform(6,10),r.uniform(*hm);pl.append((x,z,(w*1.05)**2*.9));maison(x,y,z,w,h,d,r.choice(['creme','ivoire','corail','sable','ivoire','creme','rosec' if r.random()<.2 else 'creme']),r.choice(['terre','terre','terref']))
        if r.random()<.55:cypres(x+w*.8,y-.5,z+r.uniform(-4,4),r.uniform(5,9))
        if r.random()<.8:boule(x+r.uniform(-9,9),y+.5,z+d*.9,r.uniform(1.5,3))
village(L1,120,((-190,20),(-200,95)),3);village(L2,46,((60,330),(230,345)),8,(4,8))
def citadelle(x,z,L,s=1):
    y=haut_colline(x,z,L)-3
    for a,b,w,h,d in((0,0,20,13,14),(-13,2,8,17,8),(13,-1,8,15,8),(0,6,30,8,3)):
        w,h,d=w*s,h*s,d*s;X,Z=x+a*s,z+b*s;loin([(X+p*w/2,y+(h if t else -8),Z+q*d/2) for t in(0,1) for p,q in((-1,-1),(1,-1),(1,1),(-1,1))],BF[1:],'sable')
        for i in range(int(w/2.4)):
            for e in(-1,1):cx=X-w/2+1.2+i*2.4;cz=Z+e*(d/2-.4);loin([(cx+p*.7,y+h+t*1.5,cz+q*.4) for t in(0,1) for p,q in((-1,-1),(1,-1),(1,1),(-1,1))],BF[1:],'sable')
citadelle(-150,-60,L1,1.2);citadelle(150,325,L2,1)
def clocher(x,z,L,h=22):
    y=haut_colline(x,z,L)-2.5;loin([(x+p*2.4,y+(h if t else -6),z+q*2.4) for t in(0,1) for p,q in((-1,-1),(1,-1),(1,1),(-1,1))],BF[1:],'ivoire');loin([(x+p*2.9,y+h,z+q*2.9) for p,q in((-1,-1),(1,-1),(1,1),(-1,1))]+[(x,y+h+6,z)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'terre')
    for v in(Vector((1,0,0)),Vector((0,0,1))):t=Vector((-v.z,0,v.x));o=Vector((x,y+h-5,z))+v*2.45;loin([tuple(o-t),tuple(o+t),tuple(o+t+Vector((0,3.2,0))),tuple(o-t+Vector((0,3.2,0)))],[(0,1,2,3)],'vitref',vers=v)
clocher(-88,-20,L1,20);clocher(-62,-105,L1,18);clocher(215,285,L2,16)
for i in range(24):                                                       # voiles au loin
    a=R.uniform(-.55,2.1);r=R.uniform(90,320);x,z=math.cos(a)*r,math.sin(a)*r
    if haut_colline(x,z,L2)>1:continue
    h=R.uniform(7,11);loin([(x,-.4,z),(x,h,z),(x-h*.45,.2,z+.4)],[(0,1,2)],'blanc',vers=Vector((-x,0,-z)));loin([(x+.3,-.4,z),(x+.3,h*.9,z),(x+h*.35,.2,z+.4)],[(0,1,2)],R.choice(['blanc','blanc','orange']),vers=Vector((-x,0,-z)));loin([(x-h*.4,-1.4,z),(x+h*.42,-1.4,z),(x+h*.5,-.5,z),(x-h*.45,-.5,z)],[(0,1,2,3)],'cobaltf',vers=Vector((-x,0,-z)))
# ================= sortie =================
tot=0
for (m,lm),b in G.items():
    n=m+('_c' if lm else '');me=bpy.data.meshes.new(n);b.to_mesh(me);o=bpy.data.objects.new(n,me);S.collection.objects.link(o);t=sum(len(p.vertices)-2 for p in me.polygons);tot+=t;print(n,'triangles',t)
    ma=bpy.data.materials.new(n);ma.use_nodes=True;nt=ma.node_tree;bs=nt.nodes['Principled BSDF'];at=nt.nodes.new('ShaderNodeVertexColor');at.layer_name='Col';bs.inputs['Roughness'].default_value=.45 if m=='lisse' else .85;me.materials.append(ma)
    if m in('pave','pierre','peint'):
        im=nt.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(f"/tmp/mar/{'stuc' if m=='peint' else m}.png",check_existing=True);uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='UVMap';nt.links.new(uv.outputs[0],im.inputs[0]);mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;nt.links.new(im.outputs[0],mx.inputs[6]);nt.links.new(at.outputs[0],mx.inputs[7]);nt.links.new(mx.outputs[2],bs.inputs['Base Color'])
    elif m=='loin':e=nt.nodes.new('ShaderNodeEmission');nt.links.new(at.outputs[0],e.inputs[0]);nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0])
    else:nt.links.new(at.outputs[0],bs.inputs['Base Color'])
    if m=='verre':bs.inputs['Alpha'].default_value=.08
    o['m']=m;o['lm']=int(lm)
print('total',tot)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;nt=w.node_tree;e=nt.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load('/tmp/mar/ciel.png');nt.links.new(e.outputs[0],nt.nodes['Background'].inputs[0]);nt.nodes['Background'].inputs[1].default_value=.95
l=bpy.data.lights.new('s','SUN');l.energy=4.2;l.angle=.01;l.color=(1,.91,.76);so=bpy.data.objects.new('s',l);so.rotation_euler=Vector((.55,-.42,.72)).to_track_quat('Z','Y').to_euler();S.collection.objects.link(so)
me=bpy.data.meshes.new('eau');me.from_pydata([(-900,-900,-1.5),(900,-900,-1.5),(900,900,-1.5),(-900,900,-1.5)],[],[(0,1,2,3)]);o=bpy.data.objects.new('eau_blender',me);S.collection.objects.link(o);ma=bpy.data.materials.new('eau');ma.use_nodes=True;ma.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*C['mer'],1);me.materials.append(ma)
bpy.ops.wm.save_as_mainfile(filepath='/tmp/mar/marina.blend')

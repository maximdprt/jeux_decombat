"""Armes v2 : relief sculpté d'après la planche (épaisseur réelle, canons ronds) + pièces modélisées (viseur, anneaux, cristal, culasse, chargeur).
Repère : origine au creux de la main droite, canon -Z, haut +Y, flanc gauche -X. python3 arme.py Fusil_Cerisier"""
import numpy as np,cv2,sys,os,json,pickle
from scipy import ndimage as ndi
from scipy.spatial import cKDTree,Delaunay
from atelier import normales,lofte,tube,joint,tri,courbe,lisse,tresse,lap
from glb import glb
SK='/home/claude/reyn_assets/REYN/Skins/'; HD='/home/claude/work/libre/hd/'; O='/home/claude/jeux_decombat/public/assets/v2'
TW,TH=2048,1024
# famille : s m/px, g prise (px), T demi-épaisseurs par zone, seuil d'arrondi
FAM={
 'Fusil':dict(L=1.0,T=[(0,250,.03),(250,470,.021),(470,800,.026),(800,1000,.0165),(1000,1300,.0205)],c=.62),
 'Pompe':dict(L=.64,T=[(0,520,.06),(520,760,.036),(760,850,.02),(850,1300,.02)],c=.7),
 'Sniper':dict(L=1.34,T=[(0,600,.03),(600,900,.021),(900,1300,.0185)],c=.62),
 'Pistolet':dict(L=.262,T=[(0,680,.0142),(680,1100,.0152)],c=.5),
 'Couteaux':dict(L=.46,T=[(0,640,.0065),(640,1100,.013)],c=.9)}
C=json.load(open('armes_px.json')) # repères par finition
GOLD=(214,158,84);NOIR=(38,36,42)
def charge(n):
    im=cv2.imread(SK+n+'.png',-1); hd=HD+n+'.png'; big=cv2.imread(hd,-1) if os.path.exists(hd) else cv2.resize(im,None,fx=4,fy=4,interpolation=cv2.INTER_LANCZOS4); return im,big
def relief(M,im,s,fam,pas,emb,dômes=(),ov=(),fins=()):
    """maillage fermé d'après un masque ; renvoie V(px,py,x m) + F"""
    lt,kt=ndi.label(~M); zt=ndi.sum(~M,lt,range(1,kt+1)); M=M|np.isin(lt,1+np.nonzero(zt<90)[0]); h,w=M.shape
    U=cv2.resize(M.astype('uint8')*255,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); U=cv2.GaussianBlur(U,(0,0),1.6)>127
    D=cv2.distanceTransform(U.astype('uint8'),cv2.DIST_L2,5)/2*s; k=int(.05/s*2)|1; R=ndi.maximum_filter(D,size=min(k,121)); R=cv2.GaussianBlur(R.astype(np.float32),(0,0),6/ (1 if s<.0006 else .7))
    xs=np.arange(w*2)/2; Z=np.zeros(w*2); 
    for a,b,t in FAM[fam]['T']: Z[(xs>=a)&(xs<b)]=t
    Z=ndi.gaussian_filter1d(Z,14); Z2=np.tile(Z[None],(h*2,1)).astype(np.float32); 
    for q,t in fins: mk=np.zeros(Z2.shape,'uint8'); cv2.fillPoly(mk,[np.int32(np.array(q)*2)],1); a_=cv2.GaussianBlur(mk.astype(np.float32),(0,0),5); Z2=Z2*(1-a_)+np.minimum(Z2,t)*a_
    T=np.minimum(R,Z2); full=np.clip((Z2-R)/(Z2*.25),0,1); c=T*(FAM[fam]['c']+(1-FAM[fam]['c'])*full); e=np.clip(D/np.maximum(c,1e-5),0,1); E=T*np.sqrt(np.maximum(0,1-(1-e)**2))
    if ov:
        yy0,xx0=np.mgrid[0:h*2,0:w*2]/2.; ys_,rc,xc=ov; Ec=np.zeros_like(E)
        for q in ys_: Ec=np.maximum(Ec,s*np.sqrt(np.maximum(0,rc**2-(yy0-q)**2)))
        kz=np.clip((xc-xx0)/18,0,1); E=np.where(U,E*(1-kz)+np.maximum(Ec,.0015)*kz,E)*np.clip(D/(1.5*s),0,1)**.5
    E=E+emb*np.clip(D/(3*s),0,1)
    yy,xx=np.mgrid[0:h*2,0:w*2]/2.
    for (cx,cy,r,a) in dômes: q=1-((xx-cx)**2+(yy-cy)**2)/r**2; E=np.where(q>0,np.maximum(E,a*s*r*np.sqrt(np.maximum(q,0))+T*.55),E)
    ct,hi=cv2.findContours(U.astype('uint8'),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); B=[]
    for q in ct:
        if len(q)<24: continue
        q=q[:,0].astype(float)/2; q=np.stack([ndi.gaussian_filter1d(q[:,i],2.5,mode='wrap') for i in(0,1)],1); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([q,q[:1]]),axis=0),axis=1))]; m=max(8,int(d[-1]/pas)); t=np.linspace(0,d[-1],m,endpoint=False); Q=np.vstack([q,q[:1]]); B.append(np.stack([np.interp(t,d,Q[:,i]) for i in(0,1)],1))
    B=np.vstack(B); gx,gy=np.meshgrid(np.arange(0,w,pas),np.arange(0,h,pas*.866)); gx=gx+(np.arange(gx.shape[0])%2)[:,None]*pas/2; G=np.stack([gx.ravel(),gy.ravel()],1); G=G[(G[:,0]<w-1)&(G[:,1]<h-1)]; ins=D[(G[:,1]*2).astype(int),(G[:,0]*2).astype(int)]/s
    ring=G[ins>pas*.75]; A=np.vstack([B,ring]); Tt=Delaunay(A).simplices; cc=A[Tt].mean(1); ok=U[np.clip((cc[:,1]*2).astype(int),0,h*2-1),np.clip((cc[:,0]*2).astype(int),0,w*2-1)]; Tt=Tt[ok]; q=A[Tt]; ar=(q[:,1,0]-q[:,0,0])*(q[:,2,1]-q[:,0,1])-(q[:,1,1]-q[:,0,1])*(q[:,2,0]-q[:,0,0]); Tt=Tt[np.abs(ar)>1e-3]; ar=ar[np.abs(ar)>1e-3]; Tt[ar<0]=Tt[ar<0][:,::-1]
    nb=len(B); ep=ndi.map_coordinates(E,[A[:,1]*2,A[:,0]*2],order=1); ep[:nb]=0; n=len(A)
    V=np.vstack([np.column_stack([A,-ep]),np.column_stack([A[nb:],ep[nb:]])]); mp=np.r_[np.arange(nb),np.arange(n,n+n-nb)]; F2=mp[Tt][:,::-1]; return V,np.vstack([Tt,F2]),E
def masque_principal(im,ex,seuil=150,garde=1,inc=None):
    a=im[...,3]>seuil; 
    if inc: q=np.zeros(a.shape,'uint8'); cv2.fillPoly(q,[np.int32(inc)],1); L=im[...,:3].max(2); xx=np.arange(a.shape[1])[None]; a=(q>0)&(im[...,3]>90)&((L>105)|((xx>600)&(L>60))|bool(seuil==1)); a=ndi.binary_closing(a,iterations=3)
    for p in ex: q=np.zeros(a.shape,'uint8'); cv2.fillPoly(q,[np.int32(p)],1); a&=q==0
    a=ndi.binary_opening(a,iterations=1); l,k=ndi.label(a); 
    if k>1: z=ndi.sum(a,l,range(1,k+1)); a=l==(1+np.argmax(z))
    return a
def decime(V,F,uv,N_,cible):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new('m'); me.from_pydata(V.tolist(),[],F.tolist()); l=me.uv_layers.new(name='UV'); vi=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',vi); l.data.foreach_set('uv',uv[vi].astype('f').ravel()); o=bpy.data.objects.new('m',me); bpy.context.scene.collection.objects.link(o)
    if len(F)>cible: m=o.modifiers.new('d','DECIMATE'); m.ratio=cible/len(F)
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); X=np.zeros(len(e.vertices)*3);e.vertices.foreach_get('co',X);X=X.reshape(-1,3); T=np.zeros(len(e.loop_triangles)*3,int);e.loop_triangles.foreach_get('vertices',T);L=np.zeros(len(e.loop_triangles)*3,int);e.loop_triangles.foreach_get('loops',L); U=np.zeros(len(e.loops)*2);e.uv_layers[0].data.foreach_get('uv',U);U=U.reshape(-1,2)[L]
    key=np.column_stack([T,np.round(U*8192).astype(int)]); u,i,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); return X[T[i]],inv.reshape(-1,3),U[i]
class Arme:
    def __init__(s,n):
        s.n=n; s.fam,s.fin=n.split('_'); s.c=C[n]; s.im,s.big=charge(n); s.h,s.w=s.im.shape[:2]; x0,x1=s.c['x']; s.s=FAM[s.fam]['L']/(x1-x0); s.P={}; s.g=s.c['g']; s.sw=[]; s.ks=TW/s.w
        s.tex=np.zeros((TH,TW,3),np.float32); s.met=np.zeros((TH,TW),np.float32); s.rug=np.full((TH,TW),.45,np.float32); s.emi=np.zeros((TH,TW),np.float32); s.hh=int(s.h*s.ks); s.peins()
    def p3(s,x,y,X=0): return np.array([X,(s.g[1]-y)*s.s,(x-s.g[0])*s.s])
    def peins(s):
        a=cv2.resize(s.big,(TW,s.hh),interpolation=cv2.INTER_AREA); m=a[...,3]>200; m=ndi.binary_erosion(m,iterations=2); _,(iy,ix)=ndi.distance_transform_edt(~m,return_indices=True); c=a[iy,ix][...,:3]; s.tex[:s.hh]=c
        hsv=cv2.cvtColor(c,cv2.COLOR_BGR2HSV).astype(float); H,S,Vv=hsv[...,0]*2,hsv[...,1]/255,hsv[...,2]/255; f=s.fin
        or_=np.clip((S-.32)/.15,0,1)*((H>24)&(H<54)); gris=np.clip((.24-S)/.1,0,1)*(Vv>.18)
        met=or_.copy(); rug=np.where(or_>.4,.3,.38)
        gl={'Cerisier':((H>300)|(H<8))&(S>.45)&(Vv>.86),'Neon':(H>165)&(H<200)&(S>.45)&(Vv>.62),'Magma':((H<48))&(S>.6)&(Vv>.72),'Nebuleuse':(H>235)&(H<310)&(S>.35)&(Vv>.68),'Papillon':((H>280)&(H<350))&(S>.3)&(Vv>.8),'Acier':(H>180)&(H<225)&(S>.45)&(Vv>.75),'Griffe':(H<48)&(S>.6)&(Vv>.72),'Faucheuse':(H>90)&(H<180)&(S>.45)&(Vv>.62)}.get(f)
        if f in('Neon','Nebuleuse','Acier','Faucheuse','Griffe'): met=np.maximum(met,gris*.9); rug=np.where(gris>.5,.34,rug)
        if f=='Magma': rug=np.where(Vv<.45,.72,rug)
        e=cv2.GaussianBlur((gl).astype(np.float32),(0,0),2)
        if s.fam!='Couteaux' and f=='Cerisier':
            z=np.zeros_like(e); 
            for q in s.c.get('glow',[]): cv2.fillPoly(z,[np.int32(np.array(q)*s.ks)],1.)
            e=e*z
        s.met[:s.hh]=met; s.rug[:s.hh]=rug; s.emi[:s.hh]=np.clip(e,0,1)*.9; s.ndef=len(s.sw)
        L=cv2.cvtColor(s.big[...,:3],cv2.COLOR_BGR2GRAY).astype(np.float32); L=cv2.resize(L,(s.w*2,s.h*2),interpolation=cv2.INTER_AREA); g=lambda q:cv2.GaussianBlur(L,(0,0),q); og=cv2.resize(or_.astype(np.float32),(s.w*2,s.h*2)); s.emb=(np.clip((g(1.5)-g(12))/90,-1,.8)*.0011+cv2.GaussianBlur(og,(0,0),2)*.0011)*(1 if s.fam!='Couteaux' else .5)
    def pastille(s,rgb,met=0,rug=.5,emi=0,motif=None):
        i=len(s.sw); s.sw.append(1); W=128; x=(i%16)*W; y=TH-W*(1+i//16); q=np.tile(np.array(rgb[::-1],np.float32),(W,W,1)); yy,xx=np.mgrid[0:W,0:W]/W
        if motif=='brosse': q*=(1+.10*(ndi.gaussian_filter(np.random.default_rng(i).random((W,W)),(0,9))-.5)*6)[...,None]
        if motif=='cristal': q*=(.75+.5*yy)[...,None]
        s.tex[y:y+W,x:x+W]=np.clip(q,0,255); s.met[y:y+W,x:x+W]=met; s.rug[y:y+W,x:x+W]=rug; s.emi[y:y+W,x:x+W]=emi; return (x/TW+.012,y/TH+.022,W/TW-.024,W/TH-.044)
    def pose(s,nd,V,F,p,uv=None):
        V=np.asarray(V,float);F=tri(F); 
        if uv is None: # projection douce dans la pastille
            q=V-V.min(0); q=q/(q.max()+1e-9); uv=np.stack([q[:,2],q[:,1]],1)
        s.P.setdefault(nd,[]).append((V,F,np.stack([p[0]+p[2]*uv[:,0],p[1]+p[3]*uv[:,1]],1)))
    def art(s,nd,M,pas=2.3,cible=22000,**k):
        V,F,E=relief(M,s.im,s.s,s.fam,pas,s.emb,s.c.get('domes',()),(s.c['canons'],s.c['rc'],s.c['cyl']) if 'cyl' in s.c else (),s.c.get('fin',())); uv=np.stack([V[:,0]*s.ks/TW,V[:,1]*s.ks/TH],1); X=np.stack([V[:,2],(s.g[1]-V[:,1])*s.s,(V[:,0]-s.g[0])*s.s],1); X,F,uv=decime(X,F,uv,None,cible); N=normales(X,F)
        if (np.einsum('ij,ij->i',np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]]),X[F].mean(1)*[1,0,0])).sum()<0: F=F[:,::-1]
        s.P.setdefault(nd,[]).append((X,F,uv)); s.E=np.maximum(E,s.E) if hasattr(s,'E') else E; return X
    def fini(s,noeuds,pivots={}):
        H=cv2.GaussianBlur(cv2.cvtColor(s.tex.astype('uint8'),cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1.0); H=H-cv2.GaussianBlur(H,(0,0),7); H=np.clip(H,-40,40)/255; gx=cv2.Sobel(H,cv2.CV_32F,1,0);gy=cv2.Sobel(H,cv2.CV_32F,0,1); H*=1; r=np.random.default_rng(2); mic=ndi.gaussian_filter(r.random((TH,TW)),(.7,.7))-.5; k=1.7; n=np.dstack([-gx*k,gy*k,np.ones_like(H)]); n/=np.linalg.norm(n,axis=2)[...,None]
        rug=np.clip(s.rug+mic*.22+ (ndi.gaussian_filter(r.random((TH,TW)),9)-.5)*1.2,.12,.95); cav=np.clip(1+cv2.GaussianBlur(H,(0,0),1)*1.2,.6,1)
        w=lambda k_,i,q:cv2.imwrite(f'{O}/{s.n}_{k_}.webp',np.clip(i,0,255).astype('uint8'),[cv2.IMWRITE_WEBP_QUALITY,q]); w('c',s.tex,88); w('orm',np.dstack([s.met,rug,cav])*255,82); w('n',((n*.5+.5)*255)[...,::-1],86); w('e',cv2.resize(s.tex*s.emi[...,None],(TW//2,TH//2),interpolation=cv2.INTER_AREA),80)
        ms=[];lo=[]
        for nd,L in s.P.items():
            V=[];F=[];U=[];k=0
            for v,f,u in L: V.append(v);F.append(f+k);U.append(u);k+=len(v)
            V=np.vstack(V);F=np.vstack(F);U=np.vstack(U); pv=np.array(pivots.get(nd,(0,0,0)),float)
            # normales lissées par position
            q,inv=np.unique(np.round(V*2e4).astype(int),axis=0,return_inverse=True); inv=inv.ravel(); n0=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); A=np.zeros((len(q),3)); 
            for i in range(3): np.add.at(A,inv[F[:,i]],n0)
            N=A[inv]; ms.append(dict(nom=nd,V=V-pv,N=N,F=F,uv=U,mat='arme',t=pv))
            X,G,U2=decime(V,F,U,None,max(300,int(len(F)*.2))); lo.append(dict(nom=nd,V=X-pv,N=normales(X,G),F=G,uv=U2,mat='arme',t=pv))
        a=glb(f'{O}/{s.n}.glb',ms,None,noeuds); b=glb(f'{O}/{s.n}_l.glb',lo,None,noeuds); print(s.n,'triangles',a,'loin',b); pickle.dump(dict(E=s.Es if hasattr(s,'Es') else s.E,s=s.s,g=s.g,c=s.c,noeuds=noeuds),open(f'arme_{s.n}.pkl','wb'))
def tore(c,R,r,ax='z',n=64,m=10,sec=None,a0=0,a1=2*np.pi):
    a=np.linspace(a0,a1,n); o=np.zeros(n); q={'z':np.stack([R*np.cos(a),R*np.sin(a),o],1),'y':np.stack([R*np.cos(a),o,R*np.sin(a)],1),'x':np.stack([o,R*np.cos(a),R*np.sin(a)],1)}[ax]; V,F=tube(np.asarray(c)+q,r,m,a1-a0<6.2,sec=sec); return V,orient(V,F)
def orient(V,F):
    T=tri(F); v=np.einsum('ij,ij->i',V[T[:,0]]-V.mean(0),np.cross(V[T[:,1]]-V.mean(0),V[T[:,2]]-V.mean(0))).sum(); return T if v>0 else T[:,::-1]
def tour(prof,c,n=40,ax='z'):
    """révolution : (z,r)"""
    a=np.arange(n)/n*2*np.pi; L=np.array([np.stack([r*np.cos(a),r*np.sin(a),np.full(n,z)],1) for z,r in prof]); V,F=lofte(L); V=V+np.asarray(c); return V,orient(V,F)
def sphere(c,r,n=28,m=18):
    t=np.linspace(0,np.pi,m); return tour([(-r*np.cos(x),max(r*np.sin(x),1e-5)) for x in t],c,n)
def boite(c,t,b=.0012):
    import bpy,bmesh
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.); 
    for v in bm.verts: v.co=[v.co[i]*t[i] for i in range(3)]
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(b,min(t)*.3),segments=2,profile=.6,affect='EDGES'); bmesh.ops.triangulate(bm,faces=bm.faces[:]); bm.verts.index_update(); V=np.array([v.co[:] for v in bm.verts])+np.asarray(c); F=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); return V,orient(V,F)
LUM={'Cerisier':(255,120,190),'Magma':(255,118,30),'Nebuleuse':(180,110,255),'Neon':(60,245,250)}; TRIM={'Cerisier':GOLD,'Magma':(196,120,58),'Nebuleuse':(196,190,206),'Neon':(176,184,196)}
def construit(n):
    A=Arme(n); f=A.fam; P=A.p3; s=A.s; c=A.c; lum=LUM.get(A.fin,(255,255,255)); tr=TRIM.get(A.fin,GOLD); tr2=A.pastille(tr,1,.28,0,'brosse'); noir=A.pastille((34,33,38),.6,.45,0,'brosse'); caou=A.pastille((26,25,28),0,.86); glo=A.pastille(lum,0,.25,1.,'cristal'); verre=A.pastille(tuple(int(x*.55+255*.0) for x in lum),0,.06,.55,'cristal'); point=A.pastille((255,70,60),0,.3,1.); M=masque_principal(A.im,c.get('ex',[]),seuil=1 if A.fin in('Faucheuse','Griffe') else 150,inc=c.get('inc')); nd={}
    if f in('Fusil','Sniper','Pompe'):
        M0=M
        A.art('corps',M,2.3,20000)
        by=c['canon']; mx=c['x'][0]
    if f=='Fusil':
        r=c['rm']*s; z0=P(c['anneau'],by)
        A.pose('corps',*tour([(-.075,1e-4),(-.052,r*.10),(-.012,r*.20),(.02,r*.14),(.05,r*.12)],P(c['anneau'],by),6),glo)
        A.pose('corps',*tore(z0,r*.86,r*.085,'z',56,8,(1.,1.7)),tr2)
        for k in range(3): a=k*2.094+.5; A.pose('corps',*orientee(tube([z0+[np.cos(a)*r*.84,np.sin(a)*r*.84,0],z0+[np.cos(a)*r*.3,np.sin(a)*r*.3,.045]],r*.05,6)),tr2)
        ox,oy,orr=c['orbe']; O_=P(ox,oy); 
        for sg in(-1,1): A.pose('corps',*tore(O_+[sg*.0275,0,0],orr*s*1.05,.0048,'x',56,10),tr2)
        # rail et mire
        ty=c['haut']; zt=P(c['mire'],ty); hs=(c['socle']-ty)*s
        for dz in(-.022,.022): A.pose('corps',*boite(zt+[0,-hs/2,dz],(.013,hs,.014)),noir)
        A.pose('corps',*boite(P(c['mire'],ty)+[0,.004,0],(.018,.008,.078)),noir)
        for i in range(5): A.pose('corps',*boite(P(c['mire'],ty)+[0,.0095,-.03+i*.015],(.023,.0045,.0075),.0008),noir)
        w=zt+[0,.0395,.0]; A.pose('corps',*boite(zt+[0,.0165,0],(.026,.010,.05)),noir); viseur(A,w,.0205,.0165,tr2,noir,verre,point); nd['mire']=w
        # cellule d'énergie amovible = chargeur
        m=P(*c['cell']); A.pose('chargeur',*sphere(m,.0215),glo); A.pose('chargeur',*tore(m,.031,.0024,'y',48,8,(1.7,1)),tr2)
        for a in(0,1.57,3.14,4.71): A.pose('chargeur',*orientee(tube([m+[np.cos(a)*.030,0,np.sin(a)*.030],m+[np.cos(a)*.021,.018,np.sin(a)*.021],m+[np.cos(a)*.010,.030,np.sin(a)*.010]],.0024,6)),tr2)
        A.pose('chargeur',*tour([(-.012,.013),(-.008,.0145),(.006,.0145),(.010,.012),(.0101,1e-4)],(0,0,0),20),noir); V,F,u=A.P['chargeur'][-1]; V=V[:,[0,2,1]]*[1,1,-1]; A.P['chargeur'][-1]=(V+m+[0,.038,0],orient(V,F),u); nd['prise_chargeur']=m
        nd.update(bouche=P(c['anneau'],by)+[0,0,-.06],soutien=P(c['soutien'],by),detente=P(*c['det'])); piv={'chargeur':m}
    if f=='Pompe':
        for y in c['canons']:
            z=P(c['x'][0]+4,y); R=c['rc']*s; A.pose('corps',*tore(z,R*.93,R*.11,'z',48,10,(1,1.5)),tr2); A.pose('corps',*tour([(-.001,R*.84),(.03,R*.7),(.031,1e-4)],z,40),glo)
        x0,x1=c['pompe']; ym=np.mean(c['canons']); hh=(abs(c['canons'][1]-c['canons'][0])/2+c['rc'])*s; n_=18; L=[]; a=np.linspace(0,2*np.pi,48,endpoint=False); se=lambda q,e:np.sign(q)*np.abs(q)**e; zs=np.linspace((x0-A.g[0])*s,(x1-A.g[0])*s,2*n_)
        for i,z in enumerate(zs): b=.0035+.0035*(i%4 in(1,2)); L.append(np.stack([(c['rc']*s+b+.002)*se(np.cos(a),.75),(A.g[1]-ym)*s+(hh+b)*se(np.sin(a),.75),np.full(48,z)],1))
        L=[L[0]*[.86,1,1]+[0,(A.g[1]-ym)*s*0,0]]+L+[L[-1]*[.86,1,1]]; V,F=lofte(np.array(L)); A.pose('pompe',V,orient(V,F),noir)
        for z in(zs[0],zs[-1]): q=np.stack([(c['rc']*s+.0075)*se(np.cos(a),.75),(A.g[1]-ym)*s+(hh+.0055)*se(np.sin(a),.75),np.full(48,z)],1); V,F=tube(np.vstack([q,q[:1]]),.0032,8,False); A.pose('pompe',V,orient(V,F),tr2)
        ty=c['haut']; k=P(c['mire'],ty); hs=(c.get('socle',ty+8)-ty)*s; A.pose('corps',*boite(k+[0,-hs/2,0],(.010,hs,.05)),noir); A.pose('corps',*boite(k+[0,.002,0],(.012,.008,.10)),noir); A.pose('corps',*sphere(k+[0,.011,-.045],.0036),glo); 
        cr=P(*c['cristal']); A.pose('corps',*tour2([(0,.011),(.014,.0135),(.040,1e-4)],cr,6),glo); A.pose('corps',*tore(cr+[0,.004,0],.017,.002,'y',40,8),tr2)
        nd.update(mire=k+[0,.016,0],bouche=P(c['x'][0],ym)+[0,0,-.02],soutien=P((x0+x1)/2,ym),detente=P(*c['det'])); piv={}
    if f=='Sniper':
        x0,x1,y0,rg,rp=c['lunette']; L=(x1-x0)*s; o=P(x0,y0); R,r=rg*s,rp*s; prof=[(0,R*.86),(.0,R*1.0),(.012,R*1.03),(.02,R*.97),(L*.30,R*.82),(L*.42,r*1.02),(L*.52,r),(L*.80,r),(L*.82,r*1.12),(L*.93,r*1.16),(L*.955,r*1.05),(L,r*1.0),(L+.0005,r*.8)]
        V,F=tour(prof,o,48); corps_l=A.pastille({'Cerisier':(232,214,208),'Magma':(52,44,46),'Nebuleuse':(92,70,140),'Neon':(70,78,88)}[A.fin],.2,.4); U_=np.stack([(V[:,2]/s+A.g[0])*A.ks/TW,(A.g[1]-((V[:,1]-o[1])*.93+o[1])/s)*A.ks/TH],1); A.P.setdefault('corps',[]).append((V,tri(F),U_))
        for q,k_ in((.004,R*1.02),(.018,R*.99),(L*.42,r*1.08),(L*.56,r*1.05),(L*.80,r*1.12),(L*.95,r*1.16)): A.pose('corps',*tore(o+[0,0,q],k_,.0028,'z',44,8),tr2)
        A.pose('corps',*tour([(.004,R*.86),(.006,1e-4)],o,40),verre); A.pose('corps',*tour([(L-.004,1e-4),(L-.003,r*.82)],o,32),verre); A.pose('corps',*tour2([(0,.011),(.004,.012),(.016,.0115),(.0165,1e-4)],o+[0,r,L*.63],20),tr2); V,F=tour2([(0,.010),(.014,.0105),(.0145,1e-4)],(0,0,0),20); A.pose('corps',V[:,[1,0,2]]+o+[r,0,L*.63],orient(V[:,[1,0,2]],F),tr2)
        yt=c['haut']; 
        for q in(.50,.74): z=o+[0,0,L*q]; hgt=(z[1]-P(0,yt)[1]); A.pose('corps',*boite(z-[0,hgt/2,0],(.016,hgt,.018)),noir); A.pose('corps',*tore(z,r*1.12,.004,'z',36,8,(1,2.)),noir)
        ox,oy,orr=c['orbe']; O_=P(ox,oy); A.pose('corps',*sphere(O_,orr*s*.98),glo); 
        for ax_,k_ in(('z',1.28),): A.pose('corps',*tore(O_,orr*s*k_,.0032,ax_,56,8,(1,2.)),tr2)
        for xx,rr in c['anneaux']: A.pose('corps',*tore(P(xx,by),rr*s,.0036,'z',56,8,(1,2.2)),tr2)
        m=P(*c['cell']); A.pose('chargeur',*boite(m+[0,.012,0],(.022,.05,.062),.003),noir); A.pose('chargeur',*boite(m+[0,-.016,0],(.026,.009,.068),.002),tr2); A.pose('chargeur',*boite(m+[0,.008,0],(.0232,.02,.036),.002),glo)
        b=P(c['verrou'],c['haut']+14); V,F=joint([(lambda q:(q[0],tri(q[1])))(tube([b+[.012,0,0],b+[.030,-.004,.003],b+[.044,-.016,.008]],.0042,10)),sphere(b+[.047,-.019,.009],.0085,20,12)]); A.pose('culasse',V,orient(V,F),tr2)
        nd.update(mire=o+[0,0,L],bouche=P(c['x'][0],by),soutien=P(c['soutien'],by),detente=P(*c['det']),prise_chargeur=m,verrou=b+[.047,-.019,.009]); piv={'chargeur':m,'culasse':b}
    if f=='Pistolet':
        S=np.zeros(M.shape,'uint8'); cv2.fillPoly(S,[np.int32(c['culasse'])],1); cul=M&(S>0); cor=M&(S==0); 
        A.art('culasse',cul,1.9,9000); X=A.P['culasse'][-1][0]; X[:,0]*=1.0
        A.art('corps',cor,1.9,13000)
        y0=c['canon']; b=P(c['x'][0]+4,y0); A.pose('corps',*tour([(-.010,.0062),(-.0098,.0088),(0,.0088),(.13,.0085)],b,28),tr2); A.pose('corps',*tour([(-.0097,.0060),(.012,.0048),(.0121,1e-4)],b,20),noir)
        hy=c['haut']; hs=(c['socle']-hy)*s; q0,q1=P(c['mires'][0],hy),P(c['mires'][1],hy); A.pose('culasse',*boite(q0+[0,.0028,0],(.0036,.0062,.009),.0005),noir); A.pose('culasse',*sphere(q0+[0,.0042,.0046],.0011,10,8),glo)
        for sg in(-1,1): A.pose('culasse',*boite(q1+[sg*.0062,.0028,0],(.0062,.0068,.010),.0006),noir); A.pose('culasse',*sphere(q1+[sg*.0062,.0042,.0052],.0010,10,8),glo)
        pass
        A.pose('culasse',*boite(q0-[0,hs/2,0],(.0034,hs+.002,.012),.0004),noir); A.pose('culasse',*boite(q1-[0,hs/2,0],(.016,hs+.002,.012),.0006),noir)
        # chargeur dans la poignée
        a,b_=P(*c['mag'][0]),P(*c['mag'][1]); d=b_-a; L=np.linalg.norm(d); V,F=boite((0,0,0),(.0165,L,.030),.002); ang=np.arctan2(d[2],-d[1]); ca,sa=np.cos(ang),np.sin(ang); Rx=np.array([[1,0,0],[0,ca,sa],[0,-sa,ca]]); V=V@Rx+(a+b_)/2; A.pose('chargeur',V,F,noir); V,F=boite((0,0,0),(.0285,.0075,.044),.002); A.pose('chargeur',V@Rx+b_,F,tr2)
        nd.update(mire=(q0*.0+q1)+[0,.0062,0],mire2=q0+[0,.0062,0],bouche=P(c['x'][0],y0)+[0,0,-.012],soutien=P(*c['g'])+[-.012,-.035,-.03],detente=P(*c['det']),prise_chargeur=b_); piv={'chargeur':b_}
    if f=='Couteaux':
        A.art('corps',M,2.0,14000); nd.update(bouche=P(c['x'][0],c['canon'])); piv={}
    if c.get('fleurs'):
        pe=A.pastille((255,255,255),0,.55); x0,y0=int(pe[0]*TW),int(pe[1]*TH); g=np.linspace(0,1,128)[:,None]; q=np.array([112,72,206.])*(1-g)**1.7+np.array([196,176,250.])*(1-(1-g)**1.7); i=len(A.sw)-1; W_=128; A.tex[TH-W_*(1+i//16):TH-W_*(i//16),(i%16)*W_:(i%16+1)*W_]=q[:,None]; co=A.pastille((240,190,120),.6,.4)
        for x,y,r in c['fleurs']:
            pp=P(x,y); e=float(ndi.map_coordinates(A.E,[[y*2],[x*2]],order=1)[0])
            for sg in(-1,1): fl3(A,pp+[sg*(e*.9),0,0],np.array([sg*1.,.28,.12]),r*s*1.05,(x*.37+sg)%6,pe,co)
    A.fini(nd,piv)
def fl3(A,c,no,r,tour,pe,co):
    no=no/np.linalg.norm(no); a=np.cross(no,[.2,1,.1]);a/=np.linalg.norm(a);b=np.cross(no,a)
    for i in range(5):
        g=tour+i*2*np.pi/5; d=a*np.cos(g)+b*np.sin(g); l=np.cross(no,d); u=np.linspace(.08,1,6)[:,None];v=np.linspace(-1,1,6)[None]; pr=np.interp(u,[0,.25,.55,.8,1],[.12,.3,.44,.4,.17]); ent=-.1*np.exp(-(v*3)**2)*(u>.95)
        Q=c+((u+ent)[...,None]*d+(v*pr)[...,None]*l)*r+((.10+.42*u**2+.3*v**2*pr)[...,None]*no)*r*.8; V,F=lofte(Q,False); T=tri(F); n=len(V); uv=np.stack([(np.ones_like(u)*(v*.5+.5)).ravel(),(u*np.ones_like(v)).ravel()],1); V2=V-no*r*.02; A.pose('corps',np.vstack([V,V2]),np.vstack([T,T[:,::-1]+n]),pe,np.vstack([uv,uv]))
    for i in range(6): g=i*1.047+tour; d=a*np.cos(g)+b*np.sin(g); V,F=tube([c+no*r*.1,c+no*r*.42+d*r*.12,c+no*r*.55+d*r*.24],[.035*r,.03*r,.06*r],5); A.pose('corps',V,orient(V,F),co)
def orientee(q): V,F=q; return V,orient(V,F)
def tour2(prof,c,n):
    V,F=tour(prof,(0,0,0),n); V=np.stack([V[:,0],V[:,2],-V[:,1]],1); return V+np.asarray(c),orient(V,F)
def viseur(A,w,rx,ry,tr2,noir,verre,point):
    a=np.linspace(0,2*np.pi,49); q=np.stack([rx*np.sign(np.cos(a))*np.abs(np.cos(a))**.6,ry*np.sign(np.sin(a))*np.abs(np.sin(a))**.6,0*a],1); L=[]
    for z,k in((-.016,1.0),(-.016,1.13),(-.013,1.17),(.013,1.17),(.016,1.13),(.016,1.0),(-.016,1.0)): L.append(w+q[:-1]*[k,k,1]+[0,0,z])
    V,F=lofte(np.array(L)); T=tri(F); A.pose('corps',V,T if orient(V,F) is T else orient(V,F),noir); 
if __name__=='__main__':
    os.makedirs(O,exist_ok=True)
    for n in sys.argv[1:]: construit(n)

"""Outils communs : pièces de vêtement, projection des planches, dépliage, textures, export Blender."""
import numpy as np,cv2,scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
from scipy import ndimage as ndi
from corps import *
from raster import zbuf,uvraster
VUES=('Face','Dos','Vers-gauche','Vers-droite')
AX={'Face':(0,1,2,1,1),'Dos':(0,1,2,-1,-1),'Vers-gauche':(2,1,0,-1,1),'Vers-droite':(2,1,0,1,-1)}
DIR={'Face':(0,0,1),'Dos':(0,0,-1),'Vers-gauche':(1,0,0),'Vers-droite':(-1,0,0)}
def tri(F): return quads2tri(np.asarray(F))
def normales(V,F):
    T=tri(F); n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); N=np.zeros_like(V)
    for i in range(3): np.add.at(N,T[:,i],n)
    return N/(np.linalg.norm(N,axis=1)[:,None]+1e-12)
def lap(n,F):
    T=tri(F) if np.asarray(F).shape[1]==3 else np.asarray(F); k=T.shape[1]
    a=np.concatenate([T[:,i] for i in range(k)]);b=np.concatenate([T[:,(i+1)%k] for i in range(k)])
    A=sp.coo_matrix((np.ones(2*len(a)),(np.r_[a,b],np.r_[b,a])),shape=(n,n)).tocsr(); A.data[:]=1
    d=np.asarray(A.sum(1)).ravel(); return A,d
def lisse(V,F,it=5,l=.5,mu=-.53,fixe=None):
    A,d=lap(len(V),F); M=sp.diags(1/np.maximum(d,1))@A; V=V.copy()
    for i in range(it):
        for k in((l,mu) if mu else (l,)):
            D=k*(M@V-V); 
            if fixe is not None: D[fixe]=0
            V+=D
    return V
def extrait(F,sel,*attrs):
    """garde les faces dont tous les sommets sont choisis"""
    F=np.asarray(F); k=sel[F].all(1); G=F[k]; u,inv=np.unique(G,return_inverse=True); return (inv.reshape(G.shape),)+tuple(a[u] for a in attrs)+(u,)
def subdiv(F,*attrs):
    F=np.asarray(F); n=len(attrs[0]); E=np.sort(np.stack([F,np.roll(F,-1,1)],2).reshape(-1,2),1); u,inv=np.unique(E,axis=0,return_inverse=True); e=n+inv.reshape(F.shape); c=n+len(u)+np.arange(len(F))
    G=np.concatenate([np.stack([F[:,i],e[:,i],c,e[:,i-1]],1) for i in range(4)])
    return (G,)+tuple(np.concatenate([a,(a[u[:,0]]+a[u[:,1]])/2,a[F].mean(1)]) for a in attrs)
def bords(F):
    F=np.asarray(F);E=np.stack([F,np.roll(F,-1,1)],2).reshape(-1,2);k=np.sort(E,1);_,i,c=np.unique(k,axis=0,return_index=True,return_counts=True);return E[i[c==1]]
def boucles(F):
    B=bords(F); nx={a:b for a,b in B}; out=[]
    while nx:
        a=next(iter(nx)); l=[a]; b=nx.pop(a)
        while b in nx: l.append(b); b=nx.pop(b)
        out.append(np.array(l))
    return out
def epaisseur(V,F,W,e):
    """double paroi + tranche ; renvoie aussi le masque de la doublure"""
    N=normales(V,F); n=len(V); F=np.asarray(F); V2=np.vstack([V,V-N*e]); B=bords(F)
    k=F.shape[1]; S=np.stack([B[:,1],B[:,0],B[:,0]+n,B[:,1]+n],1)
    G=[F,F[:,::-1]+n]; G=np.vstack(G); 
    if k==3: S=np.vstack([S[:,[0,1,2]],S[:,[0,2,3]]])
    return V2,np.vstack([G,S]),np.vstack([W,W])
def lofte(R,ferme=True):
    """R : (rangs, points, 3)"""
    a,b=R.shape[:2]; i,j=np.meshgrid(np.arange(a-1),np.arange(b if ferme else b-1),indexing='ij'); j2=(j+1)%b
    return R.reshape(-1,3),np.stack([i*b+j,(i+1)*b+j,(i+1)*b+j2,i*b+j2],-1).reshape(-1,4)
def tube(P,r,m=8,bouts=True,tw=0,sec=None):
    P=np.asarray(P,float);n=len(P);r=np.broadcast_to(r,(n,)); T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9
    u=np.cross(T[0],[0,1,0.01]); u=u/np.linalg.norm(u) if np.linalg.norm(u)>.05 else np.array([1.,0,0]); R=[]
    a=np.arange(m)/m*2*np.pi
    for i in range(n):
        u=u-T[i]*(u@T[i]);u/=np.linalg.norm(u);v=np.cross(T[i],u); sx,sy=(1,1) if sec is None else sec
        c=np.cos(a+tw*i)*sx;s=np.sin(a+tw*i)*sy; R.append(P[i]+r[i]*(c[:,None]*u+s[:,None]*v))
    R=np.array(R)
    if bouts: R=np.concatenate([P[:1,None]+(R[:1]-P[:1,None])*.02,R,P[-1:,None]+(R[-1:]-P[-1:,None])*.02])
    V,F=lofte(R); return V,F[:,::-1]
def courbe(P,n):
    from scipy.interpolate import CubicSpline
    P=np.asarray(P,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))+np.arange(1,len(P))*1e-6];return CubicSpline(d,P)(np.linspace(0,d[-1],n))
def tresse(P,r,brins=3,tours=None,m=7,n=None):
    """corde tressée autour d'une ligne"""
    P=np.asarray(P,float);L=np.linalg.norm(np.diff(P,axis=0),axis=1).sum(); n=n or int(L/(r*.35)); P=courbe(P,n); T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]
    u=np.cross(T[0],[.1,.2,1.]);u/=np.linalg.norm(u);U=[]
    for t in T: u=u-t*(u@t);u/=np.linalg.norm(u);U.append(u)
    U=np.array(U);B=np.cross(T,U); s=np.linspace(0,L,n); w=2*np.pi/(r*7); o=[]
    for k in range(brins):
        a=s*w+2*np.pi*k/brins; o.append(tube(P+U*(np.sin(a)*r*.62)[:,None]+B*(np.sin(2*a)*r*.34)[:,None],r*.55,m))
    return joint(o)
def joint(L):
    V=[];F=[];n=0
    for v,f in L: V.append(v);F.append(np.asarray(f)+n);n+=len(v)
    return np.vstack(V),np.vstack(F)
def remplit(poly,pas):
    """triangule un contour 2D avec des points intérieurs réguliers"""
    from scipy.spatial import Delaunay
    import matplotlib.path as mp
    P=np.asarray(poly,float); C=np.vstack([P,P[:1]]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; m=max(12,int(d[-1]/pas)); t=np.linspace(0,d[-1],m,endpoint=False); t=np.unique(np.r_[t,d[:-1]]); t=t[np.r_[True,np.diff(t)>pas*.25]]
    B=np.stack([np.interp(t,d,C[:,0]),np.interp(t,d,C[:,1])],1); q=mp.Path(B)
    x,y=np.meshgrid(np.arange(P[:,0].min(),P[:,0].max(),pas),np.arange(P[:,1].min(),P[:,1].max(),pas*.866)); x=x+(np.arange(x.shape[0])%2)[:,None]*pas/2; I=np.stack([x.ravel(),y.ravel()],1)
    I=I[q.contains_points(I)]; 
    if len(I): I=I[cKDTree(B).query(I)[0]>pas*.55]
    A=np.vstack([B,I]); T=Delaunay(A).simplices; c=A[T].mean(1); T=T[q.contains_points(c)]
    e1=A[T[:,1]]-A[T[:,0]];e2=A[T[:,2]]-A[T[:,0]];s=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]; T=T[np.abs(s)>1e-6]; s=s[np.abs(s)>1e-6]; T[s<0]=T[s<0][:,::-1]; return A,T,len(B)
class Perso:
    def __init__(s,nom,forme_,P,rad,decal=None):
        s.nom=nom; s.im={v:cv2.imread(f'ref/{nom}_{v}.png',-1) for v in VUES}; s.pieces=[]; s.decal=decal or {}
        s.V,s.J=pose(forme_,P,rad); s.P=P; s.kd=cKDTree(s.V[np.unique(FACES)]); s.kid=np.unique(FACES)
        s.N=normales(s.V,FACES)
    def ajoute(s,nom,V,F,W=None,mode='proj',**o):
        V=np.asarray(V,float); T=tri(F)
        if W is None: W=s.poids(V,**{k:o.pop(k) for k in('os','k') if k in o})
        elif isinstance(W,str): w=np.zeros((len(V),len(BN)));w[:,BN.index(W)]=1;W=w
        s.pieces.append(dict(nom=nom,V=V,F=T,W=W,mode=mode,**o)); return s.pieces[-1]
    def poids(s,V,os=None,k=8):
        d,i=s.kd.query(V,k=k); w=1/(d+.6)**2; w/=w.sum(1)[:,None]; W=np.einsum('vk,vkb->vb',w,WM[s.kid[i]])
        if os is not None:
            m=np.array([any(b.startswith(o) for o in os) for b in BN]); W=W*m; z=W.sum(1)<1e-4; W[z]=0; W[z,[i for i in range(len(BN)) if m[i]][0]]=1
        return W/W.sum(1)[:,None]
    def corps(s,sel):
        F,V,W,u=extrait(FACES,sel,s.V,WM); return V,F,W
    def masque(s,v): return s.im[v][...,3]>0
    def pix(s,X,v):
        a=AX[v]; X=np.asarray(X); x=X[:,a[0]]; y=X[:,1]
        if v in s.decal: x=x+s.decal[v](X)
        return x*a[3]*10+650,1850-y*10
    def ajuste(s,V,F,vues=('Face','Vers-gauche','Vers-droite','Dos'),mx=6,mn=-2,base=.6,raideur=.03,sel=None,autre=None):
        """gonfle la coque jusqu'au contour dessiné, puis diffuse le décalage sur toute la surface"""
        N=normales(V,F); n=len(V); w=np.zeros(n); d=np.zeros(n)
        for v in vues:
            M=s.masque(v); a=AX[v]; u,q=s.pix(V,v); D=np.array(DIR[v],float); nd=np.abs(N@D); nu=N[:,a[0]]*a[3]; nv=-N[:,1]; l=np.hypot(nu,nv); nu=nu/(l+1e-9);nv=nv/(l+1e-9)
            Z,I=zbuf(u,q,V[:,a[2]]*a[4],tri(F).astype(np.int64),1300,1850); B=ndi.binary_dilation(I>=0,iterations=2)
            c=np.nonzero(nd<.4)[0]
            for i in c:
                if sel is not None and not sel[i]: continue
                x,y=u[i]+nu[i]*12,q[i]+nv[i]*12
                if not(0<=x<1299 and 0<=y<1849) or B[int(y),int(x)]: continue
                t=np.arange(mn*10,mx*10+1,1.); xs=np.clip(u[i]+nu[i]*t,0,1299).astype(int);ys=np.clip(q[i]+nv[i]*t,0,1849).astype(int); m=M[ys,xs]
                z=int(-mn*10)
                if m[z]:
                    e=np.nonzero(~m[z:])[0]
                    if len(e): d[i]+=e[0]/10; w[i]+=1
                else:
                    e=np.nonzero(m[:z][::-1])[0]
                    if len(e): d[i]-=e[0]/10; w[i]+=1
        k=w>0; d[k]/=w[k]; A,g=lap(n,F); L=sp.diags(g)-A
        x=spsolve((L+sp.diags(k*2.+raideur*(~k))).tocsc(),k*2.*d+raideur*(~k)*base); return V+N*np.clip(x,mn,mx)[:,None]
    def relief(s,V,F,amp=.35,sig=(6,22)):
        """les plis peints déplacent réellement la surface"""
        N=normales(V,F); h=np.zeros(len(V));W=np.zeros(len(V))
        for v in VUES:
            if not hasattr(s,'hp'): s.hp={}
            if v not in s.hp:
                L=cv2.cvtColor(s.im[v][...,:3],cv2.COLOR_BGR2GRAY).astype(float); m=s.masque(v).astype(float); f=lambda q:cv2.GaussianBlur(L*m,(0,0),q)/(cv2.GaussianBlur(m,(0,0),q)+1e-3); s.hp[v]=np.clip((f(sig[0])-f(sig[1]))/25,-1.3,1)
            u,q=s.pix(V,v); w=np.maximum(0,N@np.array(DIR[v],float))**3; x=ndi.map_coordinates(s.hp[v],[q,u],order=1,mode='nearest'); h+=w*x;W+=w
        return V+N*(amp*h/(W+1e-3))[:,None]
    def surface(s,nom=None):
        import trimesh
        L=[(p['V'],p['F']) for p in s.pieces if nom is None or p['nom'] in nom]; V,F=joint(L); m=trimesh.Trimesh(V,F,process=False); return m
    def vise(s,m,pts,v):
        """points de la planche (cm) -> position et normale sur le modèle"""
        a=AX[v]; P=np.asarray(pts,float); O=np.zeros((len(P),3)); O[:,a[0]]=P[:,0]; O[:,1]=P[:,1]; D=np.array(DIR[v],float); O=O+D*200*1
        O[:,a[2]]=200*a[4]
        loc,ir,it=m.ray.intersects_location(O,np.tile(-D,(len(P),1)),multiple_hits=False); X=np.full((len(P),3),np.nan);N=np.zeros((len(P),3)); X[ir]=loc;N[ir]=m.face_normals[it]; return X,N

mir=lambda x,P:P-np.abs(np.mod(x,2*P)-P)

# Pose les quatre images de la planche sur le volume : /tmp/<nom>.npz -> textures et maillage habillés
import numpy as np,cv2,sys,json,os
from scipy.spatial import cKDTree
import scipy.ndimage as nd
NOM=sys.argv[1];N=2048;SRC=f'/home/claude/recu/REYN-5v5-Claude/05_References_originales/{NOM.capitalize()}/'
d=np.load(f'/tmp/{NOM}_uv.npz');P,F,UV,NR=d['p'],d['f'],d['uv'],d['n'] # un sommet par coin d'UV
H=P[:,1].max()-P[:,1].min();print('hauteur',H,len(F))
import onnxruntime as ort
so=ort.SessionOptions();so.intra_op_num_threads=2;se=ort.InferenceSession('/home/claude/modeles/isnet.onnx',so)
def masque(im):
    h,w=im.shape[:2];s=max(h,w);c=np.full((s,s,3),im[2,2],np.uint8);y0,x0=(s-h)//2,(s-w)//2;c[y0:y0+h,x0:x0+w]=im;x=cv2.resize(c,(1024,1024))[...,::-1].astype(np.float32)/255-.5;o=se.run(None,{se.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0][0,0];o=(o-o.min())/(o.max()-o.min());return cv2.resize(o,(s,s))[y0:y0+h,x0:x0+w]
PX=900;ech=PX/H                                      # pixels par mètre des rendus de contrôle
vues={'Face':(0,1),'Vers-gauche':(90,1),'Dos':(180,1),'Vers-droite':(270,1)}
def projet(p,ang):
    a=np.radians(ang);r=np.array([np.cos(a),0,-np.sin(a)]);v=np.array([np.sin(a),0,np.cos(a)]);return p@r,p[:,1],p@v,v
def tramer(xy,z,F,w,h):
    """tampon de profondeur, triangle par triangle"""
    D=np.full((h,w),-1e9,np.float32);T=xy[F];Zt=z[F]
    ar=(T[:,1,0]-T[:,0,0])*(T[:,2,1]-T[:,0,1])-(T[:,2,0]-T[:,0,0])*(T[:,1,1]-T[:,0,1])
    for i in np.where(np.abs(ar)>1e-6)[0]:
        t=T[i];x0,y0=np.maximum(np.floor(t.min(0)).astype(int),0);x1,y1=np.ceil(t.max(0)).astype(int);x1=min(x1,w-1);y1=min(y1,h-1)
        if x1<x0 or y1<y0:continue
        yy,xx=np.mgrid[y0:y1+1,x0:x1+1];l1=((xx-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(yy-t[0,1]))/ar[i];l2=((t[1,0]-t[0,0])*(yy-t[0,1])-(xx-t[0,0])*(t[1,1]-t[0,1]))/ar[i];l0=1-l1-l2;k=(l0>=-.02)&(l1>=-.02)&(l2>=-.02)
        zz=l0*Zt[i,0]+l1*Zt[i,1]+l2*Zt[i,2];S=D[y0:y1+1,x0:x1+1];m=k&(zz>S);S[m]=zz[m]
    return D
# atlas : position et normale de chaque point
pos=np.full((N,N,3),np.nan,np.float32);nor=np.zeros((N,N,3),np.float32);U=UV*[N,N];U[:,1]=N-U[:,1]
T=U[F];ar=(T[:,1,0]-T[:,0,0])*(T[:,2,1]-T[:,0,1])-(T[:,2,0]-T[:,0,0])*(T[:,1,1]-T[:,0,1])
for i in np.where(np.abs(ar)>1e-9)[0]:
    t=T[i];x0,y0=np.maximum(np.floor(t.min(0)-.5).astype(int),0);x1,y1=np.minimum(np.ceil(t.max(0)+.5).astype(int),N-1);yy,xx=np.mgrid[y0:y1+1,x0:x1+1];cx,cy=xx+.5,yy+.5
    l1=((cx-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(cy-t[0,1]))/ar[i];l2=((t[1,0]-t[0,0])*(cy-t[0,1])-(cx-t[0,0])*(t[1,1]-t[0,1]))/ar[i];l0=1-l1-l2;e=-.12;k=(l0>=e)&(l1>=e)&(l2>=e)
    if k.any():
        q=F[i];pos[yy[k],xx[k]]=l0[k][:,None]*P[q[0]]+l1[k][:,None]*P[q[1]]+l2[k][:,None]*P[q[2]];nor[yy[k],xx[k]]=l0[k][:,None]*NR[q[0]]+l1[k][:,None]*NR[q[1]]+l2[k][:,None]*NR[q[2]]
ok=~np.isnan(pos[...,0]);X=pos[ok];Nn=nor[ok];Nn/=np.linalg.norm(Nn,axis=1,keepdims=True)+1e-9;print('texels',ok.mean())
C=np.zeros((len(X),3),np.float64);W=np.zeros(len(X));Wmax=np.zeros(len(X));ctrl=[]
def sd(m):return np.clip(nd.distance_transform_edt(m)-nd.distance_transform_edt(~m),-60,60)
V2=SRC.replace('05_References_originales','01_Personnages/Vues');FI={'Face':V2+'Face.png','Vers-gauche':V2+'Profil.png','Dos':V2+'Dos.png','Vers-droite':SRC+'Vers-droite.png'}
for n,(ang,_) in vues.items():
    im=cv2.imread(FI[n]);M=masque(im)>.5;l,k=nd.label(M);M=l==(1+np.argmax(nd.sum(M,l,range(1,k+1))));ys,xs=np.where(M);e=PX/(ys.max()+1-ys.min());y0=ys.min()
    a,b,z,v=projet(P,ang);w=int(np.ceil((a.max()-a.min())*ech))+80;ox=-a.min()*ech+40;h=PX+40;yt=P[:,1].max()
    D=tramer(np.stack([a*ech+ox,(yt-b)*ech+20],1),z*ech,F,w,h);S=D>-1e8
    # l'image ramenée à la même échelle, calée sur la silhouette
    mx=(xs.min()+xs.max())/2;sxs=np.where(S.any(0))[0];cxS=(sxs.min()+sxs.max())/2;ex=(sxs.max()+1-sxs.min())/(xs.max()+1-xs.min());print(n,'échelle x/y',ex/e);ex=np.clip(ex,e*.86,e*1.16);A=np.array([[ex,0,cxS-mx*ex],[0,e,20-y0*e]],np.float32);sc=2
    A2=A.copy()*sc;I=cv2.warpAffine(im,A2,(w*sc,h*sc),flags=cv2.INTER_AREA if e*sc<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);MI=cv2.warpAffine(M.astype(np.uint8)*255,A,(w,h))>127
    # recalage : fait glisser l'image pour que ses bords tombent sur ceux du volume
    fl=np.zeros((h,w,2),np.float32);yy,xx=np.mgrid[0:h,0:w].astype(np.float32);s1=((sd(S)+60)*2.1).astype(np.uint8);dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);dis.setFinestScale(1)
    for it in range(3):
        MM=cv2.remap(MI.astype(np.uint8)*255,xx+fl[...,0],yy+fl[...,1],cv2.INTER_LINEAR)>127;s2=((sd(MM)+60)*2.1).astype(np.uint8);f=dis.calc(s1,s2,None);f=cv2.GaussianBlur(f,(0,0),[30,20,13][it]);g=fl+f;fl=np.dstack([cv2.remap(fl[...,j],xx+f[...,0],yy+f[...,1],cv2.INTER_LINEAR)+f[...,j] for j in(0,1)])
    MM=cv2.remap(MI.astype(np.uint8)*255,xx+fl[...,0],yy+fl[...,1],cv2.INTER_LINEAR)>127;print(n,'recouvrement avant',(S&MI).sum()/(S|MI).sum(),'après',(S&MM).sum()/(S|MM).sum(),'glissement max',np.abs(fl[S]).max())
    pa,pb,pz,_=projet(X,ang);qx=pa*ech+ox;qy=(yt-pb)*ech+20;ii=np.clip(qy.round().astype(int),0,h-1);jj=np.clip(qx.round().astype(int),0,w-1)
    Dm=nd.maximum_filter(D,3);vis=pz*ech>Dm[ii,jj]-.012*ech
    bord=np.clip(nd.distance_transform_edt(MM)[ii,jj]/5,0,1)*np.clip(nd.distance_transform_edt(S)[ii,jj]/3,0.15,1)
    # sauts de profondeur : pas de couleur prise juste au bord d'une pièce qui en cache une autre
    saut=(nd.maximum_filter(np.where(S,D,-1e9),7)-D>.03*ech);bord*=np.where(saut[ii,jj],.05,1)
    c=np.clip(Nn@v,0,1);w_=vis*np.clip((c-.12)/.88,0,1)**2.2*bord*(1.25 if n=='Face' else 1.)
    if n=='Face':w_=np.where((X[:,1]>yt-.33*H/1.83)&(c>.25),w_*6,w_)
    fx,fy=[nd.map_coordinates(fl[...,j],[qy,qx],order=1,mode='nearest') for j in(0,1)]
    ux=((qx+fx+.5)*sc-.5).astype(np.float32);uy=((qy+fy+.5)*sc-.5).astype(np.float32);col=np.concatenate([cv2.remap(I,ux[j:j+30000],uy[j:j+30000],cv2.INTER_CUBIC).reshape(-1,3) for j in range(0,len(ux),30000)]).astype(np.float64)
    w_=w_**2.2;C+=col*w_[:,None];W+=w_;ctrl.append((n,(S&MM).mean()))
    if n=='Face':json.dump(dict(mx=float(mx),ex=float(ex/ech),cx=float((cxS-ox)/ech),y1=float(ys.max()),ey=float(e/ech),yb=float(P[:,1].min())),open(f'/tmp/{NOM}_cal.json','w'))
vu=W>1e-4;C[vu]/=W[vu][:,None];print('vu directement',vu.mean())
t=cKDTree(np.hstack([X[vu],Nn[vu]*.05])[::3]);di,ix=t.query(np.hstack([X[~vu],Nn[~vu]*.05]),k=6);w=1/(di+1e-4)**2;C[~vu]=(C[vu][::3][ix]*w[...,None]).sum(1)/w.sum(1)[:,None]*.86
o=np.zeros((N,N,3),np.float32);o[ok]=C;i=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True);o=o[i[0],i[1]]
b=cv2.GaussianBlur(o,(0,0),1.2);o=np.clip(o+(o-b)*.25,0,255);cv2.imwrite(f'/tmp/{NOM}_c.png',o.astype(np.uint8))
# relief fin tiré de l'image, brillance selon la matière
g=o@np.array([.114,.587,.299]);hh=g-cv2.GaussianBlur(g,(0,0),14);hh=np.clip(hh/55,-1,1)*.5+.5;f=o/255;rouge=np.clip((f[...,2]-f[...,1]-.08)*6,0,1)*(f[...,1]<.32);clair=np.clip((g-120)/60,0,1)*(np.abs(f[...,2]-f[...,0])<.12)
r=.80-.30*rouge-.10*clair;cv2.imwrite(f'/tmp/{NOM}_r.png',np.dstack([np.full_like(r,0),r,hh]).__mul__(255).astype(np.uint8))

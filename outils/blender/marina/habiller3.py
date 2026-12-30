# Une seule planche : l'image est projetée par la caméra retrouvée, le dos est déduit
import numpy as np,cv2,sys,json,gc
from scipy.spatial import cKDTree
import scipy.ndimage as nd
n,b=sys.argv[1],sys.argv[2];N=2048;d=np.load(f'/tmp/{n}_uv.npz');P,F,UV,NR=d['p'],d['f'],d['uv'],d['n'];H=np.ptp(P[:,1]);from scipy.interpolate import RBFInterpolator
exec(open(f'/tmp/reperes_{b}.py').read());R=np.array(R,np.float64);im0=cv2.imread(f'/tmp/da/{b}.png');k0=im0.shape[0]/1000;sP=1000/P[:,1].max();TPS=RBFInterpolator(R[:,2:],R[:,:2],kernel='thin_plate_spline',smoothing=30)
CX=json.load(open(f'/tmp/{n}_cal.json'))['cx'];gx,gy=np.meshgrid(np.arange(0,705,5),np.arange(-20,1025,5));GX=TPS(np.stack([gx.ravel(),gy.ravel()],1).astype(float)).reshape(*gx.shape,2)
def cam(Q):
    mx=(Q[:,0]-CX)*sP+320;my=(P[:,1].max()-Q[:,1])*sP;c=[(my+20)/5,mx/5];return np.stack([nd.map_coordinates(GX[...,i],c,order=1,mode='nearest')*k0 for i in(0,1)],1),Q[:,2]
def tourn(V):return V[:,2]
E_=.6;im=cv2.imread(f'/tmp/da/{b}.png');M=cv2.imread(f'/tmp/da/{b}_m.png',0)>127;h,w=[int(x*E_) for x in M.shape];xy,z=cam(P);xy=xy*E_;D=np.full((h,w),-9.,np.float32);T=xy[F];Zt=z[F];ar=(T[:,1,0]-T[:,0,0])*(T[:,2,1]-T[:,0,1])-(T[:,2,0]-T[:,0,0])*(T[:,1,1]-T[:,0,1])
for i in np.where(np.abs(ar)>1e-6)[0]:
    t=T[i];x0,y0=np.maximum(np.floor(t.min(0)).astype(int),0);x1,y1=np.ceil(t.max(0)).astype(int);x1=min(x1,w-1);y1=min(y1,h-1)
    if x1<x0 or y1<y0:continue
    yy,xx=np.mgrid[y0:y1+1,x0:x1+1];l1=((xx-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(yy-t[0,1]))/ar[i];l2=((t[1,0]-t[0,0])*(yy-t[0,1])-(xx-t[0,0])*(t[1,1]-t[0,1]))/ar[i];l0=1-l1-l2;k=(l0>=-.02)&(l1>=-.02)&(l2>=-.02);zz=l0*Zt[i,0]+l1*Zt[i,1]+l2*Zt[i,2];S=D[y0:y1+1,x0:x1+1];m=k&(zz>S);S[m]=zz[m]
S=D>-8;MI=cv2.resize(M.astype(np.uint8),(w,h),interpolation=cv2.INTER_AREA)>0
sd=lambda m:np.clip(nd.distance_transform_edt(m)-nd.distance_transform_edt(~m),-40,40);fl=np.zeros((h,w,2),np.float32);yy,xx=np.mgrid[0:h,0:w].astype(np.float32);s1=((sd(S)+40)*3.1).astype(np.uint8);dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);dis.setFinestScale(1)
for it in range(0):
    MM=cv2.remap(MI.astype(np.uint8)*255,xx+fl[...,0],yy+fl[...,1],cv2.INTER_LINEAR)>127;f=dis.calc(s1,((sd(MM)+40)*3.1).astype(np.uint8),None);f=cv2.GaussianBlur(f,(0,0),[12,9,7,6][it]);fl=np.dstack([cv2.remap(fl[...,j],xx+f[...,0],yy+f[...,1],cv2.INTER_LINEAR)+f[...,j] for j in(0,1)])
MM=cv2.remap(MI.astype(np.uint8)*255,xx+fl[...,0],yy+fl[...,1],cv2.INTER_LINEAR)>127;print('recouvrement',(S&MI).sum()/(S|MI).sum(),'->',(S&MM).sum()/(S|MM).sum(),'glissement',np.percentile(np.abs(fl[S]),95))
# atlas
pos=np.full((N,N,3),np.nan,np.float32);nor=np.zeros((N,N,3),np.float32);U=UV*[N,N];U[:,1]=N-U[:,1];T=U[F];ar=(T[:,1,0]-T[:,0,0])*(T[:,2,1]-T[:,0,1])-(T[:,2,0]-T[:,0,0])*(T[:,1,1]-T[:,0,1])
for i in np.where(np.abs(ar)>1e-9)[0]:
    t=T[i];x0,y0=np.maximum(np.floor(t.min(0)-.5).astype(int),0);x1,y1=np.minimum(np.ceil(t.max(0)+.5).astype(int),N-1);Y_,X_=np.mgrid[y0:y1+1,x0:x1+1];cx,cy=X_+.5,Y_+.5;l1=((cx-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(cy-t[0,1]))/ar[i];l2=((t[1,0]-t[0,0])*(cy-t[0,1])-(cx-t[0,0])*(t[1,1]-t[0,1]))/ar[i];l0=1-l1-l2;k=(l0>=-.12)&(l1>=-.12)&(l2>=-.12)
    if k.any():j=F[i];pos[Y_[k],X_[k]]=l0[k][:,None]*P[j[0]]+l1[k][:,None]*P[j[1]]+l2[k][:,None]*P[j[2]];nor[Y_[k],X_[k]]=l0[k][:,None]*NR[j[0]]+l1[k][:,None]*NR[j[1]]+l2[k][:,None]*NR[j[2]]
ok=~np.isnan(pos[...,0]);X=pos[ok];Nn=nor[ok];del pos,nor;gc.collect();Nn/=np.linalg.norm(Nn,axis=1,keepdims=True)+1e-9
Ibord=cv2.GaussianBlur(im,(0,0),1);Me=cv2.erode(M.astype(np.uint8),np.ones((13,13)))>0;ibn=nd.distance_transform_edt(~Me,return_distances=False,return_indices=True);im=im[ibn[0],ibn[1]]      # le fond ne bave jamais sur la peinture
dM=nd.distance_transform_edt(MM);dS=nd.distance_transform_edt(S);saut=nd.maximum_filter(np.where(S,D,-9),5)-D>.05
def prend(Q):
    xy,z=cam(Q);qx,qy=xy[:,0]*E_,xy[:,1]*E_;fx,fy=[nd.map_coordinates(fl[...,j],[qy,qx],order=1,mode='nearest') for j in(0,1)];ux=((qx+fx)/E_).astype(np.float32);uy=((qy+fy)/E_).astype(np.float32);return np.concatenate([cv2.remap(im,ux[j:j+30000],uy[j:j+30000],cv2.INTER_CUBIC).reshape(-1,3) for j in range(0,len(ux),30000)]).astype(np.float32),np.clip(qy.round().astype(int),0,h-1),np.clip(qx.round().astype(int),0,w-1),z
c,ii,jj,z=prend(X);v=np.clip(tourn(Nn),0,1);vis=z>nd.maximum_filter(D,3)[ii,jj]-.018;W=(vis*np.clip((v-.10)/.9,0,1)**2.2*np.clip(dM[ii,jj]/3,.12,1)*np.clip(dS[ii,jj]/2,.1,1)*np.where(saut[ii,jj],.05,1))**1.6;C=c*W[:,None]
face=(v>.30)&(z>D[np.clip(ii,0,h-1),np.clip(jj,0,w-1)]-.03)      # ce que le dessin montre vraiment n'est jamais repeint
# dos : couleurs de face élargies, cheveux derrière la tête
FD=json.load(open(f'/home/claude/jeux_decombat/outils/fiches/{n}.json'));R={b:FD['da']} if 'da' in FD else dict(iris=dict(torse=(.60,.86),a=.10,tete=.85,ch=(38,32,40)),rivet=dict(torse=(.62,.875),a=.12,tete=.885,ch=(84,78,80)));R=R[b];yr=(X[:,1]-P[:,1].min())/H;xc=0.;Q=X.copy();dx=Q[:,0]-xc;t=(yr>R['torse'][0])&(yr<R['torse'][1])&(np.abs(dx)<.20);Q[t,0]=xc+np.where(dx[t]<0,-1,1)*(R['a']+np.abs(dx[t])*(.20-R['a'])/.20)
# le point du dos est ramené sur la surface avant, à la même hauteur
av=P[NR[:,2]>.2];ta=cKDTree(av[:,:2]);cb,ib,jb,_=prend(Q);tm=P[P[:,1]>P[:,1].min()+.88*H];zt=(tm[:,2].min()+tm[:,2].max())/2;xt=np.median(tm[:,0]);tete=(yr>R['tete'])&(np.abs(X[:,0]-xt)<.14)&((X[:,2]<zt+.01)|(yr>.955))&(X[:,2]>zt-.20)
col=np.array(R['ch'][::-1],np.float32)
if b=='rivet':
    cr=P[P[:,1]>P[:,1].min()+.955*H];xt,zt=(cr[:,0].min()+cr[:,0].max())/2,(cr[:,2].min()+cr[:,2].max())/2;elli=((X[:,0]-xt)/.108)**2+((X[:,2]-zt)/.128)**2<1;tete=elli&(yr>.885)&((X[:,2]<zt+.015)|(yr>.97))
if 'elli' in R:
    cr=P[(P[:,1]>P[:,1].min()+.962*H)&(np.abs(P[:,0]-R.get('cx',0))<R.get('cr',.16))];xt,zt=(cr[:,0].min()+cr[:,0].max())/2,(cr[:,2].min()+cr[:,2].max())/2;ex,ez=R['elli'];zt+=R.get('dz',0);dans=((X[:,0]-xt)/ex)**2+((X[:,2]-zt)/ez)**2<1;tete=dans&(yr>R['tete'])&((X[:,2]<zt+.015)|(yr>.97))&~face;print('tete',round(xt,3),round(zt,3),tete.sum())
cb[tete]=col*(1+.10*np.sin(X[tete][:,0]*240)+.06*np.sin(X[tete][:,0]*570+X[tete][:,1]*25)+.25*np.clip(Nn[tete][:,1],0,1))[:,None]
if b=='rivet':
    cap=(yr>.845)&(X[:,2]<zt+.05)&~tete&(np.abs(X[:,0]-xt)<.22);cb[cap]=np.array([58,52,132],np.float32)*(.80+.35*np.clip(Nn[cap][:,1],-.3,1)+.05*np.sin(X[cap][:,1]*70))[:,None]
if 'cap' in R:
    k=(yr>R.get('capy',.845))&(yr<R.get('caph',9))&~dans&(X[:,2]<zt+.02)&(np.abs(X[:,0]-xt)<.24)&~face;cb[k]=np.array(R['cap'][::-1],np.float32)*(.84+.30*np.clip(Nn[k][:,1],-.3,1)+.05*np.sin(X[k][:,1]*70))[:,None];C[k]=0;W[k]=0;print('capuche',k.sum())
wb=np.where(tete&(X[:,2]<zt+.01),1.,np.clip((-Nn[:,2]+.05)/.5,0,1)**1.4*np.clip(dM[ib,jb]/4,0,1)*.6);W2=np.where(tete&(X[:,2]<zt),0,W);wb=np.where(k,1.,wb) if 'cap' in R else wb;C=C*(W2/np.maximum(W,1e-9))[:,None]+cb*wb[:,None]*.93;W=W2+wb
vu=W>2e-3;C[vu]/=W[vu][:,None];print('couvert',vu.mean());A=np.hstack([X[vu],Nn[vu]*.06])[::4].astype(np.float32);CV=C[vu][::4];t=cKDTree(A);iv=np.where(~vu)[0]
for j in range(0,len(iv),60000):k=iv[j:j+60000];di,ix=t.query(np.hstack([X[k],Nn[k]*.06]).astype(np.float32),k=4);ww=1/(di+1e-4)**2;C[k]=((CV[ix]*ww[...,None]).sum(1)/ww.sum(1)[:,None]*.92)
if b=='rivet':
    k=elli&(yr>.885)&(C[:,2]-C[:,1]>84)&~face;C[k]=col*1.05;print('tempes repeintes',k.sum())
if b=='iris':                                                       # l'anneau argenté du col ne déteint pas sur les cheveux
    g=C.mean(1);k=(yr>.862)&(np.abs(X[:,0]-xt)<.125)&(np.abs(X[:,2]-zt)<.15)&(g>78)&(C.max(1)-C.min(1)<62)&(X[:,1]>P[:,1].min()+.862*H)&~(face&(np.abs(X[:,0]-xt)<.075));C[k]=col*1.15;print('cheveux repeints',k.sum())
for q_ in FD.get('miroir',[]):                                       # moitié cachée du visage : symétrie de la moitié dessinée
    mx_=(X[:,0]-CX)*sP+320;my_=(P[:,1].max()-X[:,1])*sP;x0,x1,y0,y1=q_['b'];zc=(P[P[:,1]>P[:,1].min()+.9*H][:,2]);k=(mx_>x0)&(mx_<x1)&(my_>y0)&(my_<y1)&(X[:,2]>zc.mean()+q_.get('z',-.03));s_=(mx_<=q_['axe']+1)&(mx_>q_['axe']-90)&(my_>y0-12)&(my_<y1+12)&(X[:,2]>zc.mean()-.06);ax_=(q_['axe']-320)/sP+CX;tm_=cKDTree(np.hstack([X[s_],Nn[s_]*.02]));Xm=X[k].copy();Xm[:,0]=2*ax_-Xm[:,0];Nm=Nn[k].copy();Nm[:,0]*=-1;d_,i_=tm_.query(np.hstack([Xm,Nm*.02]),k=3);C[k]=C[s_][i_].mean(1);print('miroir',k.sum())
if 'derriere' in FD:                                                  # longue chevelure dans le dos
    q_=FD['derriere'];xc_=X[:,0]-(FD['os']['bassin'][1]-320)/sP;yy_=X[:,1]-P[:,1].min();k=(yy_>q_['ymin'])&(X[:,2]-xc_*q_['k']<q_['w']+np.maximum(yy_-q_['y0'],0)*q_['p']);C[k]=np.array(R['ch'][::-1],np.float32)*(1+.22*np.sin(X[k][:,0]*160+X[k][:,1]*9)+.35*np.clip(Nn[k][:,1],0,1))[:,None];print('chevelure',k.sum())
for q_ in FD.get('peint',[]):                                        # retouches : ligne en pixels du volume, rayon, couleur
    pt=np.stack([(X[:,0]-CX)*sP+320,(P[:,1].max()-X[:,1])*sP],1);L_=np.array(q_['l'],float);dd=np.full(len(X),1e9)
    for a_,b_ in zip(L_[:-1],L_[1:]):t_=np.clip(((pt-a_)@(b_-a_))/((b_-a_)@(b_-a_)),0,1);dd=np.minimum(dd,np.linalg.norm(pt-(a_+t_[:,None]*(b_-a_)),axis=1))
    k=(dd<q_['r'])&(X[:,2]>q_.get('z',-9))&(X[:,2]<q_.get('z1',9));g_=C.mean(1);k&=(g_<q_.get('sombre',999))&(g_>q_.get('clair',-1));C[k]=np.array(q_['c'][::-1],np.float32)*(.9+.25*np.clip(Nn[k][:,1],-.6,1))[:,None]
if b=='iris':                                                       # anneau du col : une seule matière claire jusqu'au bout
    k=(np.abs(X[:,0])>.125)&(X[:,1]>1.535)&(X[:,2]<.05)&(C.mean(1)<150);C[k]=np.array([214,200,196],np.float32)*(.86+.14*np.clip(Nn[k][:,1],-1,1))[:,None];print('anneau',k.sum())
o=np.zeros((N,N,3),np.uint8);o[ok]=np.clip(C,0,255);i=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True).astype(np.int16);o=o[i[0],i[1]];cv2.imwrite(f'/tmp/{n}_c.png',o)

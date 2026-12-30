# relief fin : les normales du volume dense (800 000 triangles) sont reportées sur le volume du jeu
import numpy as np,cv2,sys
from scipy.spatial import cKDTree
import scipy.ndimage as nd
sys.path.insert(0,'/tmp');from zb import charge
n=sys.argv[1];N=int(sys.argv[2]) if len(sys.argv)>2 else 1536;d=np.load(f'/tmp/{n}_uv.npz');P,F,UV,NR=d['p'],d['f'],d['uv'],d['n'];D,DN=charge(f'/tmp/{n}_a.ply')
import os;P0=np.load(f'/tmp/{n}_uv0.npz')['p'] if os.path.exists(f'/tmp/{n}_uv0.npz') else P;H=np.ptp(P0[:,1]);lo,hi=D.min(0),D.max(0);D=(D-[0,lo[1],0])*(H/(hi[1]-lo[1]));D+=(P0.min(0)+P0.max(0))/2-(D.min(0)+D.max(0))/2;t=cKDTree(D);A=P0[::3]
for _ in range(40):
    e,i=t.query(A);w=e<np.percentile(e,80);D+=0;dp=(A[w]-D[i[w]]).mean(0);A=A-dp
dec=(P0[::3]-A)[0];D=D+dec;t=cKDTree(D);print('calage',dec.round(4),'écart médian mm',np.median(e)*1000)
U=UV*N;U[:,1]=N-U[:,1];T=U[F];ar=(T[:,1,0]-T[:,0,0])*(T[:,2,1]-T[:,0,1])-(T[:,2,0]-T[:,0,0])*(T[:,1,1]-T[:,0,1]);pos=np.zeros((N,N,3),np.float32);nor=np.zeros((N,N,3),np.float32);fid=np.full((N,N),-1,np.int32)
for i in np.where(np.abs(ar)>1e-9)[0]:
    q=T[i];x0,y0=np.maximum(np.floor(q.min(0)-.5).astype(int),0);x1,y1=np.minimum(np.ceil(q.max(0)+.5).astype(int),N-1);Y,X=np.mgrid[y0:y1+1,x0:x1+1];cx,cy=X+.5,Y+.5;l1=((cx-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(cy-q[0,1]))/ar[i];l2=((q[1,0]-q[0,0])*(cy-q[0,1])-(cx-q[0,0])*(q[1,1]-q[0,1]))/ar[i];l0=1-l1-l2;k=(l0>=-.1)&(l1>=-.1)&(l2>=-.1)
    if k.any():
        L=np.stack([l0[k],l1[k],l2[k]],1);pos[Y[k],X[k]]=L@P[F[i]];nor[Y[k],X[k]]=L@NR[F[i]];fid[Y[k],X[k]]=i
ok=fid>=0;X=pos[ok];Nn=nor[ok];Nn/=np.linalg.norm(Nn,axis=1,keepdims=True)+1e-9;f=F[fid[ok]]
e1,e2=P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]];u1,u2=UV[f[:,1]]-UV[f[:,0]],UV[f[:,2]]-UV[f[:,0]];de=(u1[:,0]*u2[:,1]-u2[:,0]*u1[:,1])[:,None]+1e-20;Tg=(e1*u2[:,1:2]-e2*u1[:,1:2])/de;Bt=(e2*u1[:,0:1]-e1*u2[:,0:1])/de
Tg-=Nn*(Tg*Nn).sum(1,keepdims=True);Tg/=np.linalg.norm(Tg,axis=1,keepdims=True)+1e-9;b=np.cross(Nn,Tg);b*=np.sign((b*Bt).sum(1,keepdims=True)+1e-12)
G=np.zeros_like(X)
for j in range(0,len(X),200000):
    di,ix=t.query(X[j:j+200000],k=5);q=DN[ix];w=(1/(di+4e-4))[...,None]*((q*Nn[j:j+200000,None]).sum(2,keepdims=True)>.15);G[j:j+200000]=(q*w).sum(1)+Nn[j:j+200000]*1e-3
G/=np.linalg.norm(G,axis=1,keepdims=True);o=np.stack([(G*Tg).sum(1),(G*b).sum(1),np.maximum((G*Nn).sum(1),.2)],1);o/=np.linalg.norm(o,axis=1,keepdims=True);print('inclinaison moyenne °',np.degrees(np.arccos(np.clip(o[:,2],0,1))).mean())
I=np.zeros((N,N,3),np.float32);I[ok]=o;i=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True);I=I[i[0],i[1]];cv2.imwrite(f'/tmp/{n}_n.png',((I[...,::-1]*.5+.5)*255).round().astype(np.uint8))

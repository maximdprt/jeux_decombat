# contrôle de l'accroche : le volume plié, coloré par os, face / dos / côtés
import numpy as np,cv2,sys
n=sys.argv[1];d=np.load(f'/tmp/{n}_fin.npz');F=d['f'];tx=cv2.imread(f'/tmp/{n}_c.png');uv=d['uv'];S=tx[np.clip(((1-uv[:,1])*2048).astype(int),0,2047),np.clip((uv[:,0]*2048).astype(int),0,2047)].astype(float);rg=np.random.RandomState(3).randint(60,255,(20,3));L=(d['w'][:,:,None]*rg[None,:d['w'].shape[1]]).sum(1);o=[]
for P,col in((d['p'],L),(d['pose'],S)):
    for a in(0,90,180,270):
        r=np.radians(a);X=P[:,0]*np.cos(r)+P[:,2]*np.sin(r);Z=-P[:,0]*np.sin(r)+P[:,2]*np.cos(r);xy=np.stack([X*380+230,(1.95-P[:,1])*380+0],1);I=np.full((760,460,3),200,np.uint8);T=np.stack([xy[:,0],xy[:,1],Z],1)[F];nn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);sh=.55+.45*np.abs(nn[:,2])/(np.linalg.norm(nn,axis=1)+1e-9)
        for i in np.argsort(Z[F].mean(1)):cv2.fillConvexPoly(I,(xy[F[i]]*8).astype(np.int32),tuple(float(x) for x in col[F[i]].mean(0)*sh[i]),shift=3)
        o.append(I)
cv2.imwrite('/tmp/v.png',np.vstack([np.hstack(o[:4]),np.hstack(o[4:])]))
